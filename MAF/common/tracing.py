"""
common/tracing.py
=================

Helpers that turn OpenTelemetry spans into a readable tree in the terminal.
Used by day2/14_observability.py and day2/15_day2_capstone.py.

How it works:
  1. setup_tracing() calls MAF's `configure_otel_providers(...)` with an
     InMemorySpanExporter, so every finished span is kept in a Python list.
     (If OTEL_EXPORTER_OTLP_ENDPOINT is set, MAF ALSO exports via OTLP.)
  2. collect_spans() flushes and returns the spans recorded since the last call.
  3. print_trace_tree() rebuilds parent/child relations and prints them like
     a flame graph: name, duration, tokens, tool arguments and results.
"""

from __future__ import annotations

from opentelemetry import trace
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

from common.demo_utils import bold, cyan, dim, green, magenta, yellow

SPAN_EXPORTER = InMemorySpanExporter()
_configured = False


def setup_tracing(service_name: str = "maf-training", sensitive: bool = True) -> None:
    """Enable MAF's OpenTelemetry instrumentation once per process."""
    global _configured
    if _configured:
        return
    from agent_framework.observability import configure_otel_providers

    configure_otel_providers(
        service_name=service_name,
        exporters=[SPAN_EXPORTER],
        enable_sensitive_data=sensitive,  # records prompts/args/results - DEV ONLY
    )
    _configured = True


def collect_spans() -> list:
    """Flush pending spans and return everything recorded so far, then reset the buffer."""
    trace.get_tracer_provider().force_flush()
    spans = list(SPAN_EXPORTER.get_finished_spans())
    SPAN_EXPORTER.clear()
    return spans


def span_ms(span) -> float:
    return (span.end_time - span.start_time) / 1e6


def _summary(span) -> str:
    a = span.attributes or {}
    bits = []
    if "gen_ai.usage.input_tokens" in a:
        bits.append(f"tokens in={a['gen_ai.usage.input_tokens']} out={a.get('gen_ai.usage.output_tokens')}")
    if "gen_ai.tool.call.arguments" in a:
        bits.append(f"args={a['gen_ai.tool.call.arguments']}")
    if "gen_ai.tool.call.result" in a:
        bits.append(f"result={str(a['gen_ai.tool.call.result'])[:50]!r}")
    return "  " + dim(" | ".join(bits)) if bits else ""


def _colour(name: str) -> str:
    if name.startswith(("invoke_agent", "invoke_workflow")):
        return bold(cyan(name))
    if name.startswith("chat"):
        return magenta(name)
    if name.startswith("execute_tool"):
        return yellow(name)
    return name


def print_trace_tree(spans, hide_prefixes: tuple[str, ...] = ()) -> None:
    """
    Print spans as a tree. Spans whose name starts with one of `hide_prefixes`
    are skipped, and their children are attached to the nearest visible ancestor.
    """
    by_id = {s.context.span_id: s for s in spans}

    def visible(s) -> bool:
        return not s.name.startswith(hide_prefixes) if hide_prefixes else True

    def visible_parent(s):
        parent = by_id.get(s.parent.span_id) if s.parent else None
        while parent is not None and not visible(parent):
            parent = by_id.get(parent.parent.span_id) if parent.parent else None
        return parent.context.span_id if parent is not None else None

    children: dict[int | None, list] = {}
    for s in spans:
        if visible(s):
            children.setdefault(visible_parent(s), []).append(s)

    def walk(span, prefix: str, last: bool) -> None:
        connector = "└─ " if last else "├─ "
        print(f"     {prefix}{connector}{_colour(span.name)}  {green(f'{span_ms(span):,.0f} ms')}{_summary(span)}")
        kids = sorted(children.get(span.context.span_id, []), key=lambda s: s.start_time)
        for i, kid in enumerate(kids):
            walk(kid, prefix + ("   " if last else "│  "), i == len(kids) - 1)

    roots = sorted(children.get(None, []), key=lambda s: s.start_time)
    for i, root in enumerate(roots):
        walk(root, "", i == len(roots) - 1)


def usage_report(spans) -> dict:
    """Aggregate LLM calls, tool calls, tokens and total duration from a list of spans."""
    llm = [s for s in spans if s.name.startswith("chat")]
    tools = [s for s in spans if s.name.startswith("execute_tool")]
    roots = [s for s in spans if s.name.startswith("invoke_workflow")] or [s for s in spans if s.parent is None]
    return {
        "llm_calls": len(llm),
        "tool_calls": len(tools),
        "tokens_in": sum(int((s.attributes or {}).get("gen_ai.usage.input_tokens", 0)) for s in llm),
        "tokens_out": sum(int((s.attributes or {}).get("gen_ai.usage.output_tokens", 0)) for s in llm),
        "duration_ms": max((span_ms(s) for s in roots), default=0.0),
    }
