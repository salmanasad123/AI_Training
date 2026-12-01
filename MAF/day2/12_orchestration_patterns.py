"""
Day 2 - Demo 12: WORKFLOW ORCHESTRATION PATTERNS (multi-agent)
===============================================================

Slide 14 concept
----------------
MAF offers HIGH-LEVEL builders for common multi-agent patterns plus the LOW-LEVEL
WorkflowBuilder (Demo 11) for custom graphs:

  1. SEQUENTIAL   (SequentialBuilder)  -> relay race: A -> B -> C
  2. CONCURRENT   (ConcurrentBuilder)  -> panel interview: fan-out to specialists, aggregate
  3. CONDITIONAL  (switch-case edges)  -> triage desk: route by structured output
  4. WORKFLOW-AS-AGENT (workflow.as_agent()) -> hide a whole pipeline behind the
     standard Agent interface - and even hand it to another agent as a TOOL.
  (Also available: HandoffBuilder, GroupChatBuilder, MagenticBuilder.)

What this demo shows
--------------------
  STEP 1  Sequential: Researcher -> Writer (streamed live, agent by agent).
  STEP 2  Concurrent: Legal + Security + Cost reviewers -> custom aggregator.
  STEP 3  Conditional routing: Triage agent (structured output) -> Billing / Tech / General.
  STEP 4  Workflow-as-agent, then workflow-as-a-TOOL for a manager agent.

NOTE: this demo makes many LLM calls; on a laptop it can take a few minutes.

Run:
    python day2/12_orchestration_patterns.py
"""

import asyncio
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Literal, Never

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pydantic import BaseModel, Field  # noqa: E402

from agent_framework import (  # noqa: E402
    Agent,
    AgentExecutorResponse,
    Case,
    Default,
    Executor,
    WorkflowBuilder,
    WorkflowContext,
    function_middleware,
    handler,
)
from agent_framework.orchestrations import ConcurrentBuilder, SequentialBuilder  # noqa: E402

from common.demo_utils import (  # noqa: E402
    agent_says,
    banner,
    bold,
    code,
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


def make_agent(name: str, instructions: str, **kwargs) -> Agent:
    return Agent(client=get_chat_client(), name=name, instructions=instructions, **kwargs)


# =============================================================================
# STEP 3 building blocks: triage with structured output + specialist executors
# =============================================================================
class TriageResult(BaseModel):
    category: Literal["Billing", "Technical", "General"]
    reason: str = Field(description="One short sentence explaining the classification")


@dataclass
class TriagedTicket:
    """Typed message flowing on the edges: the classification + the original text."""
    category: str
    reason: str
    text: str


class TriageExecutor(Executor):
    """Calls the triage agent and emits a TriagedTicket for the router."""

    def __init__(self):
        super().__init__(id="triage")
        self.agent = make_agent("TriageAgent", "Classify customer messages as Billing, Technical or General.")

    @handler
    async def triage(self, text: str, ctx: WorkflowContext[TriagedTicket]) -> None:
        # think=False keeps gemma4's JSON output clean (see Demo 04).
        result = await self.agent.run(text, options={"response_format": TriageResult, "think": False})
        triage: TriageResult = result.value
        print(yellow(f"     🔀 [triage] category={triage.category}  ({triage.reason})"))
        await ctx.send_message(TriagedTicket(triage.category, triage.reason, text))


class SpecialistExecutor(Executor):
    """Wraps a specialist agent; yields the final answer as workflow output."""

    def __init__(self, id: str, instructions: str):
        super().__init__(id=id)
        self.agent = make_agent(id, instructions + " Answer in at most 2 sentences.")

    @handler
    async def answer(self, ticket: TriagedTicket, ctx: WorkflowContext[Never, str]) -> None:
        print(yellow(f"     ➡️  routed to [{self.id}]"))
        response = await self.agent.run(ticket.text)
        await ctx.yield_output(f"[{self.id}] {response.text}")


def build_router_workflow():
    triage = TriageExecutor()
    billing = SpecialistExecutor("BillingSpecialist", "You resolve invoices, refunds and payment questions.")
    tech = SpecialistExecutor("TechSupport", "You troubleshoot software and connectivity problems.")
    general = SpecialistExecutor("GeneralDesk", "You answer general questions about our company politely.")
    return (
        WorkflowBuilder(name="support_router", start_executor=triage)
        .add_switch_case_edge_group(
            triage,
            [
                Case(condition=lambda t: t.category == "Billing", target=billing),
                Case(condition=lambda t: t.category == "Technical", target=tech),
                Default(target=general),  # anything else
            ],
        )
        .build()
    )


async def stream_sequential(workflow, prompt: str) -> None:
    """Print each agent's tokens live, with a header whenever the speaking agent changes."""
    current = None
    async for event in workflow.run(prompt, stream=True):
        if event.type in ("intermediate", "output") and getattr(event.data, "text", None):
            if event.executor_id != current:
                current = event.executor_id
                print(f"\n\n  {bold(green('🏃 ' + current + ':'))}\n     ", end="")
            print(event.data.text.replace("\n", "\n     "), end="", flush=True)
    print()


async def main() -> None:
    banner(
        "DAY 2 - DEMO 12: Workflow Orchestration Patterns",
        "Sequential, Concurrent, Conditional routing and Workflow-as-an-Agent.",
    )
    explain("Heads-up: lots of LLM calls ahead - perfect moment for questions while gemma4 thinks. 🙂")
    pause()

    # -------------------------------------------------------------------------
    step("SEQUENTIAL - the relay race")
    code(
        """
        pipeline = SequentialBuilder(participants=[researcher, writer],
                                     intermediate_output_from="all").build()
        async for event in pipeline.run("topic", stream=True): ...
        """
    )
    researcher = make_agent("Researcher", "Gather exactly 3 key facts on the topic as short bullets. Max 50 words.")
    writer = make_agent("Writer", "Turn the facts you receive into ONE crisp LinkedIn post of max 60 words with 2 hashtags.")
    # intermediate_output_from="all" -> also surface the Researcher's output, not just the last agent's.
    content_pipeline = SequentialBuilder(participants=[researcher, writer], intermediate_output_from="all").build()
    topic = "Why platform engineering teams adopt internal developer portals"
    user_says(topic)
    await stream_sequential(content_pipeline, topic)
    explain("\nThe Writer received the full conversation, including the Researcher's facts - the baton.")
    pause()

    # -------------------------------------------------------------------------
    step("CONCURRENT - the panel interview (fan-out / fan-in)")
    code(
        """
        review = (ConcurrentBuilder(participants=[legal, security, cost])
                  .with_aggregator(summarise_reviews)      # custom fan-in
                  .build())
        """
    )
    legal = make_agent("LegalReviewer", "Give ONE sentence on the main legal/compliance risk.")
    security = make_agent("SecurityReviewer", "Give ONE sentence on the main security risk.")
    cost = make_agent("CostEstimator", "Give ONE sentence with a rough monthly cost estimate and the main cost driver.")

    def summarise_reviews(results: list[AgentExecutorResponse]) -> str:
        # Plain-code aggregator: receives one AgentExecutorResponse per participant.
        print(dim(f"     [aggregator] received {len(results)} reviews"))
        return "\n".join(f"{r.executor_id:<17}: {r.agent_response.text.strip()}" for r in results)

    review_board = ConcurrentBuilder(participants=[legal, security, cost]).with_aggregator(summarise_reviews).build()
    proposal = "We plan to store customer passport scans in a public S3 bucket to speed up KYC checks."
    user_says(proposal)
    result = await review_board.run(proposal)
    print(green("\n     " + result.get_outputs()[0].replace("\n", "\n     ")))
    explain("\nAll three reviewers ran in parallel on the same input; plain code merged the verdicts.")
    pause()

    # -------------------------------------------------------------------------
    step("CONDITIONAL ROUTING - the triage desk")
    explain(
        """
        |                     ┌── Billing   ──> BillingSpecialist
        |  TriageExecutor ────┼── Technical ──> TechSupport
        |                     └── (default) ──> GeneralDesk
        The triage AGENT produces structured output; DETERMINISTIC switch-case edges do the routing.
        """
    )
    router = build_router_workflow()
    for msg in [
        "I was charged twice for my subscription this month.",
        "The mobile app crashes every time I open the settings page.",
        "Do you have an office in Bengaluru?",
    ]:
        user_says(msg)
        out = await router.run(msg)
        agent_says("Router workflow", out.get_outputs()[0])
    pause()

    # -------------------------------------------------------------------------
    step("WORKFLOW-AS-AGENT, and as a TOOL for another agent")
    explain(
        """
        workflow.as_agent() wraps a whole multi-agent pipeline behind the normal Agent interface
        (run, stream, sessions). .as_tool() turns that agent into a tool, so a 'manager' agent can
        delegate to the entire pipeline when it decides to.
        """
    )
    code(
        """
        content_agent = content_pipeline.as_agent(name="ContentPipeline")
        manager = Agent(..., tools=[content_agent.as_tool(name="create_linkedin_post",
                                       description="Research a topic and write a LinkedIn post")])
        """
    )
    fresh_pipeline = SequentialBuilder(participants=[
        make_agent("Researcher", "Gather exactly 3 key facts on the topic as short bullets. Max 50 words."),
        make_agent("Writer", "Turn the facts into ONE LinkedIn post of max 60 words with 2 hashtags."),
    ]).build()
    content_agent = fresh_pipeline.as_agent(name="ContentPipeline")
    info("type(content_agent)", type(content_agent).__name__)

    @function_middleware
    async def show_delegation(context, call_next):
        print(cyan(f"     🧑‍💼 manager delegated via tool {context.function.name}({dict(context.arguments)})"))
        await call_next()

    manager = make_agent(
        "MarketingManager",
        "You coordinate marketing work. For any request to write a post, call create_linkedin_post "
        "and return its result verbatim, prefixed with 'Draft ready:'.",
        tools=[content_agent.as_tool(name="create_linkedin_post",
                                     description="Research a topic and write a LinkedIn post about it",
                                     arg_description="The topic of the post")],
        middleware=[show_delegation],
    )
    ask_text = "Can you get me a LinkedIn post about observability for AI agents?"
    user_says(ask_text)
    response = await manager.run(ask_text)
    agent_says(manager.name, response.text)

    takeaways(
        [
            "SequentialBuilder = relay race; each agent sees the conversation so far.",
            "ConcurrentBuilder = parallel specialists; with_aggregator() lets plain code merge results.",
            "Let an agent CLASSIFY (structured output) and let deterministic edges ROUTE - auditable branching.",
            "workflow.as_agent() hides a whole pipeline behind the Agent interface; .as_tool() lets other agents "
            "call it - composition all the way down.",
            "Start with the high-level builders; drop to WorkflowBuilder when you need custom topology.",
        ]
    )


if __name__ == "__main__":
    asyncio.run(main())
