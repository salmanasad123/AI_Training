"""
Day 1 - Demo 08: CAPSTONE - Customer Order & Support Assistant
===============================================================

Slide 9: we combine EVERY Day 1 building block into one working assistant:

  Part 1  Agent + streaming          -> answers appear token-by-token
  Part 2  Function tools             -> real order lookups & refund eligibility
          Structured output          -> a typed EscalationTicket for the ticketing system
  Part 3  AgentSession               -> multi-turn follow-ups ("what about my other order?")
          ContextProvider            -> injects the logged-in customer's loyalty tier

After the scripted walkthrough you get an INTERACTIVE chat with the assistant:
  type questions, `/ticket` to generate an escalation ticket, `/history`, `/exit`.

Run:
    python day1/08_day1_capstone_support_assistant.py
"""

import asyncio
import sys
from pathlib import Path
from typing import Annotated, Literal

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pydantic import BaseModel, Field  # noqa: E402

from agent_framework import Agent, AgentSession, ContextProvider, tool  # noqa: E402

from common.demo_utils import (  # noqa: E402
    ask,
    banner,
    bold,
    cyan,
    dim,
    explain,
    get_chat_client,
    green,
    info,
    pause,
    step,
    takeaways,
    user_says,
    yellow,
)

# =============================================================================
# Fake back-office systems
# =============================================================================
CUSTOMERS = {
    "cust_007": {"name": "Vikram", "tier": "Gold", "member_since": 2019, "perks": "free express shipping, "
                 "extended 45-day refund window"},
}
ORDERS = {
    "ORD-104": {"customer": "cust_007", "item": "Noise-cancelling headphones", "amount": 249.0,
                "status": "Shipped", "eta": "Tomorrow 5 PM", "days_since_delivery": None},
    "ORD-317": {"customer": "cust_007", "item": "4K Monitor", "amount": 899.0,
                "status": "Delivered", "eta": "-", "days_since_delivery": 38},
}
REFUND_WINDOW = {"Standard": 30, "Gold": 45}


# =============================================================================
# PART 2: TOOLS
# =============================================================================
@tool
def get_order_status(order_id: Annotated[str, Field(description="Order ID like ORD-104")]) -> str:
    """Look up item, status and ETA of a customer's order."""
    print(yellow(f"        🔧 tool: get_order_status({order_id})"))
    o = ORDERS.get(order_id.upper())
    return f"{order_id.upper()}: {o['item']} - {o['status']}, ETA {o['eta']}" if o else f"{order_id} not found"


@tool
def check_refund_eligibility(
    order_id: Annotated[str, Field(description="Order ID like ORD-317")],
    loyalty_tier: Annotated[str, Field(description="Customer loyalty tier, e.g. Gold or Standard")],
) -> str:
    """Check whether an order can be refunded. The refund window depends on the loyalty tier."""
    print(yellow(f"        🔧 tool: check_refund_eligibility({order_id}, tier={loyalty_tier})"))
    o = ORDERS.get(order_id.upper())
    if not o:
        return f"{order_id} not found"
    if o["days_since_delivery"] is None:
        return f"{order_id.upper()} not delivered yet - can be cancelled for a full refund of ${o['amount']}."
    window = REFUND_WINDOW.get(loyalty_tier.title(), 30)
    days = o["days_since_delivery"]
    verdict = "ELIGIBLE" if days <= window else "NOT eligible"
    return f"{order_id.upper()} {verdict}: delivered {days} days ago, {loyalty_tier} window is {window} days, amount ${o['amount']}."


# =============================================================================
# PART 2: STRUCTURED OUTPUT CONTRACT for the ticketing system
# =============================================================================
class EscalationTicket(BaseModel):
    customer_name: str
    order_ids: list[str] = Field(description="Order IDs discussed")
    issue_type: Literal["Refund", "Delivery", "Product defect", "Other"]
    priority: Literal["Low", "Medium", "High"]
    summary: str = Field(description="2-sentence summary for the human agent")
    recommended_action: str


# =============================================================================
# PART 3: CONTEXT PROVIDER - inject the logged-in customer's profile & tier
# =============================================================================
class LoyaltyTierProvider(ContextProvider):
    def __init__(self, customer_id: str):
        super().__init__(source_id="loyalty_tier")
        self.customer_id = customer_id

    async def before_run(self, *, agent, session, context, state) -> None:
        c = CUSTOMERS[self.customer_id]
        print(dim(f"        ⚙️  LoyaltyTierProvider: injecting tier={c['tier']} for {c['name']}"))
        context.extend_instructions(
            self.source_id,
            f"Logged-in customer: {c['name']} (id {self.customer_id}), loyalty tier {c['tier']}, "
            f"member since {c['member_since']}, perks: {c['perks']}. Address them by name.",
        )


def build_assistant(customer_id: str) -> Agent:
    return Agent(
        client=get_chat_client(),
        name="OrderSupportAssistant",
        instructions=(
            "You are a friendly e-commerce support assistant. ALWAYS use tools for order data and "
            "refund decisions - never guess. Pass the customer's loyalty tier to the refund tool. "
            "Keep answers under 80 words."
        ),
        tools=[get_order_status, check_refund_eligibility],
        context_providers=[LoyaltyTierProvider(customer_id)],
    )


async def stream_answer(agent: Agent, text: str, session: AgentSession) -> None:
    """PART 1: stream tokens to the terminal as they arrive."""
    user_says(text)
    header_printed = False
    async for chunk in agent.run(text, session=session, stream=True):
        if chunk.text:
            # Print the header lazily so provider/tool log lines appear ABOVE the answer.
            if not header_printed:
                print(f"\n  {bold(green('🤖 ' + agent.name + ':'))}\n     ", end="", flush=True)
                header_printed = True
            print(chunk.text.replace("\n", "\n     "), end="", flush=True)
    print()


def transcript(session: AgentSession) -> str:
    """Flatten the session history into plain text (user/assistant text only)."""
    lines = []
    for m in session.state.get("in_memory", {}).get("messages", []):
        text = " ".join(c.text for c in m.contents if c.type == "text" and c.text)
        if text and str(m.role) in ("user", "assistant"):
            lines.append(f"{m.role}: {text}")
    return "\n".join(lines)


async def create_ticket(session: AgentSession) -> EscalationTicket | None:
    """PART 2: a separate, tool-less agent turns the conversation into a typed ticket."""
    ticket_writer = Agent(
        client=get_chat_client(),
        name="TicketWriter",
        instructions="Create an escalation ticket for a human support agent from the conversation transcript.",
    )
    result = await ticket_writer.run(
        "Conversation transcript:\n" + transcript(session),
        options={"response_format": EscalationTicket, "think": False},  # think=False: clean JSON from gemma4
    )
    try:
        return result.value
    except Exception:  # noqa: BLE001
        print(yellow("  Could not parse ticket this time - LLMs are probabilistic, try /ticket again."))
        return None


def show_ticket(ticket: EscalationTicket) -> None:
    print(cyan("\n  ┌─ 🎫 ESCALATION TICKET (typed EscalationTicket object) " + "─" * 30))
    for k, v in ticket.model_dump().items():
        print(cyan("  │ ") + f"{bold(k):<30} {v}")
    print(cyan("  └" + "─" * 85))


async def main() -> None:
    banner(
        "DAY 1 - DEMO 08: CAPSTONE - Customer Order & Support Assistant",
        "Agent + streaming + tools + structured output + session + context provider.",
    )
    explain(
        """
        Logged-in customer: Vikram (Gold tier). His orders: ORD-104 (shipped), ORD-317 (delivered 38 days ago).
        Standard refund window = 30 days, Gold = 45 days. Watch whether the assistant gets that right!
        """
    )
    pause()

    assistant = build_assistant("cust_007")
    session = assistant.create_session()

    step("Part 1 + 3: streaming answer, personalised by the context provider")
    await stream_answer(assistant, "Hi! Where is my headphones order ORD-104?", session)
    pause()

    step("Part 2: tool use that depends on injected context (tier-aware refund)")
    explain("ORD-317 was delivered 38 days ago: too late for Standard (30) but fine for Gold (45). "
            "The correct answer needs BOTH the tool and the context provider:")
    await stream_answer(assistant, "And can I still return the monitor from ORD-317?", session)
    pause()

    step("Part 3: session-powered follow-up")
    await stream_answer(assistant, "Great - how much money will I get back for it?", session)
    explain("\n'it' was resolved from the session history - no order id repeated.")
    pause()

    step("Part 2: structured escalation ticket from the conversation")
    ticket = await create_ticket(session)
    if ticket:
        show_ticket(ticket)
        info("Routing in plain code", f"queue=REFUNDS-{ticket.priority.upper()}  (ticket.issue_type={ticket.issue_type})")
    pause("Press Enter to start the INTERACTIVE chat...")

    step("Your turn: interactive chat")
    explain(
        """
        Chat with the assistant (same session - it remembers everything above).
        - Try: 'cancel ORD-104', 'what perks do I have?', 'where is ORD-999?'
        - Commands: /ticket  /history  /exit
        """
    )
    while True:
        text = ask("\n  You> ", default="/exit")
        if text in ("/exit", "exit", "quit"):
            break
        if text == "/ticket":
            t = await create_ticket(session)
            if t:
                show_ticket(t)
            continue
        if text == "/history":
            print(dim("  " + transcript(session).replace("\n", "\n  ")))
            continue
        await stream_answer(assistant, text, session)

    takeaways(
        [
            "Real assistants are compositions: instructions + tools + structured outputs + sessions + providers.",
            "Tools provide FACTS, context providers provide WHO the user is, sessions provide WHAT was said.",
            "Use structured output at system boundaries (tickets, DB rows, API payloads).",
            "Use separate, focused agents for separate jobs (assistant vs. ticket writer).",
            "Tomorrow: guardrails (middleware), skills, workflows, human approval and tracing.",
        ]
    )


if __name__ == "__main__":
    asyncio.run(main())
