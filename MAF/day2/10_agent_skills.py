"""
Day 2 - Demo 10: AGENT SKILLS - Progressive Disclosure of Expertise
====================================================================

Slide 12 concept
----------------
Stuffing every SOP, schema and script into one giant system prompt wastes tokens,
dilutes the model's attention and is a maintenance nightmare.

Agent Skills use PROGRESSIVE DISCLOSURE (the physician's clipboard):
  1. ADVERTISE -> only skill NAMES + short DESCRIPTIONS go into the system prompt
                 (the table of contents on the clipboard).
  2. LOAD      -> when a task matches, the agent calls the built-in `load_skill`
                 tool to fetch the full SKILL.md (pull the binder off the shelf).
  3. RESOURCES -> `read_skill_resource` reads bundled reference files (dosage chart).
     SCRIPTS   -> `run_skill_script` runs deterministic helper scripts (calibrated calculator).

Skill layout used in this demo (see day2/skills/):
    skills/
    ├── expense-policy/
    │   ├── SKILL.md                  YAML frontmatter (name, description) + Markdown SOP
    │   ├── limits.md                 resource, read on demand
    │   └── scripts/calc_reimbursement.py   script, executed on demand
    └── incident-response/
        ├── SKILL.md
        └── severity-matrix.md

What this demo shows
--------------------
  STEP 1  The cost of prompt bloat vs. advertising.
  STEP 2  Create a SkillsProvider and look at EXACTLY what it injects (advertise phase).
  STEP 3  Expense question -> load_skill -> read_skill_resource -> run_skill_script.
  STEP 4  Incident question -> a different skill is loaded.
  STEP 5  Unrelated question -> no skill is loaded at all.

Run:
    python day2/10_agent_skills.py
"""

import asyncio
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from agent_framework import Agent, SessionContext, SkillsProvider, function_middleware  # noqa: E402

from common.demo_utils import (  # noqa: E402
    agent_says,
    banner,
    bold,
    code,
    dim,
    explain,
    get_chat_client,
    info,
    pause,
    step,
    takeaways,
    user_says,
    yellow,
)

SKILLS_DIR = Path(__file__).resolve().parent / "skills"


# =============================================================================
# Script runner: HOW file-based skill scripts are executed is YOUR decision.
# Here: a local subprocess with a timeout. In production you might use a sandbox
# or a hosted code-execution environment. Only run scripts from TRUSTED skills!
# =============================================================================
def subprocess_script_runner(skill, script, args=None) -> str:
    # The LLM may send named args {"category": "meals"} or CLI-style ["--category", "meals"].
    if isinstance(args, dict):
        cli_args = [part for k, v in args.items() for part in (f"--{k}", str(v))]
    else:
        cli_args = [str(a) for a in (args or [])]
    print(dim(f"        🐍 script runner: python {Path(script.full_path).name} {' '.join(cli_args)}"))
    completed = subprocess.run(
        [sys.executable, script.full_path, *cli_args],
        capture_output=True, text=True, timeout=20,
    )
    return completed.stdout.strip() or completed.stderr.strip()


# Function middleware (Demo 09!) - lets us SEE every skill tool the agent calls.
@function_middleware
async def skill_call_logger(context, call_next) -> None:
    print(yellow(f"     🧰 agent called {bold(context.function.name)}({dict(context.arguments)})"))
    await call_next()


def char_count(paths) -> int:
    return sum(p.stat().st_size for p in paths)


async def main() -> None:
    banner(
        "DAY 2 - DEMO 10: Agent Skills - Progressive Disclosure",
        "Advertise skills cheaply, load full SOPs, resources and scripts only when needed.",
    )
    pause()

    # -------------------------------------------------------------------------
    step("The cost of prompt bloat")
    all_files = [p for p in SKILLS_DIR.rglob("*") if p.is_file() and p.suffix in (".md", ".py")]
    explain("Option A: paste every SOP, table and script into the system prompt on EVERY call.")
    info("Files", len(all_files))
    info("Characters sent on every call", f"{char_count(all_files):,}  (~{char_count(all_files) // 4:,} tokens)")
    explain(
        """
        Two skills is small - real organisations have hundreds of SOPs. Bloated prompts cost money
        on every call and dilute the model's attention ('lost in the middle').
        Option B (Skills): advertise only names + descriptions; load the rest on demand.
        """
    )
    pause()

    # -------------------------------------------------------------------------
    step("Create the SkillsProvider and inspect the ADVERTISE phase")
    code(
        """
        skills_provider = SkillsProvider.from_paths(
            SKILLS_DIR,
            script_runner=subprocess_script_runner,     # how scripts get executed
            disable_load_skill_approval=True,           # by default EVERY skill tool needs
            disable_read_skill_resource_approval=True,  # human approval - we trust our own
            disable_run_skill_script_approval=True,     # skills in this demo
        )
        agent = Agent(..., context_providers=[skills_provider])
        """
    )
    skills_provider = SkillsProvider.from_paths(
        SKILLS_DIR,
        script_runner=subprocess_script_runner,
        disable_load_skill_approval=True,
        disable_read_skill_resource_approval=True,
        disable_run_skill_script_approval=True,
    )
    agent = Agent(
        client=get_chat_client(),
        name="OperationsSpecialist",
        instructions="You are an operations specialist. Use your skills whenever a task matches a documented SOP.",
        context_providers=[skills_provider],  # SkillsProvider IS a ContextProvider (Demo 07!)
        middleware=[skill_call_logger],
    )

    # Peek behind the curtain: call the provider's before_run hook ourselves.
    preview = SessionContext(input_messages=[])
    await skills_provider.before_run(agent=agent, session=agent.create_session(), context=preview, state={})
    advertised = "\n".join(preview.instructions)
    explain("SkillsProvider is just a ContextProvider. Its before_run() injects these instructions:")
    print(dim("     " + advertised.replace("\n", "\n     ")))
    info("Tools it adds", [t.name for t in preview.tools])
    info("Advertised characters", f"{len(advertised):,}  vs. {char_count(all_files):,} for everything")
    pause()

    # -------------------------------------------------------------------------
    step("Expense question -> load skill -> read resource -> run script")
    q1 = "I spent $120 on a client dinner yesterday. How much will I get reimbursed?"
    user_says(q1)
    r1 = await agent.run(q1)
    agent_says(agent.name, r1.text)
    explain(
        """

        The agent pulled the right binder (expense-policy), read the limits table, and let a
        DETERMINISTIC script do the arithmetic - then wrote the answer in the SOP's format.
        """
    )
    pause()

    # -------------------------------------------------------------------------
    step("Incident question -> a different skill")
    q2 = "Checkout is returning HTTP 500 for all customers since 10 minutes. What do we do?"
    user_says(q2)
    r2 = await agent.run(q2)
    agent_says(agent.name, r2.text)
    pause()

    # -------------------------------------------------------------------------
    step("Unrelated question -> no skill loaded")
    q3 = "What's the difference between a process and a thread? One sentence."
    user_says(q3)
    r3 = await agent.run(q3)
    agent_says(agent.name, r3.text)
    explain("\nNo 🧰 lines above: nothing matched, so no SOP was loaded and no tokens were wasted.")
    pause()

    explain(
        """
        Other skill sources (same SkillsProvider):
        - InlineSkill(name, description, instructions) -> skills in Python code
        - MCPSkillsSource(...) -> skills served by an MCP server
        - AggregatingSkillsSource / FilteringSkillsSource -> combine & filter sources
        """
    )

    takeaways(
        [
            "Skills = packaged expertise: SKILL.md (frontmatter + SOP) + optional resources + scripts.",
            "Progressive disclosure: advertise names/descriptions; load_skill / read_skill_resource / "
            "run_skill_script fetch details only when needed.",
            "Write skill DESCRIPTIONS carefully - they are how the model decides which skill to load.",
            "Put arithmetic & rules in scripts, not in the LLM. You control how scripts run (script_runner).",
            "Skill tools require approval by default - only disable it for skills you trust.",
            "SkillsProvider is a ContextProvider, so it composes with everything from Day 1.",
        ]
    )


if __name__ == "__main__":
    asyncio.run(main())
