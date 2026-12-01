"""
00_check_setup.py  -  PRE-FLIGHT CHECK (run this FIRST!)
=========================================================

Goal
----
Before the workshop starts, make sure YOUR laptop is ready:

  1. Python version is >= 3.11 (required by Microsoft Agent Framework).
  2. All required Python packages are installed in the virtual environment.
  3. The Ollama server is running and reachable.
  4. The `gemma4:latest` model is pulled locally.
  5. One tiny end-to-end call through Microsoft Agent Framework (MAF) works.

If every check shows a green ✅ you are ready for Day 1 and Day 2.

Run:
    python 00_check_setup.py
"""

import asyncio
import importlib.metadata as md
import sys
import time
from pathlib import Path

# Make the shared `common` package importable no matter where you run from.
sys.path.insert(0, str(Path(__file__).resolve().parent))

from common.demo_utils import (  # noqa: E402
    LLM_PROVIDER,
    OPENROUTER_API_KEY,
    OLLAMA_HOST,
    OLLAMA_MODEL,
    banner,
    explain,
    get_chat_client,
    green,
    info,
    pause,
    red,
    step,
    takeaways,
)

REQUIRED_PACKAGES = [
    "agent-framework-core",
    "agent-framework-ollama",
    "agent-framework-openai",
    "agent-framework-orchestrations",
    "ollama",
    "pydantic",
    "python-dotenv",
    "opentelemetry-sdk",
]

OK = green("✅")
FAIL = red("❌")


def check_python() -> bool:
    """MAF requires Python 3.11 or newer."""
    v = sys.version_info
    ok = (v.major, v.minor) >= (3, 11)
    info(f"{OK if ok else FAIL} Python version", f"{v.major}.{v.minor}.{v.micro}  (need >= 3.11)")
    info("   Interpreter", sys.executable)
    if ".venv" not in sys.executable and "venv" not in sys.executable:
        print(red("   Hint: it looks like you are NOT inside the virtual environment. See commands.md"))
    return ok


def check_packages() -> bool:
    """Look up the installed version of every package we need."""
    all_ok = True
    for pkg in REQUIRED_PACKAGES:
        try:
            version = md.version(pkg)
            info(f"{OK} {pkg}", version)
        except md.PackageNotFoundError:
            info(f"{FAIL} {pkg}", "NOT INSTALLED  ->  pip install -r requirements.txt")
            all_ok = False
    return all_ok


def check_ollama() -> bool:
    """Talk to the Ollama server directly (no MAF yet) and list local models."""
    if LLM_PROVIDER == "openrouter":
        ok = bool(OPENROUTER_API_KEY)
        info(f"{OK if ok else FAIL} OpenRouter API key", "found in .env" if ok else "MISSING -> add OPENROUTER_API_KEY to .env")
        info("   Model", OLLAMA_MODEL)
        return ok
    try:
        import ollama

        client = ollama.Client(host=OLLAMA_HOST)
        models = [m.model for m in client.list().models]
    except Exception as exc:  # noqa: BLE001 - we want to show ANY connection problem
        info(f"{FAIL} Ollama server", f"not reachable at {OLLAMA_HOST} ({exc})")
        print(red("   Hint: start Ollama with `ollama serve` (or open the Ollama desktop app)."))
        return False

    info(f"{OK} Ollama server", f"reachable at {OLLAMA_HOST}")
    info("   Local models", ", ".join(models) or "(none)")
    if OLLAMA_MODEL not in models:
        info(f"{FAIL} Model {OLLAMA_MODEL}", f"NOT pulled  ->  ollama pull {OLLAMA_MODEL}")
        return False
    info(f"{OK} Model {OLLAMA_MODEL}", "available")
    return True


async def check_maf_call() -> bool:
    """One real LLM round-trip through MAF's Agent abstraction."""
    from agent_framework import Agent

    agent = Agent(
        client=get_chat_client(),
        name="SetupCheckAgent",
        instructions="Reply with exactly: READY",
    )
    start = time.perf_counter()
    try:
        response = await agent.run("Are you ready for the Microsoft Agent Framework workshop?")
    except Exception as exc:  # noqa: BLE001
        info(f"{FAIL} MAF -> Ollama call failed", exc)
        return False
    elapsed = time.perf_counter() - start
    info(f"{OK} MAF Agent replied", f"{response.text.strip()!r} in {elapsed:.1f}s")
    print("   (The first call can be slow - Ollama loads the model into memory.)")
    return True


async def main() -> None:
    banner(
        "00 - PRE-FLIGHT CHECK",
        "Verifies Python, packages, Ollama and the gemma4 model before the workshop.",
    )

    step("Python interpreter")
    explain("Microsoft Agent Framework (Python) requires Python 3.11+.")
    py_ok = check_python()
    pause()

    step("Required Python packages")
    explain("These come from requirements.txt. Versions are pinned so everyone runs the same code.")
    pkg_ok = check_packages()
    pause()

    step("Ollama server & model")
    explain("All demos call a LOCAL model through Ollama - no API keys, no cloud cost.")
    ollama_ok = check_ollama()
    pause()

    maf_ok = False
    if py_ok and pkg_ok and ollama_ok:
        step("End-to-end call through Microsoft Agent Framework")
        explain("Creating a tiny Agent and sending one prompt to gemma4 via OllamaChatClient...")
        maf_ok = await check_maf_call()
    else:
        print(red("\n  Skipping the end-to-end call until the issues above are fixed."))

    print()
    if maf_ok:
        print(green("  🎉 ALL CHECKS PASSED - you are ready for the workshop!"))
    else:
        print(red("  ⚠️  Some checks failed. Fix them using the hints above / commands.md."))

    takeaways(
        [
            "MAF Python needs Python 3.11+ and is installed in modular pieces "
            "(agent-framework-core + provider connectors such as agent-framework-ollama).",
            "Ollama runs the LLM locally; MAF talks to it through OllamaChatClient.",
            "Always work inside the project virtual environment (.venv) so versions match.",
        ]
    )


if __name__ == "__main__":
    asyncio.run(main())
