"""
Day 1 - Demo 07: DYNAMIC CONTEXT PROVIDERS  (memory, profiles & RAG injection)
===============================================================================

Slide 8 concept
---------------
Sessions remember WHAT WAS SAID in the current chat. Real apps also need to inject
EXTERNAL knowledge before each LLM call - user profiles, long-term memories,
retrieved documents (RAG) - and capture new memories afterwards.

A `ContextProvider` is the executive assistant whispering in the diplomat's ear:
  * before_run(...)  -> called RIGHT BEFORE the model is invoked.
                        Add instructions / messages / tools for THIS turn via
                        context.extend_instructions(...), context.extend_messages(...),
                        context.extend_tools(...).
  * after_run(...)   -> called RIGHT AFTER the model responds.
                        context.response holds the answer - extract facts, save to CRM...

NOTE (SDK version): the slides use the older hook names invoking()/invoked().
In agent-framework-core 1.26 they are before_run()/after_run(), and every
provider has a unique `source_id` (used for attribution & per-provider state).

What this demo shows
--------------------
  STEP 1  Baseline: no providers -> generic answers.
  STEP 2  UserProfileProvider  -> injects the logged-in user's profile (instructions).
  STEP 3  PolicyRAGProvider    -> retrieves relevant policy docs and injects them (messages).
  STEP 4  LongTermMemoryProvider -> after_run extracts facts with an LLM; a BRAND-NEW
          session later still "remembers" them (memory beyond a session!).
  STEP 5  Composability: all providers on one agent; see the hook order.

Run:
    python day1/07_context_providers.py
"""

import asyncio
import re
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pydantic import BaseModel, Field  # noqa: E402

from agent_framework import Agent, AgentSession, ContextProvider, Message, SessionContext  # noqa: E402

from common.demo_utils import (  # noqa: E402
    agent_says,
    banner,
    code,
    dim,
    explain,
    get_chat_client,
    info,
    magenta,
    pause,
    step,
    takeaways,
    user_says,
)

# =============================================================================
# Fake external systems (in real life: CRM, vector DB / Azure AI Search, Mem0, Redis...)
# =============================================================================
CRM_DB = {
    "user_42": {
        "name": "Ananya",
        "tier": "Enterprise VIP",
        "office": "Baner, Pune",
        "diet": "Vegetarian",
        "language": "English",
    }
}

POLICY_DOCS = [
    {"id": "HR-07", "title": "Work From Home policy",
     "text": "Employees may work from home up to 3 days per week. Fridays are WFH by default. "
             "Manager approval is needed for more than 3 consecutive WFH days."},
    {"id": "FIN-12", "title": "Meal reimbursement policy",
     "text": "Client lunches are reimbursable up to INR 2,500 per person with an itemised bill. "
             "Alcohol is never reimbursable."},
    {"id": "IT-03", "title": "Laptop replacement policy",
     "text": "Laptops are replaced every 4 years, or earlier if the repair cost exceeds 50% of a new device."},
]

# Long-term memory store: survives across sessions (keyed by user, not by session!)
MEMORY_DB: dict[str, list[str]] = {}


def log_hook(provider: str, hook: str, detail: str) -> None:
    print(dim(f"     ⚙️  [{provider}.{hook}] {detail}"))


# =============================================================================
# PROVIDER 1: inject the user's profile as extra INSTRUCTIONS on every turn
# =============================================================================
class UserProfileProvider(ContextProvider):
    def __init__(self, user_id: str):
        super().__init__(source_id="user_profile")  # unique id for this provider
        self.user_id = user_id

    async def before_run(self, *, agent, session: AgentSession, context: SessionContext, state: dict[str, Any]) -> None:
        profile = CRM_DB[self.user_id]  # simulated DB lookup before EVERY model call
        # `state` is provider-scoped and stored inside the session -> survives serialization.
        state["turns_seen"] = state.get("turns_seen", 0) + 1
        log_hook("UserProfileProvider", "before_run",
                 f"loaded profile for {self.user_id} (turn #{state['turns_seen']} in this session)")
        context.extend_instructions(
            self.source_id,
            "Tailor every answer to this logged-in user profile: "
            + ", ".join(f"{k}={v}" for k, v in profile.items()),
        )


# =============================================================================
# PROVIDER 2: tiny RAG - retrieve relevant docs and inject them as MESSAGES
# =============================================================================
class PolicyRAGProvider(ContextProvider):
    def __init__(self, top_k: int = 1):
        super().__init__(source_id="policy_rag")
        self.top_k = top_k

    @staticmethod
    def _score(query: str, doc: dict) -> int:
        """Naive keyword overlap. Production: embeddings + vector search."""
        words = set(re.findall(r"[a-z]{3,}", query.lower()))
        doc_words = set(re.findall(r"[a-z]{3,}", (doc["title"] + " " + doc["text"]).lower()))
        return len(words & doc_words)

    async def before_run(self, *, agent, session, context: SessionContext, state) -> None:
        query = " ".join(m.text for m in context.input_messages)
        ranked = sorted(POLICY_DOCS, key=lambda d: self._score(query, d), reverse=True)
        hits = [d for d in ranked[: self.top_k] if self._score(query, d) > 1]
        if not hits:
            log_hook("PolicyRAGProvider", "before_run", "no relevant policy found - nothing injected")
            return
        log_hook("PolicyRAGProvider", "before_run", f"retrieved {[d['id'] for d in hits]}")
        context.extend_messages(
            self.source_id,
            [Message(role="user", contents=[
                "Relevant company policy (cite the policy id):\n"
                + "\n".join(f"[{d['id']}] {d['title']}: {d['text']}" for d in hits)
            ])],
        )


# =============================================================================
# PROVIDER 3: long-term memory - extract facts AFTER each turn, inject them BEFORE
# =============================================================================
class ExtractedFacts(BaseModel):
    facts: list[str] = Field(
        description="Durable personal facts or preferences the user stated about THEMSELVES "
                    "(allergies, likes, dislikes, family, goals). Empty list if none."
    )


class LongTermMemoryProvider(ContextProvider):
    def __init__(self, user_id: str):
        super().__init__(source_id="long_term_memory")
        self.user_id = user_id
        # A small helper agent used ONLY for fact extraction (structured output!)
        self.extractor = Agent(
            client=get_chat_client(),
            name="MemoryExtractor",
            instructions="Extract durable personal facts the user states about themselves. Be strict.",
        )

    async def before_run(self, *, agent, session, context: SessionContext, state) -> None:
        memories = MEMORY_DB.get(self.user_id, [])
        log_hook("LongTermMemoryProvider", "before_run", f"injecting {len(memories)} remembered fact(s)")
        if memories:
            context.extend_instructions(
                self.source_id,
                "Known long-term facts about this user (respect them): " + "; ".join(memories),
            )

    async def after_run(self, *, agent, session, context: SessionContext, state) -> None:
        user_text = " ".join(m.text for m in context.input_messages)
        # "think": False disables gemma4's reasoning mode so the JSON output stays clean.
        result = await self.extractor.run(user_text, options={"response_format": ExtractedFacts, "think": False})
        try:
            extracted = result.value.facts
        except Exception:  # noqa: BLE001 - LLM output is probabilistic; memory capture must never break the chat
            log_hook("LongTermMemoryProvider", "after_run", "could not parse extractor output - skipped")
            return
        new_facts = [f for f in extracted if f not in MEMORY_DB.get(self.user_id, [])]
        MEMORY_DB.setdefault(self.user_id, []).extend(new_facts)
        log_hook("LongTermMemoryProvider", "after_run",
                 f"extracted {len(new_facts)} new fact(s): {new_facts}" if new_facts else "no new facts")


async def ask(agent: Agent, text: str, session: AgentSession | None = None) -> None:
    user_says(text)
    response = await agent.run(text, session=session)
    agent_says(agent.name, response.text)


async def main() -> None:
    banner(
        "DAY 1 - DEMO 07: Dynamic Context Providers",
        "Inject profiles, retrieved documents and long-term memories around every LLM call.",
    )
    explain(
        """
        Hook lifecycle for every agent.run():
        |  before_run (all providers)  ->  LLM call(s) + tools  ->  after_run (all providers)
        """
    )
    pause()

    base_instructions = "You are a corporate concierge & HR assistant. Answer in at most 3 sentences."

    # -------------------------------------------------------------------------
    step("Baseline - no context providers")
    plain = Agent(client=get_chat_client(), name="Concierge", instructions=base_instructions)
    await ask(plain, "Suggest 2 lunch spots near our office.")
    explain("\nGeneric: the agent doesn't know who you are or where your office is.")
    pause()

    # -------------------------------------------------------------------------
    step("UserProfileProvider - inject the logged-in user's profile")
    code(
        """
        class UserProfileProvider(ContextProvider):
            async def before_run(self, *, agent, session, context, state):
                profile = CRM_DB[self.user_id]
                context.extend_instructions(self.source_id, f"Tailor answers to: {profile}")

        agent = Agent(..., context_providers=[UserProfileProvider("user_42")])
        """
    )
    profiled = Agent(
        client=get_chat_client(),
        name="Concierge",
        instructions=base_instructions,
        context_providers=[UserProfileProvider("user_42")],
    )
    await ask(profiled, "Suggest 2 lunch spots near our office.")
    explain("\nSame prompt - now personalised (name, location, vegetarian) without the user repeating it.")
    pause()

    # -------------------------------------------------------------------------
    step("PolicyRAGProvider - Retrieval-Augmented Generation")
    explain(
        """
        Before the model is called we search our knowledge base and inject the best match as an
        extra message. The model answers from YOUR documents instead of its training data.
        """
    )
    rag_agent = Agent(
        client=get_chat_client(),
        name="Concierge",
        instructions=base_instructions,
        context_providers=[PolicyRAGProvider()],
    )
    await ask(rag_agent, "How many days per week can I work from home?")
    await ask(rag_agent, "Is the wine at a client lunch reimbursable?")
    pause()

    # -------------------------------------------------------------------------
    step("LongTermMemoryProvider - remember facts ACROSS sessions")
    explain(
        """
        after_run() uses a small extractor agent (structured output!) to pull durable facts
        out of what the user said, and stores them in MEMORY_DB keyed by USER - not by session.
        """
    )
    memory_agent = Agent(
        client=get_chat_client(),
        name="Concierge",
        instructions=base_instructions,
        context_providers=[LongTermMemoryProvider("user_42")],
    )
    session_monday = memory_agent.create_session()
    info("Session (Monday)", session_monday.session_id)
    await ask(memory_agent, "FYI I'm allergic to peanuts and I really love South Indian food.", session_monday)
    info("MEMORY_DB now", MEMORY_DB)
    pause("Press Enter to start a BRAND-NEW session (a different day, no chat history)...")

    session_friday = memory_agent.create_session()
    info("Session (Friday)", f"{session_friday.session_id}  <- new, empty history")
    await ask(memory_agent, "Order me a snack for my afternoon meeting. Just name one.", session_friday)
    explain("\nNo chat history, yet it respected the allergy & preference - that's long-term memory.")
    pause()

    # -------------------------------------------------------------------------
    step("Composability - all providers on one agent")
    explain("MAF runs every provider's before_run, calls the model, then every after_run. Watch the ⚙️ lines:")
    all_in_one = Agent(
        client=get_chat_client(),
        name="Concierge",
        instructions=base_instructions,
        context_providers=[UserProfileProvider("user_42"), PolicyRAGProvider(), LongTermMemoryProvider("user_42")],
    )
    session = all_in_one.create_session()
    await ask(all_in_one, "I'm taking a client to lunch near the office - what's the reimbursement limit "
                          "and where should we go?", session)
    info("Provider state persisted in the session", {k: v for k, v in session.state.items() if k != "in_memory"})
    print(magenta("     ^ provider-scoped `state` lives in session.state and is saved with session.to_dict()"))

    takeaways(
        [
            "Sessions = what was said in THIS chat. Context providers = everything else the model should know.",
            "before_run() injects per-turn context: extend_instructions / extend_messages / extend_tools.",
            "after_run() sees context.response - extract memories, write to CRM, log analytics.",
            "Memory keyed by USER (not session) gives long-term personalisation across conversations.",
            "Providers compose: attach many to one agent; keep each one small and single-purpose.",
            "RAG is just a context provider: retrieve -> inject -> let the model ground its answer in your docs.",
        ]
    )


if __name__ == "__main__":
    asyncio.run(main())
