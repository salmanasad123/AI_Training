"""
Day 1 - Demo 04: STRUCTURED OUTPUTS  (Pydantic in, typed objects out)
======================================================================

Slide 5 concept
---------------
LLMs return free-form prose by default. Downstream code (databases, APIs, UI
forms, ticketing systems) needs PREDICTABLE data.

Pass a Pydantic `BaseModel` as `response_format` and MAF will:
  1. Convert the model into a JSON schema and send it to the LLM.
  2. Constrain the LLM's output to that schema.
  3. Parse + validate the result into a real Python object -> `response.value`.

NOTE (SDK version): in agent-framework-core 1.26 `response_format` is passed
inside `options={...}` (or `default_options=` on the Agent), not as a direct
keyword argument of run().
Analogy: free text = a witness writing a story on a blank page.
         structured output = a government INTAKE FORM with labelled boxes.

What this demo shows
--------------------
  STEP 1  The problem: free-text answers are hard to parse.
  STEP 2  Define the contract (Pydantic model) and look at the JSON schema.
  STEP 3  Run the agent with response_format -> get typed `SupportTicket` objects.
  STEP 4  Use the typed objects in plain, deterministic Python code (routing/SLA).
  STEP 5  Nested models & lists: extract MULTIPLE action items from one email.

Run:
    python day1/04_structured_output.py
"""

import asyncio
import json
import sys
from pathlib import Path
from typing import Literal

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pydantic import BaseModel, Field  # noqa: E402

from agent_framework import Agent  # noqa: E402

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
    yellow,
)


# =============================================================================
# 1) The OUTPUT CONTRACT. Field descriptions are sent to the LLM - write them well!
# =============================================================================
class SupportTicket(BaseModel):
    """Structured metadata extracted from a free-text support request."""

    category: Literal["Network", "Hardware", "Access", "Other"] = Field(
        description="Which team should handle the issue"
    )
    priority: Literal["Low", "Medium", "High"] = Field(
        description="High = business impact within hours; Low = cosmetic/no deadline"
    )
    summary: str = Field(description="One-sentence summary of the issue, max 20 words")
    requires_escalation: bool = Field(description="True if a human specialist must get involved now")


# =============================================================================
# 2) A richer, NESTED contract (list of objects inside an object).
# =============================================================================
class ActionItem(BaseModel):
    owner: str = Field(description="Person responsible")
    task: str = Field(description="What must be done, imperative form")
    due: str | None = Field(default=None, description="Due date/time if mentioned, else null")


class MeetingNotes(BaseModel):
    topic: str
    decisions: list[str] = Field(description="Decisions that were made")
    action_items: list[ActionItem]


TICKETS = [
    "My laptop screen is flickering violently and I have a client pitch in 1 hour!",
    "Could someone add me to the 'finance-reports' SharePoint group when you get a chance?",
    "The office Wi-Fi on floor 3 drops every few minutes for everyone in our team.",
]

# Plain Python business rules that consume the typed object.
SLA_HOURS = {"High": 1, "Medium": 8, "Low": 48}
QUEUE = {"Network": "NET-OPS", "Hardware": "DESKSIDE", "Access": "IAM-TEAM", "Other": "SERVICE-DESK"}


async def main() -> None:
    banner(
        "DAY 1 - DEMO 04: Structured Outputs",
        "Turn probabilistic LLM text into validated, strongly-typed Python objects.",
    )
    pause()

    agent = Agent(
        client=get_chat_client(),
        name="TicketClassifier",
        instructions="You extract structured support-ticket metadata from user messages.",
    )

    # -------------------------------------------------------------------------
    step("The problem: free-text output")
    explain("First, WITHOUT a schema. Ask for the same information in plain text:")
    user_says(TICKETS[0])
    free = await agent.run(
        f"Classify this ticket (category, priority, summary, escalate?): {TICKETS[0]}"
    )
    agent_says("TicketClassifier (free text)", free.text)
    explain(
        """

        Readable for humans - but how would your code reliably pull out 'priority'?
        Regex? String splitting? The format can change on EVERY call. That is brittle.
        """
    )
    pause()

    # -------------------------------------------------------------------------
    step("Define the contract with Pydantic")
    code(
        """
        class SupportTicket(BaseModel):
            category: Literal["Network", "Hardware", "Access", "Other"]
            priority: Literal["Low", "Medium", "High"]
            summary: str = Field(description="One-sentence summary ...")
            requires_escalation: bool
        """
    )
    explain("MAF converts it to this JSON schema and sends it to the model (abridged):")
    schema = SupportTicket.model_json_schema()
    for name, prop in schema["properties"].items():
        allowed = prop.get("enum") or prop.get("type")
        print(f"     {bold(name):<30} {str(allowed):<45} {prop.get('description', '')[:40]}")
    info("required", schema.get("required"))
    explain("\nLiteral[...] becomes an 'enum' -> the model can ONLY pick from those values.")
    pause()

    # -------------------------------------------------------------------------
    step("Run with response_format=SupportTicket  ->  response.value is a typed object")
    code(
        """
        result = await agent.run(message, options={"response_format": SupportTicket,
                                                   "think": False})  # Ollama: disable reasoning
        ticket: SupportTicket = result.value       # validated Pydantic object
        """
    )
    tickets: list[SupportTicket] = []
    for msg in TICKETS:
        user_says(msg)
        # "think": False is an Ollama option that turns OFF gemma4's reasoning mode.
        # Reasoning text can leak into the output and break the JSON, so we disable it
        # whenever we need strict structured output from a local reasoning model.
        result = await agent.run(msg, options={"response_format": SupportTicket, "think": False})
        ticket: SupportTicket = result.value
        tickets.append(ticket)
        print(f"     {green('✔ type:')} {type(ticket).__name__}")
        print(f"     {green('✔ JSON:')} {ticket.model_dump_json()}")
    pause()

    # -------------------------------------------------------------------------
    step("Use the objects in deterministic code (no parsing, no regex)")
    explain(
        """
        The AI did the fuzzy part (understanding language). Now ordinary, testable Python
        takes over: routing to a queue and computing an SLA - with full IDE autocomplete.
        """
    )
    code(
        """
        queue = QUEUE[ticket.category]
        sla   = SLA_HOURS[ticket.priority]
        if ticket.requires_escalation: page_on_call_engineer()
        """
    )
    print()
    print(bold(f"     {'QUEUE':<14}{'PRIORITY':<10}{'SLA':<8}{'ESCALATE':<10}SUMMARY"))
    for t in tickets:
        # Pad BEFORE colouring - ANSI colour codes would otherwise break the column width.
        esc = red(f"{'YES':<10}") if t.requires_escalation else f"{'no':<10}"
        print(f"     {QUEUE[t.category]:<14}{t.priority:<10}{str(SLA_HOURS[t.priority]) + 'h':<8}{esc}{t.summary}")
    pause()

    # -------------------------------------------------------------------------
    step("Nested models & lists: extract many action items from one email")
    email = (
        "Hi all, quick recap of today's release sync. We agreed to postpone the v2.3 release "
        "to next Tuesday and to freeze the main branch from Friday. Priya will fix the flaky "
        "payment tests by Thursday. Arjun needs to update the rollback runbook. "
        "Meera will notify the customer success team today."
    )
    user_says(email)
    result = await agent.run(
        f"Extract structured meeting notes from this email:\n{email}",
        options={"response_format": MeetingNotes, "think": False},
    )
    notes: MeetingNotes = result.value
    info("topic", notes.topic)
    info("decisions", "")
    for d in notes.decisions:
        print(f"       • {d}")
    info("action_items", "")
    for item in notes.action_items:
        print(f"       • {yellow(item.owner):<20} {item.task}  {('(due: ' + item.due + ')') if item.due else ''}")
    explain("\nThat entire object can go straight into Jira/Azure DevOps via their APIs:")
    print("     " + json.dumps(notes.model_dump(), indent=2).replace("\n", "\n     ")[:600] + " ...")

    takeaways(
        [
            "Pass a Pydantic BaseModel via options={'response_format': Model}; read the result from response.value.",
            "With local reasoning models (gemma4 on Ollama) also pass 'think': False - reasoning text can "
            "break strict JSON output.",
            "Literal[...] and Field(description=...) are sent to the model - they are part of your prompt!",
            "Structured output is the bridge between probabilistic AI and deterministic business code.",
            "Nested models and lists work too - great for extraction tasks (emails, logs, documents).",
            "Still validate business rules in code: a schema guarantees SHAPE, not CORRECTNESS.",
        ]
    )


if __name__ == "__main__":
    asyncio.run(main())
