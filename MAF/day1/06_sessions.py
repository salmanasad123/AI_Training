"""
Day 1 - Demo 06: SESSIONS & MULTI-TURN STATE MANAGEMENT
========================================================

Slide 7 concept
---------------
By default every `agent.run()` is STATELESS - like calling a hotline where every
sentence connects you to a brand-new operator with zero notes.

`AgentSession` is the shared CASE FILE:
  * session = agent.create_session()           -> open a new case file
  * agent.run(..., session=session)            -> MAF appends user prompts, tool calls,
                                                  tool results and replies to it
  * session.to_dict() / AgentSession.from_dict -> save / restore the case file
                                                  (Redis, Cosmos DB, Postgres, a file...)

This lets STATELESS web servers keep LONG-LIVED conversations: any server
instance can load case #8472 and continue where another left off.

What this demo shows
--------------------
  STEP 1  Stateless calls forget everything.
  STEP 2  Same conversation WITH a session.
  STEP 3  Look inside the session (what is actually stored?).
  STEP 4  Serialize to a JSON file -> "restart the server" -> restore & continue.
  STEP 5  Session isolation: two users, one agent, no cross-talk.

Run:
    python day1/06_sessions.py
"""

import asyncio
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from agent_framework import Agent, AgentSession  # noqa: E402

from common.demo_utils import (  # noqa: E402
    agent_says,
    banner,
    code,
    dim,
    explain,
    get_chat_client,
    info,
    pause,
    step,
    takeaways,
    user_says,
)

# Where we "persist" sessions. In production: Redis / Cosmos DB / PostgreSQL.
SESSION_DIR = Path(__file__).resolve().parents[1] / ".sessions"


def build_travel_agent() -> Agent:
    """A fresh Agent object every call - simulates a new server process/instance."""
    return Agent(
        client=get_chat_client(),
        name="TravelPlanner",
        instructions="You are a helpful travel planner. Keep every answer under 60 words.",
    )


async def chat(agent: Agent, text: str, session: AgentSession | None = None, who: str = "") -> str:
    user_says(f"[{who}] {text}" if who else text)
    response = await agent.run(text, session=session)
    agent_says(agent.name + (" [session]" if session else " [stateless]"), response.text)
    return response.text


async def main() -> None:
    banner(
        "DAY 1 - DEMO 06: Sessions & Multi-Turn State",
        "Give the agent a case file so it remembers the conversation - and persist it.",
    )
    pause()

    agent = build_travel_agent()

    # -------------------------------------------------------------------------
    step("STATELESS calls - a new operator for every sentence")
    explain("Two separate run() calls WITHOUT a session:")
    await chat(agent, "Hi, I'm Rahul. I'm planning a 4-day trip to Kyoto in November.")
    await chat(agent, "What kind of clothes should I pack for that?")
    explain(
        """

        The second answer is generic (or asks 'where to?') - the agent never saw turn 1.
        """
    )
    pause()

    # -------------------------------------------------------------------------
    step("WITH a session - the shared case file")
    code(
        """
        session = agent.create_session()
        await agent.run("Hi, I'm Rahul ... Kyoto in November.", session=session)
        await agent.run("What clothes should I pack?",          session=session)
        """
    )
    session = agent.create_session()
    info("New session id", session.session_id)
    await chat(agent, "Hi, I'm Rahul. I'm planning a 4-day trip to Kyoto in November.", session)
    await chat(agent, "What kind of clothes should I pack for that?", session)
    explain("\nNow the agent knows the city AND the month - it sent the whole history to the model.")
    pause()

    # -------------------------------------------------------------------------
    step("Look INSIDE the session")
    explain(
        """
        By default MAF attaches an in-memory history provider. The history lives in
        session.state - a plain, JSON-friendly dictionary.
        """
    )
    history = session.state.get("in_memory", {}).get("messages", [])
    info("session.state keys", list(session.state.keys()))
    info("Messages stored", len(history))
    for i, m in enumerate(history, 1):
        texts = [c.text for c in m.contents if c.type == "text" and c.text]
        preview = (texts[0] if texts else f"<{', '.join(c.type for c in m.contents)}>").replace("\n", " ")
        print(f"     {i}. [{m.role:<9}] {preview[:90]}")
    explain(
        "\nEvery turn makes the prompt longer (more tokens, more cost). Production systems trim or "
        "summarise old turns - MAF ships 'compaction strategies' for exactly that."
    )
    pause()

    # -------------------------------------------------------------------------
    step("Serialize -> 'restart the server' -> restore -> continue")
    explain(
        """
        Web APIs are stateless: each HTTP request may hit a different server instance.
        So we save the session between requests and load it on the next one.
        """
    )
    code(
        """
        saved = json.dumps(session.to_dict())                  # -> DB / cache / file
        restored = AgentSession.from_dict(json.loads(saved))   # <- on ANY server instance
        """
    )
    SESSION_DIR.mkdir(exist_ok=True)
    session_file = SESSION_DIR / f"{session.session_id}.json"
    session_file.write_text(json.dumps(session.to_dict(), indent=2))
    info("Saved session to", session_file.relative_to(SESSION_DIR.parent))
    info("File size", f"{session_file.stat().st_size:,} bytes")
    print(dim("     " + session_file.read_text()[:300].replace("\n", "\n     ") + "\n     ..."))
    pause("Press Enter to simulate a server restart (all Python objects are thrown away)...")

    del session, agent  # the in-memory objects are GONE
    print("  💥 Server restarted. The old agent and session objects no longer exist.")

    new_agent = build_travel_agent()  # brand-new Agent instance
    restored = AgentSession.from_dict(json.loads(session_file.read_text()))
    info("Restored session id", restored.session_id)
    await chat(new_agent, "Remind me: what's my name, and which city and month were we discussing?", restored)
    explain("\nThe brand-new agent instance continued seamlessly from the file on disk.")
    pause()

    # -------------------------------------------------------------------------
    step("Session isolation - two users, one agent")
    explain("Sessions are per-conversation. One agent object can safely serve many users:")
    alice = new_agent.create_session()
    bob = new_agent.create_session()
    await chat(new_agent, "My favourite colour is green. Just acknowledge in 5 words.", alice, "Alice")
    await chat(new_agent, "My favourite colour is orange. Just acknowledge in 5 words.", bob, "Bob")
    await chat(new_agent, "What is my favourite colour? One word.", alice, "Alice")
    await chat(new_agent, "What is my favourite colour? One word.", bob, "Bob")

    takeaways(
        [
            "agent.run() is stateless by default. Pass session=... to get multi-turn memory.",
            "Create ONE session per conversation (per user/chat), reuse the SAME agent object for everyone.",
            "session.to_dict() / AgentSession.from_dict() let stateless servers persist conversations "
            "in Redis, Cosmos DB, Postgres, files...",
            "History grows every turn - watch token usage and use compaction/trimming in production.",
            "Treat persisted sessions as sensitive data (they contain user prompts): encrypt, set TTLs.",
        ]
    )


if __name__ == "__main__":
    asyncio.run(main())
