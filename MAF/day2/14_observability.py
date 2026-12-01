"""
Day 2 - Demo 14: OBSERVABILITY with OpenTelemetry
==================================================

Slide 16 concept
----------------
One user prompt can trigger several LLM calls, tool invocations and workflow hops.
Without tracing, debugging is guesswork - like flying an airliner at night with
the instrument panel switched off.

MAF is natively instrumented with OpenTelemetry (GenAI semantic conventions).
After ONE call to `configure_otel_providers(...)`, every:
    agent.run()        -> span "invoke_agent <name>"
    LLM round-trip     -> span "chat <model>"         (tokens, model, latency)
    tool execution     -> span "execute_tool <name>"  (arguments, result)
    workflow run/hop   -> spans "invoke_workflow", "executor.process", ...
is recorded automatically - no changes to your agent code.

Exporters decide WHERE spans go: console, Azure Monitor / Application Insights,
Aspire Dashboard, Jaeger, Grafana... In this demo we capture spans IN MEMORY and
draw the trace tree right in the terminal - no extra software needed.

Optional: send the same traces to a real UI (see commands.md):
    export OTEL_EXPORTER_OTLP_ENDPOINT=http://localhost:4318
    export OTEL_EXPORTER_OTLP_PROTOCOL=http/protobuf
    (then run Jaeger or the Aspire Dashboard in Docker)

What this demo shows
--------------------
  STEP 1  Enable instrumentation with one call.
  STEP 2  Trace an agent with tools -> span tree with latency & tokens.
  STEP 3  Look at the raw attributes of a "chat" span (GenAI semantic conventions).
  STEP 4  Trace a workflow that contains an agent.
  STEP 5  Turn spans into an ops report (slowest step, total tokens).

Run:
    python day2/14_observability.py
"""

import asyncio
import os
import sys
from pathlib import Path
from typing import Annotated, Never

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pydantic import Field  # noqa: E402

from agent_framework import Agent, Executor, WorkflowBuilder, WorkflowContext, handler, tool  # noqa: E402
from agent_framework.observability import configure_otel_providers  # noqa: E402

from common.demo_utils import (  # noqa: E402
    agent_says,
    banner,
    code,
    cyan,
    explain,
    get_chat_client,
    info,
    pause,
    step,
    takeaways,
    user_says,
)

# The trace-tree printer lives in common/tracing.py (shared with the Day 2 capstone).
# SPAN_EXPORTER is an OpenTelemetry InMemorySpanExporter: it keeps finished spans in a list.
from common.tracing import SPAN_EXPORTER, collect_spans, print_trace_tree, span_ms  # noqa: E402


# =============================================================================
# Things to trace
# =============================================================================
@tool
def get_service_health(service: Annotated[str, Field(description="Service name, e.g. payments")]) -> str:
    """Return current health metrics for an internal service."""
    data = {"payments": "error_rate=7.5% p95=2300ms", "search": "error_rate=0.1% p95=90ms"}
    return data.get(service.lower(), "unknown service")


@tool
def get_recent_deployments(service: Annotated[str, Field(description="Service name")]) -> str:
    """List deployments of a service in the last 24 hours."""
    return {"payments": "v4.2.1 deployed 35 minutes ago by team-billing"}.get(service.lower(), "none")


class AlertNormalizer(Executor):
    @handler
    async def normalize(self, alert: str, ctx: WorkflowContext[str]) -> None:
        await ctx.send_message(alert.strip())


class OnCallAssistant(Executor):
    def __init__(self, agent: Agent):
        super().__init__(id="oncall_assistant")
        self.agent = agent

    @handler
    async def investigate(self, alert: str, ctx: WorkflowContext[Never, str]) -> None:
        response = await self.agent.run(f"Investigate this alert and suggest one next action: {alert}")
        await ctx.yield_output(response.text)


async def main() -> None:
    banner(
        "DAY 2 - DEMO 14: Observability with OpenTelemetry",
        "The black-box flight recorder for agents, tools and workflows.",
    )
    pause()

    # -------------------------------------------------------------------------
    step("Enable instrumentation - one call")
    code(
        """
        from agent_framework.observability import configure_otel_providers

        configure_otel_providers(
            service_name="maf-training",
            exporters=[InMemorySpanExporter()],   # + OTLP automatically if OTEL_EXPORTER_OTLP_ENDPOINT is set
            enable_sensitive_data=True,           # include prompts/args/results - DEV ONLY!
        )
        """
    )
    configure_otel_providers(
        service_name="maf-training",
        exporters=[SPAN_EXPORTER],
        enable_sensitive_data=True,
    )
    otlp = os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT")
    info("In-memory exporter", "enabled (trace trees printed below)")
    info("OTLP exporter", f"ALSO sending to {otlp}" if otlp else "not configured (optional - see commands.md)")
    explain(
        "\n⚠️  enable_sensitive_data=True records prompts, tool arguments and results. Great for local "
        "debugging, but a privacy risk in production - keep it OFF there."
    )
    pause()

    # -------------------------------------------------------------------------
    step("Trace an agent with tools")
    sre_agent = Agent(
        client=get_chat_client(),
        name="SREAssistant",
        instructions="You are an SRE assistant. Use tools to check health and deployments. Answer in 2 sentences.",
        tools=[get_service_health, get_recent_deployments],
    )
    question = "Payments looks slow. Check its health and recent deployments - what's going on?"
    user_says(question)
    response = await sre_agent.run(question)
    agent_says(sre_agent.name, response.text)
    agent_spans = collect_spans()
    pause("Press Enter to see the TRACE of that single run()...")

    explain("Trace tree (parent -> children). Durations in green; tokens/args from span attributes:")
    print_trace_tree(agent_spans)
    explain(
        """

        Read it like a flame graph: the invoke_agent span covers the whole run; inside it you see
        each LLM round-trip (chat) and each tool execution, in order, with their own timings.
        """
    )
    pause()

    # -------------------------------------------------------------------------
    step("Inside a 'chat' span - GenAI semantic conventions")
    chat_span = next(s for s in agent_spans if s.name.startswith("chat"))
    explain(f"Attributes recorded on span '{chat_span.name}' (standard gen_ai.* keys any OTel backend understands):")
    for key, value in sorted((chat_span.attributes or {}).items()):
        text = str(value).replace("\n", " ")
        print(f"     {cyan(key):<45} {text[:70]}{'...' if len(text) > 70 else ''}")
    pause()

    # -------------------------------------------------------------------------
    step("Trace a workflow that contains an agent")
    normalizer = AlertNormalizer(id="alert_normalizer")
    assistant = OnCallAssistant(sre_agent)
    workflow = WorkflowBuilder(name="oncall_triage", start_executor=normalizer).add_edge(normalizer, assistant).build()
    alert = "  ALERT: payments p95 latency > 2s for 10 minutes  "
    user_says(alert.strip())
    result = await workflow.run(alert)
    agent_says("oncall_triage workflow", result.get_outputs()[0])
    workflow_spans = collect_spans()
    explain("\nWorkflow trace: workflow -> executor hops -> agent -> LLM calls & tools, all linked:")
    print_trace_tree(workflow_spans)
    pause()

    # -------------------------------------------------------------------------
    step("From spans to an ops report")
    all_spans = agent_spans + workflow_spans
    llm_spans = [s for s in all_spans if s.name.startswith("chat")]
    tool_spans = [s for s in all_spans if s.name.startswith("execute_tool")]
    tokens_in = sum(int((s.attributes or {}).get("gen_ai.usage.input_tokens", 0)) for s in llm_spans)
    tokens_out = sum(int((s.attributes or {}).get("gen_ai.usage.output_tokens", 0)) for s in llm_spans)
    slowest = max(all_spans, key=span_ms)
    slowest_leaf = max(llm_spans + tool_spans, key=span_ms)
    info("Spans recorded", len(all_spans))
    info("LLM calls", f"{len(llm_spans)}  (total {sum(map(span_ms, llm_spans)) / 1000:.1f}s)")
    info("Tool calls", f"{len(tool_spans)}  (total {sum(map(span_ms, tool_spans)):.1f} ms)")
    info("Tokens", f"in={tokens_in}  out={tokens_out}")
    info("Slowest span", f"{slowest.name} ({span_ms(slowest):,.0f} ms)")
    info("Slowest leaf operation", f"{slowest_leaf.name} ({span_ms(slowest_leaf):,.0f} ms)")
    explain(
        """

        In a real backend (App Insights, Aspire, Jaeger, Grafana) you get the same data as dashboards,
        alerts and per-request drill-down. Note how the LLM dominates latency - tools take milliseconds.
        Tip: `pip install agent-framework-devui` adds DevUI, a local web workbench to chat with agents,
        inspect workflow graphs and view traces.
        """
    )

    takeaways(
        [
            "configure_otel_providers() turns on tracing for agents, LLM calls, tools and workflows - no code changes.",
            "Spans follow OpenTelemetry GenAI conventions (gen_ai.*), so any OTel backend can display them.",
            "Choose exporters per environment: in-memory/console locally, OTLP to Aspire/Jaeger/Azure Monitor in prod.",
            "Use traces to find the slow hop, count tokens (cost) and see exactly which tools ran with which args.",
            "Keep enable_sensitive_data OFF in production - prompts and tool results may contain PII.",
        ]
    )


if __name__ == "__main__":
    asyncio.run(main())
