"""
Day 1 - Demo 03: ANATOMY OF A BASIC AGENT  (non-streaming vs. streaming)
=========================================================================

Slide 4 concept
---------------
An `Agent` wraps a chat client with:
  * client        -> which LLM provider to use (our OllamaChatClient)
  * name          -> unique identifier (shows up in logs, traces, multi-agent routing)
  * instructions  -> the system prompt: role, tone, constraints, rules
  * description   -> what the agent is FOR (used when other agents/workflows pick it)

Two execution modes:
  * await agent.run(...)               -> NON-STREAMING: wait for the full answer
                                          (like receiving a printed LETTER).
  * agent.run(..., stream=True)        -> STREAMING: tokens arrive as they are made
                                          (like watching someone TYPE live).

What this demo shows
--------------------
  STEP 1  Create an Agent and inspect its properties.
  STEP 2  Non-streaming run -> inspect the AgentResponse object.
  STEP 3  Streaming run -> measure TIME-TO-FIRST-TOKEN vs. total time.
  STEP 4  Instructions are the agent's "job description" - same question,
          two personas, very different answers.

Run:
    python day1/03_basic_agent.py
"""

import asyncio
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from agent_framework import Agent  # noqa: E402

from common.demo_utils import (  # noqa: E402
    agent_says,
    banner,
    bold,
    code,
    describe_messages,
    explain,
    get_chat_client,
    green,
    info,
    pause,
    step,
    takeaways,
    user_says,
)


async def main() -> None:
    banner(
        "DAY 1 - DEMO 03: Anatomy of a Basic Agent",
        "client + name + instructions, executed in non-streaming and streaming modes.",
    )
    pause()

    # -------------------------------------------------------------------------
    step("Create the Agent")
    explain(
        """
        Think of `instructions` as the employee's JOB DESCRIPTION. They are sent to the model
        on every call as the system prompt.
        """
    )
    code(
        """
        agent = Agent(
            client=get_chat_client(),              # OllamaChatClient -> gemma4
            name="TechSupportAgent",
            description="First-line IT support for employees",
            instructions="You are a concise, polite IT support specialist. Answer in under 3 sentences.",
        )
        """
    )
    agent = Agent(
        client=get_chat_client(),
        name="TechSupportAgent",
        description="First-line IT support for employees",
        instructions="You are a concise, polite IT support specialist. Answer in under 3 sentences.",
    )
    info("agent.id", agent.id)
    info("agent.name", agent.name)
    info("agent.description", agent.description)
    explain("\n(The id is auto-generated when you don't pass one. Names should be unique & meaningful.)")
    pause()

    # -------------------------------------------------------------------------
    step("NON-STREAMING: await agent.run(...)  - the printed letter")
    explain(
        """
        We wait until the model has finished EVERYTHING, then get one AgentResponse object.
        Best for background jobs, REST APIs, batch processing - anywhere no human is watching.
        """
    )
    question = "My VPN keeps disconnecting every 10 minutes."
    user_says(question)
    print("  ...waiting for the complete answer (nothing appears until it's done)...")
    start = time.perf_counter()
    response = await agent.run(question)
    total = time.perf_counter() - start
    agent_says(agent.name, response.text)
    pause("Press Enter to look INSIDE the AgentResponse object...")

    info("type(response)", type(response).__name__)
    info("response.text", "the final answer text (shown above)")
    info("response.usage_details", dict(response.usage_details or {}))
    info("Total wait time", f"{total:.1f}s")
    info("response.messages", "every message produced during the run:")
    describe_messages(response.messages)
    explain(
        """

        gemma4 is a 'reasoning' model: you may see a text_reasoning item (its thinking)
        before the final text. MAF keeps them separate - response.text only contains the answer.
        """
    )
    pause()

    # -------------------------------------------------------------------------
    step("STREAMING: agent.run(..., stream=True)  - watching someone type live")
    explain(
        """
        With stream=True, run() returns an async iterator of AgentResponseUpdate chunks.
        We print each chunk the moment it arrives. Users see progress immediately,
        which hugely improves PERCEIVED latency in chat UIs.
        """
    )
    code(
        """
        async for chunk in agent.run("Give me 3 quick troubleshooting steps.", stream=True):
            if chunk.text:
                print(chunk.text, end="", flush=True)
        """
    )
    question2 = "Give me 3 quick troubleshooting steps for that VPN issue."
    user_says(question2)
    print(f"\n  {bold(green('🤖 ' + agent.name + ' (streaming):'))}\n     ", end="")

    start = time.perf_counter()
    first_token_at = None
    chunk_count = 0
    async for chunk in agent.run(question2, stream=True):
        if chunk.text:
            if first_token_at is None:
                first_token_at = time.perf_counter() - start
            chunk_count += 1
            print(chunk.text.replace("\n", "\n     "), end="", flush=True)
    total_stream = time.perf_counter() - start
    print()

    info("Chunks received", chunk_count)
    info("Time to FIRST visible token", f"{first_token_at or 0:.1f}s")
    info("Total time", f"{total_stream:.1f}s")
    explain(
        """
        Total time is similar to non-streaming - the model does the same work.
        What changes is WHEN the user starts seeing output.
        Also notice: the agent did not remember the first question. Each run() is STATELESS
        by default ('that VPN issue' had no context). We fix that with Sessions in Demo 06.
        """
    )
    pause()

    # -------------------------------------------------------------------------
    step("Instructions = the job description (same question, two personas)")
    explain("Same model, same question - only the instructions differ.")
    personas = {
        "SeniorSRE": "You are a terse senior SRE. Answer with a bullet list of at most 3 technical items.",
        "FriendlyHelpdesk": "You explain things to non-technical staff in one warm, jargon-free sentence.",
    }
    q3 = "Why would a VPN drop every few minutes?"
    user_says(q3)
    for name, instructions in personas.items():
        persona_agent = Agent(client=get_chat_client(), name=name, instructions=instructions)
        resp = await persona_agent.run(q3)
        agent_says(name, resp.text)

    takeaways(
        [
            "An Agent = chat client + name + instructions (+ optional description, tools, memory...).",
            "await agent.run() returns a complete AgentResponse: .text, .messages, .usage_details.",
            "agent.run(..., stream=True) yields AgentResponseUpdate chunks - use it for interactive UIs.",
            "Streaming does not make the model faster; it reduces PERCEIVED latency (time-to-first-token).",
            "Each run() is stateless unless you pass a session (Demo 06).",
            "Instructions shape behaviour dramatically - treat them like versioned, reviewed code.",
        ]
    )


if __name__ == "__main__":
    asyncio.run(main())
