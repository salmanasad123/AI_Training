"""
Day 1 - Demo 02: SDK ARCHITECTURE & MODEL CLIENTS
==================================================

Slide 3 concept: the pluggable Chat Client
------------------------------------------
MAF separates AGENT LOGIC from the MODEL PROVIDER using a "Chat Client"
abstraction.  Analogy: the Agent is your LAPTOP, the chat client is the
PLUG ADAPTER.  US socket (OpenAI), EU socket (Azure OpenAI) or a portable
generator (Ollama) - the laptop works the same, you only swap the adapter.

Real-world scenario
-------------------
An internal IT helpdesk. Employees file tickets in free text - and they often
paste personal data (emails, phone numbers, employee IDs) into them.
Every call in this demo goes to the REAL local Ollama model - nothing is mocked.

What this demo shows
--------------------
  STEP 1  Creating an OllamaChatClient (explicit args vs. environment variables).
  STEP 2  Calling the chat client DIRECTLY - one raw LLM round-trip, no agent,
          summarising a real ticket into a one-line title.
  STEP 3  Building an Agent from a "factory" that accepts ANY chat client, and
          tuning model options (temperature) without touching agent code.
  STEP 4  Building our OWN chat client: a compliance wrapper that MASKS PII
          and writes an AUDIT LOG before forwarding to the real Ollama client.
          The same agent factory uses it unchanged - that is the plug in action.
  STEP 5  What swapping to Azure OpenAI / OpenAI looks like (reference code).

Run:
    python day1/02_model_clients.py
"""

import asyncio
import re
import sys
import time
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from agent_framework import Agent, BaseChatClient, ChatResponse, Message  # noqa: E402
from agent_framework.ollama import OllamaChatClient  # noqa: E402

from common.demo_utils import (  # noqa: E402
    LLM_PROVIDER,
    OLLAMA_HOST,
    OLLAMA_MODEL,
    agent_says,
    banner,
    code,
    explain,
    get_chat_client,
    info,
    pause,
    step,
    takeaways,
    user_says,
)


# =============================================================================
# A CUSTOM chat client - a compliance layer in front of the REAL Ollama client.
# =============================================================================
PII_PATTERNS = {
    "EMAIL": re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"),
    "PHONE": re.compile(r"\+?\d[\d\s().-]{8,}\d"),
    "EMPLOYEE_ID": re.compile(r"\bEMP-?\d{4,}\b", re.IGNORECASE),
}


def mask(text: str) -> tuple[str, list[str]]:
    """
    Mask personal data (email, phone, employee ID) in `text`.

    Each match of a pattern in PII_PATTERNS is replaced with a placeholder such as
    [EMAIL]. Returns a tuple: (the cleaned text, one entry per match naming its kind),
    e.g. ("call me at [PHONE]", ["PHONE"]).
    """
    found: list[str] = []
    for kind, pattern in PII_PATTERNS.items():
        text, n = pattern.subn(f"[{kind}]", text)
        found += [kind] * n
    return text, found


@dataclass
class AuditRecord:
    model: str | None
    masked_items: list[str]
    prompt_sent: str
    input_tokens: int | None
    output_tokens: int | None
    latency_s: float


class CompliantChatClient(BaseChatClient):
    """
    A real provider wrapper you would actually ship in a company.

    `BaseChatClient` is the base class every provider (Ollama, OpenAI, Azure
    OpenAI, Anthropic, ...) builds on. To create your own client you implement
    ONE method: `_inner_get_response`. Here we do NOT fake the model - we:
      1. mask PII from every outgoing message (data never leaves unmasked),
      2. forward the cleaned request to the REAL inner client (Ollama),
      3. append an audit record (what was sent, tokens, latency) for compliance.
    """

    def __init__(self, inner: BaseChatClient):
        """Store the real client to forward to (e.g. OllamaChatClient) and start an empty audit log."""
        super().__init__()
        self.inner = inner
        self.audit_log: list[AuditRecord] = []

    async def _inner_get_response(self, *, messages, stream, options, **kwargs):
        """
        The single method MAF calls for every LLM request (the BaseChatClient contract).

        Masks PII in each outgoing message, forwards the cleaned messages to the inner
        (real) client, records an AuditRecord, and returns the inner response unchanged.
        """
        clean_messages: list[Message] = []
        masked_items: list[str] = []
        for m in messages:
            if m.text:
                clean_text, found = mask(m.text)
                masked_items += found
                clean_messages.append(Message(role=m.role, contents=[clean_text]))
            else:
                clean_messages.append(m)

        start = time.perf_counter()
        response: ChatResponse = await self.inner.get_response(clean_messages, options=dict(options or {}))
        usage = response.usage_details or {}
        self.audit_log.append(
            AuditRecord(
                model=response.model,
                masked_items=masked_items,
                prompt_sent=clean_messages[-1].text,
                input_tokens=usage.get("input_token_count"),
                output_tokens=usage.get("output_token_count"),
                latency_s=time.perf_counter() - start,
            )
        )
        return response


def build_support_agent(client) -> Agent:
    """
    Agent FACTORY. Note it accepts ANY chat client.
    The agent's identity (name, instructions) never changes - only the 'plug'.
    """
    return Agent(
        client=client,
        name="TechSupportAgent",
        instructions="You are a concise IT support specialist. Answer in at most 2 sentences.",
    )


async def main() -> None:
    """
    Run the demo end to end against the real Ollama server, one STEP at a time:
    create a client, call it directly, tune temperature on an agent, wrap it in the
    PII-masking CompliantChatClient, then show how to swap to cloud providers.
    """
    banner(
        "DAY 1 - DEMO 02: SDK Architecture & Model Clients",
        "The Chat Client is a universal plug adapter between your Agent and any LLM provider.",
    )
    explain(
        """
        MAF is modular. In this workshop we installed only what we need:
        - agent-framework-core           -> Agent, tools, sessions, middleware, workflows
        - agent-framework-ollama         -> OllamaChatClient (local models)
        - agent-framework-orchestrations -> multi-agent builders (Day 2)
        (`pip install agent-framework` installs EVERY connector - much bigger.)
        """
    )
    pause()

    # -------------------------------------------------------------------------
    step("Create an OllamaChatClient")
    explain(
        """
        Two ways to configure a client:
        1. Explicit constructor arguments (host=..., model=...).
        2. Environment variables (OLLAMA_HOST, OLLAMA_MODEL) - the client reads them automatically.
        NOTE: MAF does NOT auto-load .env files. Call load_dotenv() yourself at startup
        (our common/demo_utils.py does that for every demo).
        """
    )
    code(
        f"""
        from agent_framework.ollama import OllamaChatClient
        client = OllamaChatClient(host="{OLLAMA_HOST}", model="{OLLAMA_MODEL}")
        """
    )
    # get_chat_client() returns OllamaChatClient OR an OpenAI-compatible OpenRouter client,
    # depending on LLM_PROVIDER in .env - same BaseChatClient contract either way.
    client = get_chat_client()
    info("Provider (LLM_PROVIDER)", LLM_PROVIDER)
    info("Client class", type(client).__name__)
    info("Is it a BaseChatClient?", isinstance(client, BaseChatClient))
    pause()

    # -------------------------------------------------------------------------
    step("Call the chat client DIRECTLY (no Agent yet)")
    explain(
        """
        A chat client is the lowest layer: send a list of Messages, get a ChatResponse back.
        No persona, no tools, no memory. Every Agent call eventually turns into calls like this.
        """
    )
    code(
        """
        response = await client.get_response([Message(role="user", contents=["..."])])
        print(response.text, response.usage_details)
        """
    )
    raw_ticket = (
        "hi, since we moved to the new office on floor 3 my laptop drops off the corporate "
        "wifi every 10-15 minutes, i have to toggle wifi to get back. teams calls keep dying. "
        "other people near me seem fine. pls help"
    )
    question = (
        "Rewrite this IT ticket as a short, professional ticket title (max 12 words). "
        f"Reply with ONLY the title.\n\n{raw_ticket}"
    )
    user_says(question)
    start = time.perf_counter()
    chat_response = await client.get_response([Message(role="user", contents=[question])])
    elapsed = time.perf_counter() - start
    agent_says("raw ChatClient", chat_response.text)
    info("Response type", type(chat_response).__name__)
    info("Model that answered", chat_response.model)
    info("Token usage", dict(chat_response.usage_details or {}))
    info("Latency", f"{elapsed:.1f}s")
    pause()

    # -------------------------------------------------------------------------
    step("Same Agent code, different client settings")
    explain(
        """
        build_support_agent(client) is our agent factory. We now pass the real Ollama client.
        Model options such as temperature can be set per run with options={...}
        (or per agent with default_options=...). Agent code stays untouched.
        """
    )
    code(
        """
        agent = build_support_agent(OllamaChatClient(...))
        await agent.run(prompt, options={"temperature": 0.0})   # focused / repeatable
        await agent.run(prompt, options={"temperature": 1.2})   # creative / varied
        """
    )
    agent = build_support_agent(client)
    prompt = "Draft the first line of a friendly reply to an employee whose laptop keeps dropping off Wi-Fi."
    user_says(prompt)
    for temp in (0.0, 1.2):
        resp = await agent.run(prompt, options={"temperature": temp})
        agent_says(f"{agent.name} (temperature={temp})", resp.text)
    explain(
        "\nLow temperature -> consistent wording (good for classification, policies). "
        "High temperature -> more varied phrasing (good for drafting, brainstorming)."
    )
    pause()

    # -------------------------------------------------------------------------
    step("Build your OWN chat client - a PII-masking, audited plug")
    explain(
        """
        Real requirement from a security team: "No employee email, phone number or ID may be sent
        to an LLM, and every LLM call must be audit-logged."
        Because the agent only depends on the chat-client CONTRACT, we wrap the real Ollama client:
        |  Agent  --->  CompliantChatClient (mask + audit)  --->  OllamaChatClient  --->  gemma
        The SAME factory builds the SAME agent - zero changes to agent code.
        """
    )
    code(
        """
        class CompliantChatClient(BaseChatClient):
            async def _inner_get_response(self, *, messages, stream, options, **kwargs):
                clean = [mask(m) for m in messages]                 # 1. mask PII
                resp = await self.inner.get_response(clean, options=options)  # 2. real LLM
                self.audit_log.append(...)                            # 3. audit trail
                return resp

        agent = build_support_agent(CompliantChatClient(inner=OllamaChatClient(...)))
        """
    )
    compliant = CompliantChatClient(inner=client)
    compliant_agent = build_support_agent(compliant)
    ticket = (
        "This is Priya Shah (EMP-48213). My account got locked after the password reset. "
        "Please email me at priya.shah@contoso.com or call +1 (425) 555-0187. What should I do?"
    )
    user_says(ticket)
    resp = await compliant_agent.run(ticket)
    agent_says(f"{compliant_agent.name} (via CompliantChatClient -> Ollama)", resp.text)

    explain("\nAudit log entry written by our client (this is what actually reached the model):")
    record = compliant.audit_log[-1]
    info("  Model", record.model)
    info("  PII masked", ", ".join(record.masked_items) or "none")
    info("  Prompt sent", record.prompt_sent)
    info("  Tokens in / out", f"{record.input_tokens} / {record.output_tokens}")
    info("  Latency", f"{record.latency_s:.1f}s")
    explain(
        "\nThe model still gave a useful answer about the locked account, yet it never saw the "
        "employee's email, phone or ID. Same agent, smarter plug."
    )
    pause()

    # -------------------------------------------------------------------------
    step("Reference: swapping to cloud providers")
    explain(
        """
        Requires `pip install agent-framework-openai` plus credentials, so we only SHOW the code.
        Only the client line changes - the Agent and everything else stays identical.
        """
    )
    code(
        """
        from agent_framework.openai import OpenAIChatClient
        from azure.identity.aio import AzureCliCredential

        # Azure OpenAI, keyless Entra ID auth
        client = OpenAIChatClient(azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT"],
                                  model="gpt-4o", credential=AzureCliCredential())

        # OpenAI (reads OPENAI_API_KEY from the environment)
        client = OpenAIChatClient(model="gpt-4o")

        agent = build_support_agent(client)     # <-- unchanged!
        """
    )

    takeaways(
        [
            "A Chat Client is the provider 'plug adapter'. Agents depend on the contract, not the vendor.",
            "Configure clients with explicit args or env vars; call load_dotenv() yourself - MAF won't.",
            "client.get_response() is a raw LLM round-trip. Agents add persona, tools, memory on top.",
            "Model options (temperature, max_tokens, ...) go in options= per run or default_options= per agent.",
            "Subclass BaseChatClient (implement _inner_get_response) to add cross-cutting policy - "
            "PII masking, audit logging, cost tracking - around ANY real provider.",
        ]
    )


if __name__ == "__main__":
    asyncio.run(main())
