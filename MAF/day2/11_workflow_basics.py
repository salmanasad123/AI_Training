"""
Day 2 - Demo 11: GRAPH-BASED WORKFLOWS - Core Primitives
=========================================================

Slide 13 concept
----------------
When one agent loop is not enough, MAF's Workflow engine wires deterministic
functions and AI agents into a STRONGLY-TYPED DIRECTED GRAPH.
Analogy: an automated package-sorting facility.

The four primitives:
  1. EXECUTOR         -> a workstation (node). Subclass `Executor` and decorate
                         async methods with @handler - or use the @executor
                         decorator on a plain function.
  2. WORKFLOWCONTEXT  -> passed to every handler:
                           await ctx.send_message(x)  -> put a bin on the conveyor belt
                           await ctx.yield_output(x)  -> emit a FINAL workflow output
                         WorkflowContext[SendT, OutputT] declares both types.
  3. EDGES            -> conveyor belts: add_edge, fan-out, fan-in, conditions...
  4. WORKFLOWBUILDER  -> validates topology and TYPE COMPATIBILITY at .build() time,
                         before a single LLM token is spent.

This demo uses NO LLM at all - workflows are useful for plain code too.
(Demo 12 puts agents inside workflows.)

What this demo shows
--------------------
  STEP 1  The slide example: TextNormalizer -> WordCounter.
  STEP 2  Function-style executors with @executor.
  STEP 3  Fan-out / fan-in: parallel analysis of server logs (DevOps!).
  STEP 4  Streaming workflow EVENTS - see supersteps and executor hops.
  STEP 5  Build-time type validation catches wiring bugs.
  STEP 6  Visualise the graph as a Mermaid diagram.

Run:
    python day2/11_workflow_basics.py
"""

import asyncio
import re
import statistics
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Never

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from agent_framework import (  # noqa: E402
    Executor,
    TypeCompatibilityError,
    WorkflowBuilder,
    WorkflowContext,
    WorkflowViz,
    executor,
    handler,
)

from common.demo_utils import (  # noqa: E402
    banner,
    code,
    cyan,
    dim,
    explain,
    green,
    info,
    pause,
    red,
    step,
    takeaways,
    yellow,
)


# =============================================================================
# STEP 1: the slide example
# =============================================================================
class TextNormalizer(Executor):
    @handler
    async def normalize(self, raw_text: str, ctx: WorkflowContext[str]) -> None:
        # WorkflowContext[str] -> this handler SENDS str messages downstream
        cleaned = raw_text.strip().lower()
        print(dim(f"     [normalizer] {raw_text!r} -> {cleaned!r}"))
        await ctx.send_message(cleaned)


class WordCounter(Executor):
    @handler
    async def count(self, text: str, ctx: WorkflowContext[Never, dict]) -> None:
        # WorkflowContext[Never, dict] -> sends nothing, YIELDS a dict as final output
        words = text.split()
        print(dim(f"     [counter]    counted {len(words)} words"))
        await ctx.yield_output({"text": text, "word_count": len(words)})


# =============================================================================
# STEP 2: function-style executor
# =============================================================================
@executor(id="shouter")
async def shouter(text: str, ctx: WorkflowContext[Never, str]) -> None:
    """A plain function turned into a workflow node by @executor."""
    await ctx.yield_output(text.upper() + "!!!")


# =============================================================================
# STEP 3: fan-out / fan-in log analysis pipeline (typed messages = dataclasses)
# Fan-out means one step sends its data to multiple steps. Fan-in means multiple steps send their results to one step, which combines them.
# =============================================================================
@dataclass
class LogEntry:
    level: str
    service: str
    latency_ms: int


@dataclass
class Finding:
    analyzer: str
    summary: str


SAMPLE_LOGS = """
2026-11-24T10:00:01 INFO  checkout  latency=120ms
2026-11-24T10:00:02 ERROR payments  latency=2300ms
2026-11-24T10:00:03 INFO  search    latency=80ms
2026-11-24T10:00:04 WARN  checkout  latency=950ms
2026-11-24T10:00:05 ERROR payments  latency=2500ms
2026-11-24T10:00:06 INFO  search    latency=95ms
"""

LOG_RE = re.compile(r"\s(INFO|WARN|ERROR)\s+(\w+)\s+latency=(\d+)ms")


class LogParser(Executor):
    @handler
    async def parse(self, raw: str, ctx: WorkflowContext[list[LogEntry]]) -> None:
        entries = [LogEntry(m[1], m[2], int(m[3])) for m in LOG_RE.finditer(raw)]
        print(dim(f"     [parser]          parsed {len(entries)} log entries -> fan-out to 3 analyzers"))
        await ctx.send_message(entries)


class ErrorRateAnalyzer(Executor):
    @handler
    async def analyze(self, entries: list[LogEntry], ctx: WorkflowContext[Finding]) -> None:
        errors = [e for e in entries if e.level == "ERROR"]
        rate = 100 * len(errors) / len(entries)
        print(dim(f"     [error-rate]      {len(errors)} errors"))
        await ctx.send_message(Finding("error-rate", f"{rate:.0f}% of requests failed"))


class LatencyAnalyzer(Executor):
    @handler
    async def analyze(self, entries: list[LogEntry], ctx: WorkflowContext[Finding]) -> None:
        latencies = [e.latency_ms for e in entries]
        print(dim("     [latency]         computing p50 / max"))
        await ctx.send_message(Finding("latency", f"p50={statistics.median(latencies):.0f}ms max={max(latencies)}ms"))


class HotspotAnalyzer(Executor):
    @handler
    async def analyze(self, entries: list[LogEntry], ctx: WorkflowContext[Finding]) -> None:
        bad = [e.service for e in entries if e.level in ("ERROR", "WARN")]
        worst = max(set(bad), key=bad.count) if bad else "none"
        print(dim("     [hotspot]         finding the noisiest service"))
        await ctx.send_message(Finding("hotspot", f"most problematic service: {worst}"))


class ReportBuilder(Executor):
    @handler
    async def build_report(self, findings: list[Finding], ctx: WorkflowContext[Never, str]) -> None:
        # FAN-IN: this handler receives a LIST with one message from EACH upstream analyzer.
        print(dim(f"     [report]          fan-in received {len(findings)} findings"))
        report = "\n".join(f"- {f.analyzer:<11}: {f.summary}" for f in findings)
        await ctx.yield_output("INCIDENT REPORT\n" + report)


def build_log_workflow():
    parser = LogParser(id="parser")
    analyzers = [ErrorRateAnalyzer(id="error_rate"), LatencyAnalyzer(id="latency"), HotspotAnalyzer(id="hotspot")]
    report = ReportBuilder(id="report")
    return (
        WorkflowBuilder(name="log_analysis", start_executor=parser)
        .add_fan_out_edges(parser, analyzers)   # 1 -> many (parallel in the same superstep)
        .add_fan_in_edges(analyzers, report)    # many -> 1 (waits for ALL, delivers a list)
        .build()
    )


async def main() -> None:
    banner(
        "DAY 2 - DEMO 11: Graph-Based Workflows - Core Primitives",
        "Executors, WorkflowContext, Edges and WorkflowBuilder - no LLM required.",
    )
    pause()

    # -------------------------------------------------------------------------
    step("Executors + edge + builder (the slide example)")
    code(
        """
        workflow = (
            WorkflowBuilder(start_executor=normalizer)
            .add_edge(normalizer, counter)
            .build()                      # validates types & topology
        )
        result = await workflow.run("  Hello Microsoft Agent Framework!  ")
        """
    )
    normalizer = TextNormalizer(id="normalizer")
    counter = WordCounter(id="counter")
    workflow = WorkflowBuilder(start_executor=normalizer).add_edge(normalizer, counter).build()
    result = await workflow.run("  Hello Microsoft Agent Framework!  ")
    info("result.get_outputs()", result.get_outputs())
    info("Final state", result.get_final_state())
    pause()

    # -------------------------------------------------------------------------
    step("Function-style executors with @executor")
    code(
        """
        @executor(id="shouter")
        async def shouter(text: str, ctx: WorkflowContext[Never, str]) -> None:
            await ctx.yield_output(text.upper() + "!!!")
        """
    )
    normalizer2 = TextNormalizer(id="normalizer")
    wf2 = WorkflowBuilder(start_executor=normalizer2).add_edge(normalizer2, shouter).build()
    info("Output", (await wf2.run("  Workflows Are Fun  ")).get_outputs())
    explain("\nUse classes when a node has state/config or several handlers; functions for small steps.")
    pause()

    # -------------------------------------------------------------------------
    step("Fan-out / fan-in: parallel log analysis")
    explain(
        """
        |              ┌──> ErrorRateAnalyzer ──┐
        |  LogParser ──┼──> LatencyAnalyzer   ──┼──> ReportBuilder
        |              └──> HotspotAnalyzer   ──┘
        Messages are typed dataclasses (LogEntry, Finding) - the 'standardised bins' on the belts.
        """
    )
    print(dim("     " + SAMPLE_LOGS.strip().replace("\n", "\n     ")))
    log_wf = build_log_workflow()
    result = await log_wf.run(SAMPLE_LOGS)
    print(green("\n     " + result.get_outputs()[0].replace("\n", "\n     ")))
    pause()

    # -------------------------------------------------------------------------
    step("Streaming workflow EVENTS")
    explain(
        """
        run(..., stream=True) yields WorkflowEvents. The engine runs in SUPERSTEPS: all messages
        produced in one superstep are delivered together in the next (the three analyzers run
        in the SAME superstep). These events power progress UIs, logs and debugging.
        """
    )
    async for event in build_log_workflow().run(SAMPLE_LOGS, stream=True):
        if event.type in ("superstep_started", "superstep_completed"):
            print(cyan(f"     ── {event.type}"))
        elif event.type in ("executor_invoked", "executor_completed"):
            print(f"        {event.type:<20} {yellow(event.executor_id)}")
        elif event.type == "output":
            print(green(f"     📦 output event from {event.executor_id}"))
    pause()

    # -------------------------------------------------------------------------
    step("Build-time type validation")
    explain(
        """
        LogParser SENDS list[LogEntry]. WordCounter only ACCEPTS str. Wiring them together is a bug -
        and WorkflowBuilder refuses to build it. Caught at startup, not at 3 AM in production.
        """
    )
    try:
        bad_parser = LogParser(id="parser")
        WorkflowBuilder(start_executor=bad_parser).add_edge(bad_parser, WordCounter(id="counter")).build()
    except TypeCompatibilityError as exc:
        print(red(f"     ❌ {type(exc).__name__}: {str(exc)[:200]}"))
    pause()

    # -------------------------------------------------------------------------
    step("Visualise the graph (Mermaid)")
    explain("WorkflowViz exports Mermaid / Graphviz. Paste this into https://mermaid.live or a Markdown file:")
    print(green("     " + WorkflowViz(log_wf).to_mermaid().replace("\n", "\n     ")))

    takeaways(
        [
            "Executors are nodes: subclass Executor + @handler, or decorate a function with @executor.",
            "WorkflowContext[SendT, OutputT]: send_message() passes data on; yield_output() emits final results.",
            "Edges define routing: add_edge, add_fan_out_edges (parallel), add_fan_in_edges (gather a list).",
            "WorkflowBuilder.build() validates topology and message types BEFORE anything runs.",
            "Stream events (stream=True) to observe supersteps and executor hops in real time.",
            "Workflows do not need LLMs - mix deterministic code and agents freely (next demo).",
        ]
    )


if __name__ == "__main__":
    asyncio.run(main())
