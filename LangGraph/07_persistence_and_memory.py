"""
Day 2 Demo 1: Persistence, Checkpoints & Time Travel
=====================================================

This file demonstrates how LangGraph saves state at every step,
enabling multi-turn conversations, state inspection, and time travel.

Learning Objectives:
- Understand why persistence matters in production
- Use MemorySaver to save checkpoints after each node
- Use thread_id to isolate conversations
- Inspect live state with get_state()
- Walk through execution history with get_state_history()

Key Concepts:
- Checkpointer: Saves a snapshot of State after each node
- Thread ID: Groups checkpoints for one conversation or workflow
- Stateful execution: Graph remembers context across .invoke() calls
- Time Travel: Walk backward through history to debug or fork
"""

from typing import TypedDict, Annotated
import operator

print("\n" + "="*70)
print("Demo 7: Persistence, Checkpoints & Multi-Turn Memory")
print("="*70)

from langgraph.graph import StateGraph, START, END, MessagesState
from langgraph.checkpoint.memory import MemorySaver

print("\n[Checking LangGraph installation]")
print("✓ langgraph imported successfully")


# ============================================================================
# THE PROBLEM: Day 1 Graphs Forget Everything
# ============================================================================
print("\n" + "="*70)
print("The Problem: Stateless Graphs Have Amnesia")
print("="*70)

print("\n[Scenario: A QA Agent Without Persistence]")
print("-" * 70)

print("""
Run 1 (Turn 1):
  User: "I want to generate tests for the Checkout module."
  Agent: "Got it! I'll create comprehensive test cases."
  → Context saved: Checkout module

Run 2 (Turn 2):
  User: "What module am I testing?"
  Agent: "I don't know." ❌
  → Problem: State was lost between invocations!
""")

print("\n[Why This Is Bad]")
print("  • Each .invoke() starts with blank slate")
print("  • If system crashes mid-workflow, all progress is lost")
print("  • Users must re-enter context in every message")
print("  • No audit trail or debugging history")

# Wait for user to continue
input("\n👉 Press ENTER to see how LangGraph fixes this...")
print()


# ============================================================================
# THE SOLUTION: Checkpointing
# ============================================================================
print("\n" + "="*70)
print("The Solution: Checkpointing Every Step")
print("="*70)

print("\nWhat is a Checkpoint?")
print("  • A snapshot of the entire State at a moment in time")
print("  • Saved AFTER every node completes")
print("  • Stored in a database or file")
print("  • Grouped by thread_id (conversation identifier)")

print("\n[Checkpoint Flow]")
print("""
START → node1 → node2 → node3 → END
         ↓        ↓        ↓
       Checkpoint 1 (saved)
                Checkpoint 2 (saved)
                         Checkpoint 3 (saved)

Think of it like Git commits for your agent's execution!
""")

print("\n[What Gets Saved?]")
print("  • EVERYTHING in State (messages, custom fields)")
print("  • Node name that just finished")
print("  • Timestamp and step number")
print("  • Config (including thread_id)")

# Wait for user to continue
input("\n👉 Press ENTER to learn about MemorySaver...")
print()


# ============================================================================
# STEP 1: Choose a Checkpointer
# ============================================================================
print("\n" + "="*70)
print("STEP 1: Choose a Checkpointer")
print("="*70)

print("\n[Checkpointer Options]")
print("-" * 70)

checkpointers = {
    "MemorySaver": {
        "storage": "RAM (in-process memory)",
        "best_for": "Local dev, demos, unit tests",
        "data_lost_on": "Process exit",
        "setup": "pip install langgraph (included)"
    },
    "SqliteSaver": {
        "storage": "Local SQLite file",
        "best_for": "Single-machine prototypes, CLI tools",
        "data_lost_on": "File deletion",
        "setup": "pip install langgraph-checkpoint-sqlite"
    },
    "PostgresSaver": {
        "storage": "PostgreSQL database",
        "best_for": "Production multi-user services",
        "data_lost_on": "DB corruption",
        "setup": "pip install langgraph-checkpoint-postgres"
    }
}

for name, details in checkpointers.items():
    print(f"\n{name}:")
    for key, value in details.items():
        print(f"  • {key}: {value}")

print("\n[For This Demo]")
print("  Using: MemorySaver (simplest for learning)")
print("  Production: Would use PostgresSaver")

print("\n✓ Switching from dev to prod: Just change ONE LINE!")

# Wait for user to continue
input("\n👉 Press ENTER to set up the graph...")
print()


# ============================================================================
# STEP 2: Create Simple State & Nodes
# ============================================================================
print("\n" + "="*70)
print("STEP 2: Define State and Nodes")
print("="*70)

class QAAgentState(TypedDict):
    """State for a multi-turn QA conversation"""
    module_name: str                              # What we're testing
    conversation_turn: int                        # Which turn are we on?
    generated_tests: Annotated[list[str], operator.add]  # Tests appended


print("\nQAAgentState fields:")
print("  • module_name: str (what module are we testing?)")
print("  • conversation_turn: int (which turn is this?)")
print("  • generated_tests: list (accumulates across turns)")


def analyze_module_node(state: QAAgentState) -> dict:
    """Analyzes the module and remembers the context"""
    
    turn = state["conversation_turn"]
    module = state.get("module_name", "Unknown")
    
    print(f"\n[analyze_module_node] Turn {turn}")
    print(f"  Current module: '{module}'")
    
    if turn == 1:
        print(f"  Action: Generating initial test cases...")
        tests = [
            f"Test Case 1: {module} - Valid input",
            f"Test Case 2: {module} - Invalid input",
            f"Test Case 3: {module} - Boundary conditions"
        ]
    else:
        print(f"  Action: Expanding tests (we remember '{module}' from before!)")
        tests = [
            f"Test Case {turn}: {module} - Performance check",
            f"Test Case {turn+1}: {module} - Concurrency test"
        ]
    
    print(f"  Generated {len(tests)} test cases")
    
    return {
        "generated_tests": tests,
        "conversation_turn": state["conversation_turn"] + 1
    }


def summarize_node(state: QAAgentState) -> dict:
    """Summarizes what we've done (proving we remember context)"""
    
    module = state.get("module_name", "Unknown")
    tests = state.get("generated_tests", [])
    turn = state.get("conversation_turn", 1)
    
    print(f"\n[summarize_node]")
    print(f"  Memory check:")
    print(f"    - Module being tested: '{module}' (remembered!)")
    print(f"    - Total tests generated: {len(tests)} (accumulating!)")
    print(f"    - Current turn: {turn}")
    
    return {"conversation_turn": turn + 1}


print("\n✓ Nodes defined")

# Wait for user to continue
input("\n👉 Press ENTER to build the graph WITH checkpointing...")
print()


# ============================================================================
# STEP 3: Build Graph WITH Checkpointer
# ============================================================================
print("\n" + "="*70)
print("STEP 3: Compile Graph with MemorySaver")
print("="*70)

print("\n[Initializing MemorySaver]")

# 1. Create checkpointer
memory = MemorySaver()
print("  ✓ MemorySaver created")

print("\n[Building StateGraph]")

# 2. Create graph
builder = StateGraph(QAAgentState)

builder.add_node("analyze", analyze_module_node)
print("  ✓ Added node: analyze")

builder.add_node("summarize", summarize_node)
print("  ✓ Added node: summarize")

builder.add_edge(START, "analyze")
builder.add_edge("analyze", "summarize")
builder.add_edge("summarize", END)

print("\n[Compiling with Checkpointer]")

# 3. Compile WITH checkpointer (the key difference!)
graph = builder.compile(checkpointer=memory)

print("  ✓ Graph compiled WITH checkpointer!")
print("\n  Key difference from Day 1:")
print("    Before: graph = builder.compile()")
print("    Now:    graph = builder.compile(checkpointer=memory)")

# Wait for user to continue
input("\n👉 Press ENTER to see multi-turn memory in action...")
print()


# ============================================================================
# STEP 4: Multi-Turn Execution with thread_id
# ============================================================================
print("\n" + "="*70)
print("STEP 4: Multi-Turn Conversation with thread_id")
print("="*70)

print("\nWhat is thread_id?")
print("  • A string identifier for one conversation or workflow")
print("  • Groups all checkpoints for that specific thread")
print("  • Pass it via config parameter")
print("  • Each thread has its own isolated state")

print("\n[Creating config with thread_id]")

thread_id = "qa-session-42"
config = {"configurable": {"thread_id": thread_id}}

print(f"  thread_id: '{thread_id}'")
print(f"  config: {config}")

print("\n[Turn 1: Initial Request]")
print("-" * 70)

turn1_input = {
    "module_name": "User Login",
    "conversation_turn": 1,
    "generated_tests": []
}

print(f"Input: {turn1_input}")

# Invoke with checkpointer and thread_id
result1 = graph.invoke(turn1_input, config=config)

print(f"\nResult after Turn 1:")
print(f"  Module: {result1['module_name']}")
print(f"  Tests generated: {len(result1['generated_tests'])}")
print(f"  Turn count: {result1['conversation_turn']}")

print("\n  ✓ Checkpoint 1 saved to memory!")

# Wait for user to continue
input("\n👉 Press ENTER for Turn 2 (agent REMEMBERS context!)...")
print()

print("\n[Turn 2: Second Request (Same thread_id)]")
print("-" * 70)

# Key: We ONLY provide the thread_id
# LangGraph automatically loads the previous state from the checkpoint!

turn2_input = {
    "module_name": "User Login",  # Could be empty; graph will remember!
    "conversation_turn": 2,
    "generated_tests": []
}

print(f"Input: {turn2_input}")
print("  (Note: We provide minimal input - LangGraph will load from checkpoint!)")

# Invoke again with SAME thread_id
result2 = graph.invoke(turn2_input, config=config)

print(f"\nResult after Turn 2:")
print(f"  Module: {result2['module_name']}")
print(f"  Tests generated: {len(result2['generated_tests'])} (ACCUMULATED!)")
print(f"  Turn count: {result2['conversation_turn']}")

print("\n  ✓ Checkpoint 2 saved to memory!")
print("  ✓ Agent REMEMBERED the module from Turn 1!")

# Wait for user to continue
input("\n👉 Press ENTER to inspect live state with get_state()...")
print()


# ============================================================================
# STEP 5: Inspecting Live State
# ============================================================================
print("\n" + "="*70)
print("STEP 5: Inspecting State with get_state()")
print("="*70)

print("\nWhat is get_state()?")
print("  • Returns the CURRENT checkpoint for a thread")
print("  • Shows exactly what the graph has stored")
print("  • Useful for debugging and UI dashboards")

print(f"\n[Calling get_state() for thread '{thread_id}']")

snapshot = graph.get_state(config)

print(f"\nSnapshot returned:")
print(f"  snapshot.values: {snapshot.values}")
print(f"  snapshot.next: {snapshot.next}")
print(f"  snapshot.config: {snapshot.config}")

print("\n[Breakdown]")
print(f"  • values: The actual State data (what the graph is working with)")
print(f"  • next: Next node(s) to run (empty = already finished)")
print(f"  • config: Metadata (includes checkpoint_id)")

# Wait for user to continue
input("\n👉 Press ENTER to see execution history (Time Travel!)...")
print()


# ============================================================================
# STEP 6: Time Travel with get_state_history()
# ============================================================================
print("\n" + "="*70)
print("STEP 6: Time Travel - Walk Through History")
print("="*70)

print("\nWhat is get_state_history()?")
print("  • Returns ALL checkpoints for a thread, from newest to oldest")
print("  • Each checkpoint shows the state at that moment")
print("  • Enables debugging and 'forking' execution at past points")

print(f"\n[Iterating through history for thread '{thread_id}']")
print("-" * 70)

checkpoint_count = 0
for state in graph.get_state_history(config):
    checkpoint_count += 1
    
    print(f"\nCheckpoint #{checkpoint_count}:")
    print(f"  Step number: {state.metadata.get('step', 'unknown')}")
    
    if state.config and "configurable" in state.config:
        cp_id = state.config["configurable"].get("checkpoint_id", "N/A")
        print(f"  Checkpoint ID: {cp_id}")
    
    print(f"  Next nodes to run: {state.next if state.next else 'FINISHED'}")
    print(f"  State values: {state.values}")

print(f"\nTotal checkpoints saved: {checkpoint_count}")

print("\n[What Time Travel Unlocks]")
print("  1. REPLAY: Re-run from a specific checkpoint_id")
print("  2. DEBUG: See exactly when values changed")
print("  3. FORK: Modify a past state and explore alternate paths")
print("  4. AUDIT: Track all decisions for compliance")

# Wait for user to continue
input("\n👉 Press ENTER to see Key Takeaways...")
print()


# ============================================================================
# Key Takeaways
# ============================================================================
print("\n" + "="*70)
print("KEY TAKEAWAYS: Persistence & Checkpointing")
print("="*70)

print("\n✓ CHECKPOINTER")
print("  • Saves a snapshot after every node")
print("  • Choose based on scale: MemorySaver → SqliteSaver → PostgresSaver")
print("  • ONE LINE to enable: graph = builder.compile(checkpointer=memory)")

print("\n✓ thread_id")
print("  • String identifier for one conversation")
print("  • Pass in config: {'configurable': {'thread_id': 'xyz'}}")
print("  • LangGraph auto-loads previous state from checkpoint")

print("\n✓ MULTI-TURN EXECUTION")
print("  • Each .invoke() with same thread_id continues from last checkpoint")
print("  • No need to re-send all history")
print("  • State accumulates across turns")

print("\n✓ get_state(config)")
print("  • Inspect current checkpoint for a thread")
print("  • Build admin dashboards")
print("  • Debug 'What state is this thread in right now?'")

print("\n✓ get_state_history(config)")
print("  • Walk backward through all checkpoints")
print("  • Time Travel! See when values changed")
print("  • Replay from past points, fork alternate paths")

print("\n✓ RULE OF THUMB:")
print("  Stateless (Day 1): Good for demos")
print("  Stateful (Day 2): Required for production")

print("\n" + "="*70)
print("\n✓ Ready for Demo 8: Human-in-the-Loop (interrupt & resume)!")
print("  (See: 08_human_in_the_loop.py)")
print("\n" + "="*70)
