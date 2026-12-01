"""
common/demo_utils.py
====================

Small helper toolkit shared by EVERY demo program in this training.

Why does this file exist?
-------------------------
We want each demo file to focus 100% on the Microsoft Agent Framework (MAF)
concept it teaches. All the "presentation" plumbing lives here:

  * get_chat_client()  -> ONE place that builds the Ollama chat client
                          (model = gemma4:latest by default).
  * banner / step      -> pretty, colourful section headers in the terminal.
  * pause()            -> "Press Enter to continue" so the instructor can
                          explain each step before the program moves on.
  * explain / info     -> consistently formatted narration lines.
  * takeaways()        -> the "Key Takeaways" box printed at the end of each demo.

Environment variables (all optional, put them in a `.env` file or export them):
  OLLAMA_HOST     default: http://localhost:11434
  OLLAMA_MODEL    default: gemma4:latest
  MAF_NO_PAUSE    set to "1" to skip all "Press Enter" pauses (useful for
                  rehearsals / automated runs).
  NO_COLOR        set to anything to disable terminal colours.
"""

from __future__ import annotations

import os
import sys
import textwrap
from typing import Iterable

# MAF does NOT auto-load .env files - we must do it explicitly at startup.
# Every demo imports this module first, so loading here covers all demos.
from dotenv import load_dotenv

load_dotenv()

# ---------------------------------------------------------------------------
# Model configuration (single source of truth for every demo)
# ---------------------------------------------------------------------------
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_BASE_URL = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")
OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL", "openai/gpt-4o-mini")

OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "gemma4:latest")

# LLM_PROVIDER: "openrouter" or "ollama". Default: openrouter if a key is set, else ollama.
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "openrouter" if OPENROUTER_API_KEY else "ollama").lower()

if LLM_PROVIDER == "openrouter":
    # Keep these two names so every demo (which prints/uses them) keeps working.
    OLLAMA_HOST = OPENROUTER_BASE_URL
    OLLAMA_MODEL = OPENROUTER_MODEL


def _openrouter_client_class():
    """OpenAI-compatible Chat Completions client pointed at OpenRouter."""
    from agent_framework.openai import OpenAIChatCompletionClient

    class OpenRouterChatClient(OpenAIChatCompletionClient):
        # Ollama-only options used by the demos (e.g. "think": False for gemma4).
        # The OpenAI API would reject them, so we drop them here - demo code stays identical.
        OLLAMA_ONLY_OPTIONS = {"think"}

        def _prepare_options(self, messages, options):
            options = {k: v for k, v in options.items() if k not in self.OLLAMA_ONLY_OPTIONS}
            return super()._prepare_options(messages, options)

    return OpenRouterChatClient


def get_chat_client(**kwargs):
    """
    Build the MAF chat client used by EVERY demo.

    * openrouter -> OpenAI-compatible client against https://openrouter.ai (needs OPENROUTER_API_KEY)
    * ollama     -> `OllamaChatClient` for a LOCAL Ollama server

    Every Agent in this training receives one of these. Swapping providers means
    changing ONLY this function - agent code stays identical.
    """
    if LLM_PROVIDER == "openrouter":
        if not OPENROUTER_API_KEY:
            raise RuntimeError("LLM_PROVIDER=openrouter but OPENROUTER_API_KEY is not set (put it in .env).")
        client_cls = _openrouter_client_class()
        return client_cls(model=OPENROUTER_MODEL, api_key=OPENROUTER_API_KEY, base_url=OPENROUTER_BASE_URL, **kwargs)

    from agent_framework.ollama import OllamaChatClient

    return OllamaChatClient(host=OLLAMA_HOST, model=OLLAMA_MODEL, **kwargs)


# ---------------------------------------------------------------------------
# Terminal colours (pure ANSI codes, no extra dependency)
# ---------------------------------------------------------------------------
_USE_COLOR = sys.stdout.isatty() and "NO_COLOR" not in os.environ


def _c(code: str, text: str) -> str:
    return f"\033[{code}m{text}\033[0m" if _USE_COLOR else text


def bold(t: str) -> str:
    return _c("1", t)


def cyan(t: str) -> str:
    return _c("36", t)


def green(t: str) -> str:
    return _c("32", t)


def yellow(t: str) -> str:
    return _c("33", t)


def red(t: str) -> str:
    return _c("31", t)


def magenta(t: str) -> str:
    return _c("35", t)


def dim(t: str) -> str:
    return _c("2", t)


WIDTH = 88


# ---------------------------------------------------------------------------
# Narration helpers
# ---------------------------------------------------------------------------
def banner(title: str, subtitle: str = "") -> None:
    """Big header printed once at the start of each demo."""
    line = "=" * WIDTH
    print("\n" + cyan(line))
    print(bold(cyan(f"  {title}")))
    if subtitle:
        for row in textwrap.wrap(subtitle, WIDTH - 4):
            print(cyan(f"  {row}"))
    print(cyan(line))
    print(dim(f"  Provider: {LLM_PROVIDER}  |  Model: {OLLAMA_MODEL}  |  Endpoint: {OLLAMA_HOST}"))


_step_counter = 0


def step(title: str) -> None:
    """Numbered step header - one per concept inside a demo."""
    global _step_counter
    _step_counter += 1
    print("\n" + yellow("-" * WIDTH))
    print(bold(yellow(f"  STEP {_step_counter}: {title}")))
    print(yellow("-" * WIDTH))


def explain(text: str) -> None:
    """
    Narration paragraph: 'what is about to happen and why'.

    Consecutive lines are re-flowed into one paragraph. A line starting with
    '-', '*', '•', '|' or a digit (e.g. '1.') starts a new row so bullet lists
    and mini diagrams keep their shape. A row starting with '|' is printed
    verbatim (the '|' marker itself is removed) - use it for ASCII diagrams.
    """
    rows: list[str] = []
    for raw in textwrap.dedent(text).strip().split("\n"):
        line = raw.strip()
        starts_new = (
            not rows
            or not line
            or not rows[-1]
            or rows[-1][:1] == "|"
            or line[0] in "-*•|"
            or line[:1].isdigit()
        )
        if starts_new:
            rows.append(line)
        else:
            rows[-1] += " " + line
    for row in rows:
        if row[:1] == "|":
            # '|' marks a verbatim row (diagrams) - print as-is without the marker.
            print(f"  {row[1:]}")
            continue
        # Bullet rows get a hanging indent so wrapped text lines up under the bullet text.
        hang = "  " if row[:1] in "-*•" or row[:1].isdigit() else ""
        for i, piece in enumerate(textwrap.wrap(row, WIDTH - 4 - len(hang)) or [""]):
            print(f"  {hang if i else ''}{piece}")


def info(label: str, value: object = "") -> None:
    """Key/value line, e.g. info('Agent name', agent.name)."""
    print(f"  {magenta('>')} {bold(label)}: {value}" if value != "" else f"  {magenta('>')} {label}")


def code(snippet: str) -> None:
    """Show a short code snippet the audience should focus on."""
    print(dim("  ┌" + "─" * (WIDTH - 4)))
    for row in textwrap.dedent(snippet).strip("\n").split("\n"):
        print(dim("  │ ") + green(row))
    print(dim("  └" + "─" * (WIDTH - 4)))


def agent_says(name: str, text: str) -> None:
    """Pretty-print an agent's final answer."""
    print(f"\n  {bold(green(f'🤖 {name}:'))}")
    for para in (text or "").strip().split("\n"):
        for row in textwrap.wrap(para, WIDTH - 6) or [""]:
            print(f"     {row}")


def user_says(text: str) -> None:
    """Pretty-print what the 'user' sends to the agent."""
    print(f"\n  {bold(cyan('🧑 User:'))} {text}")


def warn(text: str) -> None:
    print(f"  {red('!')} {red(text)}")


def pause(msg: str = "Press Enter to continue...") -> None:
    """
    Wait for the participant to hit Enter.

    This keeps the demo paced so the instructor can explain each step.
    Set MAF_NO_PAUSE=1 to run straight through.
    """
    if os.getenv("MAF_NO_PAUSE") == "1":
        return
    try:
        input("\n  " + dim(f"⏎  {msg}"))
    except EOFError:
        # Non-interactive stdin (e.g. piped) - just continue.
        pass


def ask(prompt: str, default: str = "") -> str:
    """
    Ask the participant for free-text input (used for interactive parts such as
    human-in-the-loop approvals). Falls back to `default` when MAF_NO_PAUSE=1.
    """
    if os.getenv("MAF_NO_PAUSE") == "1":
        print(f"  {prompt}{default}  {dim('(auto-answered: MAF_NO_PAUSE=1)')}")
        return default
    try:
        answer = input(f"  {bold(prompt)}").strip()
    except EOFError:
        answer = ""
    return answer or default


def takeaways(items: Iterable[str]) -> None:
    """Final 'Key Takeaways' box printed at the end of every demo."""
    print("\n" + green("=" * WIDTH))
    print(bold(green("  🎯 KEY TAKEAWAYS")))
    print(green("=" * WIDTH))
    for i, item in enumerate(items, 1):
        rows = textwrap.wrap(item, WIDTH - 8)
        print(f"  {bold(str(i) + '.')} {rows[0]}")
        for row in rows[1:]:
            print(f"     {row}")
    print(green("=" * WIDTH) + "\n")


def describe_messages(messages) -> None:
    """
    Print a compact, human-readable trace of a list of MAF `Message` objects.

    Each Message has a `role` (user / assistant / tool / system) and a list of
    `contents`. Content items have a `.type` such as:
      text            -> normal text
      text_reasoning  -> the model's "thinking" (gemma4 supports reasoning)
      function_call   -> the LLM ASKING us to run a tool
      function_result -> the tool's return value we sent back to the LLM
    """
    for i, msg in enumerate(messages, 1):
        role = str(msg.role)
        for content in msg.contents:
            ctype = getattr(content, "type", type(content).__name__)
            if ctype == "function_call":
                detail = f"{content.name}({content.arguments})"
                label = yellow("function_call  ")
            elif ctype == "function_result":
                detail = str(content.result)
                label = green("function_result")
            elif ctype == "text_reasoning":
                detail = (content.text or "").replace("\n", " ")
                label = dim("text_reasoning ")
            else:
                detail = (getattr(content, "text", None) or str(content)).replace("\n", " ")
                label = cyan(f"{ctype:<15}")
            if len(detail) > 110:
                detail = detail[:107] + "..."
            print(f"   {i:>2}. [{role:<9}] {label} {detail}")
