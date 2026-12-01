"""
Day 1 - Demo 05: FUNCTION TOOLS & THE TOOL EXECUTION LOOP
==========================================================

Slide 6 concept
---------------
An LLM without tools is a brilliant consultant locked in an empty room: it only
knows what it memorised during training. FUNCTION TOOLS hand it a desk phone
with speed-dial buttons ("Look up order", "Check refund policy").

The tool loop (often called ReAct = Reason + Act):
  1. MAF turns your Python functions (name, type hints, docstring) into JSON
     tool schemas and sends them to the LLM together with the prompt.
  2. The LLM decides IF a tool is needed and replies with a `function_call`
     (tool name + arguments) instead of an answer.
  3. MAF runs YOUR Python function locally and sends the `function_result` back.
  4. The LLM uses the result to write the final natural-language answer.
     (Steps 2-3 can repeat several times in one agent.run().)

What this demo shows
--------------------
  STEP 1  Without tools, the agent can't know private data (it may guess!).
  STEP 2  Define tools with @tool + Annotated/Field and inspect the schema MAF generates.
  STEP 3  Run with tools and watch the ReAct loop message-by-message.
  STEP 4  One question -> multiple tool calls.
  STEP 5  The model decides when NOT to call a tool.

Run:
    python day1/05_function_tools.py
"""

import asyncio
import json
import sys
from datetime import date
from pathlib import Path
from typing import Annotated

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pydantic import Field  # noqa: E402

from agent_framework import Agent, tool  # noqa: E402

from common.demo_utils import (  # noqa: E402
    agent_says,
    banner,
    code,
    describe_messages,
    explain,
    get_chat_client,
    info,
    pause,
    step,
    takeaways,
    user_says,
    yellow,
)

# =============================================================================
# Fake "private systems" - in real life these would be a DB, a REST API, an ERP...
# The LLM has NEVER seen this data. The only way to get it is through tools.
# =============================================================================
ORDERS_DB = {
    "ORD-104": {"status": "Shipped via Express Courier", "eta": "Tomorrow by 5:00 PM", "amount": 129.99,
                "delivered_on": None},
    "ORD-209": {"status": "Processing in warehouse", "eta": "Not yet dispatched", "amount": 49.50,
                "delivered_on": None},
    "ORD-317": {"status": "Delivered", "eta": "-", "amount": 899.00, "delivered_on": "2026-10-02"},
}
REFUND_WINDOW_DAYS = 30


# =============================================================================
# TOOLS. Three things make a great tool:
#   * a clear verb-based function name
#   * a docstring that says WHAT it does and WHEN to use it  -> tool description
#   * Annotated[type, Field(description=...)] for each parameter -> argument docs
# =============================================================================
@tool
def get_order_status(
    order_id: Annotated[str, Field(description="Order ID in the format ORD-123 (case-insensitive)")],
) -> str:
    """Retrieve the current shipping status and ETA for a customer order."""
    print(yellow(f"        🔧 [python] get_order_status(order_id={order_id!r}) is RUNNING on your laptop"))
    order = ORDERS_DB.get(order_id.upper())
    if not order:
        return f"Order {order_id} was not found."
    return f"Order {order_id.upper()}: {order['status']}. ETA: {order['eta']}."


@tool
def check_refund_eligibility(
    order_id: Annotated[str, Field(description="Order ID in the format ORD-123 (case-insensitive)")],
) -> str:
    """Check whether an order can still be refunded under the 30-day refund policy."""
    print(yellow(f"        🔧 [python] check_refund_eligibility(order_id={order_id!r}) is RUNNING"))
    order = ORDERS_DB.get(order_id.upper())
    if not order:
        return f"Order {order_id} was not found."
    if order["delivered_on"] is None:
        return f"Order {order_id.upper()} is not delivered yet - it can be cancelled for a full refund of ${order['amount']}."
    days = (date.today() - date.fromisoformat(order["delivered_on"])).days
    if days <= REFUND_WINDOW_DAYS:
        return f"Eligible: delivered {days} days ago, refund ${order['amount']}."
    return f"NOT eligible: delivered {days} days ago, which exceeds the {REFUND_WINDOW_DAYS}-day window."


async def main() -> None:
    banner(
        "DAY 1 - DEMO 05: Function Tools & the Tool Execution Loop",
        "Give the agent 'speed-dial buttons' into your private systems.",
    )
    pause()

    # -------------------------------------------------------------------------
    step("Without tools - the consultant in an empty room")
    no_tools_agent = Agent(
        client=get_chat_client(),
        name="OrderAssistant",
        instructions="Help customers track orders. Be brief.",
    )
    q = "Hey, where is my package? My order number is ord-104."
    user_says(q)
    resp = await no_tools_agent.run(q)
    agent_says("OrderAssistant (no tools)", resp.text)
    explain(
        """

        The model has no access to ORDERS_DB. At best it apologises; at worst it HALLUCINATES
        a status. Never let a model guess facts that live in your systems.
        """
    )
    pause()

    # -------------------------------------------------------------------------
    step("Define tools with @tool and inspect what the LLM actually sees")
    code(
        """
        @tool
        def get_order_status(
            order_id: Annotated[str, Field(description="Order ID in the format ORD-123")],
        ) -> str:
            \"\"\"Retrieve the current shipping status and ETA for a customer order.\"\"\"
            ...
        """
    )
    explain("MAF turns the function into this JSON schema (this is ALL the model knows about it):")
    print("     " + json.dumps(get_order_status.to_json_schema_spec(), indent=2).replace("\n", "\n     "))
    explain(
        "\nDocstring -> description. Type hints -> JSON types. Field(description) -> argument docs. "
        "Your Python code itself is never sent to the model."
    )
    pause()

    # -------------------------------------------------------------------------
    step("Run WITH tools - watch the ReAct loop")
    agent = Agent(
        client=get_chat_client(),
        name="OrderAssistant",
        instructions=(
            "Help customers track orders and refunds. ALWAYS use the tools to look up real data; "
            "never guess. Be brief and friendly."
        ),
        tools=[get_order_status, check_refund_eligibility],  # <-- register the tools
    )
    user_says(q)
    resp = await agent.run(q)
    agent_says("OrderAssistant (with tools)", resp.text)
    pause("Press Enter to see the full message trace of that single run()...")

    explain(
        """
        Every message exchanged inside that ONE agent.run():
        - function_call   = the LLM asking us to run a tool (with JSON arguments)
        - function_result = what our Python function returned
        - text            = the final answer written using that result
        """
    )
    describe_messages(resp.messages)
    explain(
        """

        Notice the LLM normalised 'ord-104' itself, and that the actual lookup ran in YOUR
        process - the model never touched the database directly.
        """
    )
    pause()

    # -------------------------------------------------------------------------
    step("One question, multiple tool calls")
    q2 = "Can I still get a refund for ORD-317? Also, has ORD-209 shipped yet?"
    user_says(q2)
    resp = await agent.run(q2)
    agent_says("OrderAssistant", resp.text)
    tool_calls = [c for m in resp.messages for c in m.contents if c.type == "function_call"]
    info("Tool calls in this run", len(tool_calls))
    describe_messages(resp.messages)
    pause()

    # -------------------------------------------------------------------------
    step("The model decides when NOT to use a tool")
    q3 = "Thanks! What does ETA stand for?"
    user_says(q3)
    resp = await agent.run(q3)
    agent_says("OrderAssistant", resp.text)
    tool_calls = [c for m in resp.messages for c in m.contents if c.type == "function_call"]
    info("Tool calls in this run", f"{len(tool_calls)}  (general knowledge - no lookup needed)")

    takeaways(
        [
            "@tool turns a Python function into a tool; name, docstring, type hints and Field descriptions "
            "become the JSON schema the model sees.",
            "The LLM only REQUESTS a call (function_call); MAF executes your code locally and returns the "
            "function_result - you stay in control of data access.",
            "One agent.run() can contain several LLM round-trips and several tool calls (the ReAct loop).",
            "Tell the agent in its instructions to use tools instead of guessing - it reduces hallucinations.",
            "Tools are just code: unit-test them separately, validate inputs, and keep them side-effect aware "
            "(Day 2 adds middleware auditing and human approval for risky tools).",
        ]
    )


if __name__ == "__main__":
    asyncio.run(main())
