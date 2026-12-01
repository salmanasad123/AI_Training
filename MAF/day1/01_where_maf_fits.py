"""
Day 1 - Demo 01: WHERE MICROSOFT AGENT FRAMEWORK FITS
======================================================

Slide 2 concept: Plain Code vs. Agent vs. Workflow
--------------------------------------------------
We solve ONE business problem three different ways so you can FEEL the
difference instead of just reading a decision matrix:

    Problem: "Route an incoming IT-support message to the right team"
             (Network / Hardware / Access / Other)

  1. PLAIN CODE  (vending machine)   -> deterministic if/else keyword rules.
  2. AGENT       (hotel concierge)   -> an LLM reasons about fuzzy human text.
  3. WORKFLOW    (hospital triage)   -> an explicit graph: deterministic
                                        validation step -> AI step -> output.
                                        (A sneak peek of Day 2!)

Run:
    python day1/01_where_maf_fits.py
"""

import asyncio
import sys
from pathlib import Path

# Make the shared `common` package importable when running `python day1/xx.py`.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from agent_framework import Agent, Executor, WorkflowBuilder, WorkflowContext, handler  # noqa: E402

from common.demo_utils import (  # noqa: E402
    agent_says,
    banner,
    bold,
    code,
    explain,
    get_chat_client,
    green,
    info,
    pause,
    red,
    step,
    takeaways,
    user_says,
)

# Three realistic support messages. Notice that #2 and #3 never use the
# "obvious" keywords a rule engine would look for.
SAMPLE_MESSAGES = [
    "My VPN password expired and I can't log in.",
    "Since this morning nothing loads - Teams spins forever and websites time out.",
    "The left half of my monitor turned purple after I spilled coffee near it.",
]


# =============================================================================
# APPROACH 1: PLAIN CODE  -> 100% deterministic, zero reasoning
# =============================================================================
def classify_with_rules(message: str) -> str:
    """
    Classic keyword matching. Fast, free, predictable... and brittle.
    It only works when users happen to use the words we anticipated.
    """
    text = message.lower()
    if any(word in text for word in ["wifi", "network", "internet", "vpn connection"]):
        return "Network"
    if any(word in text for word in ["laptop", "keyboard", "mouse", "screen"]):
        return "Hardware"
    if any(word in text for word in ["password", "login", "log in", "access"]):
        return "Access"
    return "Other"


# =============================================================================
# APPROACH 3: WORKFLOW  -> explicit, auditable graph of steps
# (Workflows are covered in depth on Day 2 - here we just show the SHAPE.)
# =============================================================================
class InputValidator(Executor):
    """Deterministic step: reject empty / too-long input BEFORE spending LLM tokens."""

    @handler
    async def validate(self, message: str, ctx: WorkflowContext[str, str]) -> None:
        print(f"     [workflow] 1️⃣  InputValidator received {len(message)} chars")
        if not message.strip() or len(message) > 500:
            # yield_output ends this branch with a final result - no LLM call happens.
            await ctx.yield_output("REJECTED: message empty or too long")
            return
        await ctx.send_message(message.strip())  # pass to the next node


class AIClassifier(Executor):
    """AI step: wraps an Agent inside a workflow node."""

    def __init__(self, agent: Agent, id: str):
        super().__init__(id=id)
        self.agent = agent

    @handler
    async def classify(self, message: str, ctx: WorkflowContext[None, str]) -> None:
        print("     [workflow] 2️⃣  AIClassifier asking the LLM...")
        response = await self.agent.run(message)
        await ctx.yield_output(response.text.strip())  # final workflow output


async def main() -> None:
    banner(
        "DAY 1 - DEMO 01: Where Microsoft Agent Framework Fits",
        "Same problem solved with Plain Code, an Agent, and a Workflow.",
    )
    explain(
        """
        Business problem: route each IT-support message to Network / Hardware / Access / Other.
        Watch how each approach behaves on the SAME three messages.
        """
    )
    for i, msg in enumerate(SAMPLE_MESSAGES, 1):
        info(f"Message {i}", msg)
    pause()

    # -------------------------------------------------------------------------
    step("PLAIN CODE - keyword rules (the vending machine)")
    explain(
        """
        Deterministic if/else. Same input -> same output, every time, in microseconds.
        But it can only 'understand' the exact words we hard-coded.
        """
    )
    code(
        """
        if "wifi" in text or "network" in text: return "Network"
        if "laptop" in text or "screen" in text: return "Hardware"
        ...
        """
    )
    expected = ["Access", "Network", "Hardware"]
    for msg, exp in zip(SAMPLE_MESSAGES, expected):
        got = classify_with_rules(msg)
        mark = green("✅ correct") if got == exp else red(f"❌ wrong (expected {exp})")
        print(f"   {got:<9} {mark}  <- {msg}")
    explain(
        "\nMessage 2 says nothing about 'network' and message 3 says 'monitor', not 'screen' -> rules miss them."
    )
    pause()

    # -------------------------------------------------------------------------
    step("AGENT - an LLM that reasons (the hotel concierge)")
    explain(
        """
        Now we give the SAME task to an Agent. We only describe the goal in plain English
        (instructions). The LLM figures out that 'Teams spins forever' means a network issue.
        """
    )
    code(
        """
        agent = Agent(client=get_chat_client(), name="TriageAgent",
                      instructions="Classify into Network, Hardware, Access or Other. Reply with ONE word.")
        response = await agent.run(message)
        """
    )
    triage_agent = Agent(
        client=get_chat_client(),
        name="TriageAgent",
        instructions=(
            "You classify IT support messages into exactly one category: "
            "Network, Hardware, Access, or Other. Reply with ONLY the category word."
        ),
    )
    for msg, exp in zip(SAMPLE_MESSAGES, expected):
        user_says(msg)
        response = await triage_agent.run(msg)
        got = response.text.strip()
        mark = green("✅") if got.lower().startswith(exp.lower()) else red(f"❌ (expected {exp})")
        agent_says("TriageAgent", f"{got}  {mark}")
    explain(
        "\nThe agent handles fuzzy language - but it is probabilistic, slower and costs tokens."
    )
    pause()

    # -------------------------------------------------------------------------
    step("WORKFLOW - explicit graph of steps (the hospital triage pipeline)")
    explain(
        """
        Real systems mix both worlds. A Workflow wires deterministic steps and AI steps into an
        auditable graph:
        |  InputValidator (plain code)  --->  AIClassifier (agent)
        The validator can stop bad input BEFORE we pay for an LLM call.
        """
    )
    validator = InputValidator(id="validator")
    classifier = AIClassifier(triage_agent, id="classifier")
    workflow = WorkflowBuilder(start_executor=validator).add_edge(validator, classifier).build()

    for msg in [SAMPLE_MESSAGES[1], "   "]:
        user_says(repr(msg))
        result = await workflow.run(msg)
        agent_says("Workflow output", str(result.get_outputs()))
    explain("\nNotice: the blank message was rejected by plain code - zero tokens spent.")
    pause()

    # -------------------------------------------------------------------------
    step("Decision matrix - when to use what")
    rows = [
        ("Criterion", "Plain Code", "Single Agent", "Graph Workflow"),
        ("Control flow", "Hard-coded", "LLM-driven loop", "Explicit nodes & edges"),
        ("Predictability", "100% deterministic", "Probabilistic", "Bounded & auditable"),
        ("Best for", "CRUD, math, formats", "Q&A, tool-using chat", "Multi-step, approvals"),
    ]
    for r in rows:
        line = f"   {r[0]:<16}| {r[1]:<20}| {r[2]:<22}| {r[3]}"
        print(bold(line) if r is rows[0] else line)

    takeaways(
        [
            "Use PLAIN CODE when the logic is fully deterministic - it is faster, cheaper and testable.",
            "Use an AGENT when input is open-ended/fuzzy and the model must reason or pick tools.",
            "Use a WORKFLOW when the process has explicit steps, branching, multiple agents or approvals.",
            "MAF lets you combine all three: Workflows can contain plain-code executors AND agents.",
        ]
    )


if __name__ == "__main__":
    asyncio.run(main())
