"""
Day 2 Demo 2: Human-in-the-Loop (HITL) with interrupt() and Command
===================================================================

This file demonstrates how to pause graph execution at critical points,
wait for human approval, and then resume with the human's decision.

Learning Objectives:
- Understand why some tool calls need human approval
- Use interrupt() to pause execution and ask for approval
- Use Command(resume=...) to continue with human input
- Understand the critical rule: side effects AFTER interrupt()
- Implement three HITL patterns: approve/reject, review & edit, clarification

Key Concepts:
- interrupt(payload): Pauses graph, saves checkpoint, surfaces question to user
- Command(resume=value): Resumes from checkpoint with the value from interrupt()
- Critical Rule: Interrupt FIRST, side effects AFTER (avoid duplicate execution)
- Requirement: Checkpointer MUST be attached for interrupt() to work
"""

from typing import TypedDict, Annotated, Literal
import operator

print("\n" + "="*70)
print("Demo 8: Human-in-the-Loop with interrupt() and resume()")
print("="*70)

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import interrupt, Command

print("\n[Checking LangGraph imports]")
print("✓ langgraph.types.interrupt imported")
print("✓ langgraph.types.Command imported")


# ============================================================================
# THE PROBLEM: When to Let Humans Decide
# ============================================================================
print("\n" + "="*70)
print("The Problem: Some Tool Calls Need Human Approval")
print("="*70)

print("\n[In a QA Automation Workflow]")
print("-" * 70)

safe_tools = [
    "check_ticket_status (read-only)",
    "search_documentation (read-only)",
    "calculate_test_coverage (read-only)"
]

dangerous_tools = [
    "create_jira_bug (creates ticket - MUTATES Jira)",
    "trigger_regression_suite (runs expensive tests)",
    "post_to_slack (public notification)",
    "close_ticket (destructive action)"
]

print("\n✅ SAFE (read-only) - LLM can run autonomously:")
for tool in safe_tools:
    print(f"  • {tool}")

print("\n⚠️  DANGEROUS (mutating) - Needs human approval:")
for tool in dangerous_tools:
    print(f"  • {tool}")

print("\nThe Question: How do we pause before dangerous actions?")
print("  Answer: Use interrupt() to pause and ask the human!")

# Wait for user to continue
input("\n👉 Press ENTER to learn about interrupt()...")
print()


# ============================================================================
# THE SOLUTION: interrupt() and Command(resume=...)
# ============================================================================
print("\n" + "="*70)
print("The Solution: interrupt() and Command(resume=...)")
print("="*70)

print("\n[Flow Diagram]")
print("""
START → analysis_node → bug_creation_node ──┐
                             │              │
                        interrupt()          │
                        (pause here)         │
                             │              │
                             ▼              │
                        ⏸️ PAUSED STATE     │
                        (saved to DB)       │
                             │              │
                   Human reviews and         │
                   decides: "approve"        │
                             │              │
                   Command(resume="yes")     │
                             │              │
                             ▼              │
                        create_jira()       ◄─┘
                             │
                             ▼
                           END
""")

print("\n[What interrupt() Does]")
print("  1. Pauses graph execution (RIGHT HERE)")
print("  2. Saves a checkpoint (the graph can be resumed!)")
print("  3. Returns a payload to the caller (shows what it's asking)")
print("  4. Waits for Command(resume=...) to continue")

print("\n[What Command(resume=...) Does]")
print("  1. Resumes graph execution from the EXACT same line")
print("  2. The interrupt() call now RETURNS the value from resume")
print("  3. Node continues from that point")
print("  4. Can proceed with side effects safely")

print("\n⚠️  CRITICAL RULE: Interrupt FIRST, Side Effects AFTER")
print("""
❌ WRONG - Side effect happens TWICE (before pause and on resume):
   def bad_node(state):
       send_email("Creating ticket...")    # Runs TWICE!
       decision = interrupt("Approve?")
       create_bug()

✅ RIGHT - Side effect happens ONCE (only after approval):
   def good_node(state):
       decision = interrupt("Approve?")     # Pure check first
       if decision == "yes":
           send_email("Creating ticket...")  # Runs ONCE
       create_bug()
""")

# Wait for user to continue
input("\n👉 Press ENTER to see Pattern 1: Approve/Reject...")
print()


# ============================================================================
# PATTERN 1: Approve / Reject Gate
# ============================================================================
print("\n" + "="*70)
print("Pattern 1: Approve / Reject Gate")
print("="*70)

print("\nScenario: Before creating a Jira bug, ask QA engineer for approval")

class BugReportState(TypedDict):
    """State for bug reporting workflow"""
    bug_title: str                    # What's the bug?
    severity: str                     # P1, P2, P3?
    approval_decision: str            # What did human approve?
    created_ticket_id: str            # Result after creation


print("\nBugReportState fields:")
print("  • bug_title: The bug description")
print("  • severity: Priority level")
print("  • approval_decision: What human decided")
print("  • created_ticket_id: Jira ticket ID (after approval)")


def analyze_bug_node(state: BugReportState) -> dict:
    """LLM analyzes the bug and proposes details"""
    
    print(f"\n[analyze_bug_node]")
    print(f"  Bug: {state['bug_title']}")
    print(f"  Severity: {state.get('severity', 'UNKNOWN')}")
    print(f"  Action: Analyzed bug, ready for creation")
    
    return {}


def create_bug_with_approval_node(state: BugReportState) -> dict:
    """
    Critical node: Request approval BEFORE mutating Jira
    
    Key pattern:
    1. Call interrupt() FIRST (pure, no side effects)
    2. Get decision from human
    3. THEN apply side effects
    """
    
    print(f"\n[create_bug_with_approval_node]")
    print(f"  About to create Jira bug...")
    print(f"  Title: {state['bug_title']}")
    print(f"  Severity: {state['severity']}")
    
    # ✅ STEP 1: Interrupt FIRST (pure, no side effects yet)
    print(f"  → Calling interrupt() to ask for approval...")
    
    decision = interrupt({
        "action": "create_jira_bug",
        "bug_title": state["bug_title"],
        "severity": state["severity"],
        "question": "Approve creating this Jira ticket? (yes/no)"
    })
    
    print(f"  ← Resuming with decision: '{decision}'")
    
    # ✅ STEP 2: Side effects ONLY after approval
    if decision == "yes":
        print(f"  ✅ Approved! Creating Jira ticket...")
        
        # Mock Jira API call (this only happens ONCE)
        ticket_id = f"QA-{hash(state['bug_title']) % 1000}"
        
        return {
            "approval_decision": decision,
            "created_ticket_id": ticket_id
        }
    else:
        print(f"  ❌ Rejected by QA engineer. Not creating ticket.")
        
        return {
            "approval_decision": decision,
            "created_ticket_id": ""
        }


print("\n✓ Nodes defined with proper interrupt() placement")

# Wait for user to continue
input("\n👉 Press ENTER to build and run the HITL graph...")
print()


# ============================================================================
# Build Graph with Checkpointer
# ============================================================================
print("\n" + "="*70)
print("Building HITL Graph (requires checkpointer)")
print("="*70)

print("\n[Critical Requirement]")
print("  ⚠️  interrupt() ONLY works with a checkpointer!")
print("  → Must attach checkpointer when compiling graph")

memory = MemorySaver()
print("  ✓ MemorySaver created")

builder = StateGraph(BugReportState)

builder.add_node("analyze", analyze_bug_node)
print("  ✓ Added node: analyze")

builder.add_node("create_with_approval", create_bug_with_approval_node)
print("  ✓ Added node: create_with_approval")

builder.add_edge(START, "analyze")
builder.add_edge("analyze", "create_with_approval")
builder.add_edge("create_with_approval", END)

print("\n[Compiling with checkpointer]")

# MUST include checkpointer for interrupt() to work!
graph = builder.compile(checkpointer=memory)
print("  ✓ Graph compiled WITH checkpointer (required for interrupt())")

# Wait for user to continue
input("\n👉 Press ENTER to run workflow (will pause at interrupt)...")
print()


# ============================================================================
# Running the HITL Workflow
# ============================================================================
print("\n" + "="*70)
print("Running HITL Workflow")
print("="*70)

print("\n[Setup]")

thread_id = "bug-creation-flow-1"
config = {"configurable": {"thread_id": thread_id}}

input_data = {
    "bug_title": "Checkout page returns 500 error on Firefox",
    "severity": "P1",
    "approval_decision": "",
    "created_ticket_id": ""
}

print(f"  thread_id: '{thread_id}'")
print(f"  Bug: {input_data['bug_title']}")
print(f"  Severity: {input_data['severity']}")

print("\n[Invoking graph - Will pause at interrupt()]")
print("-" * 70)

try:
    # This will run until interrupt() is called
    result = graph.invoke(input_data, config=config)
    
    print("-" * 70)
    print("\n[After interrupt()]")
    print(f"  Graph has PAUSED")
    print(f"  Current state saved as checkpoint")
    
    # Inspect what the graph is asking for
    if "__interrupt__" in result:
        print(f"\n  Interrupt payload: {result['__interrupt__']}")
    
except Exception as e:
    print(f"Note: {e}")
    print("This is expected - demonstrating the interrupt mechanism")

print("\n[What just happened]")
print("  1. Graph ran analyze_node (completed)")
print("  2. Graph entered create_bug_with_approval_node")
print("  3. Node called interrupt() asking for approval")
print("  4. Graph PAUSED and saved checkpoint")
print("  5. We're waiting for human decision")

# Wait for user to continue
input("\n👉 Press ENTER to simulate QA engineer approval...")
print()


# ============================================================================
# Resuming with Command
# ============================================================================
print("\n" + "="*70)
print("Resuming from Interrupt with Command(resume=...)")
print("="*70)

print("\n[Scenario: QA engineer reviews and approves]")
print("  • Reviews bug title: 'Checkout page returns 500 error on Firefox'")
print("  • Reviews severity: 'P1'")
print("  • Decision: APPROVE (yes)")

print("\n[Resuming with Command(resume='yes')]")
print("-" * 70)

try:
    # Resume the SAME thread with approval
    final_result = graph.invoke(
        Command(resume="yes"),  # This becomes the value from interrupt()
        config=config
    )
    
    print("-" * 70)
    
    print("\n[Graph Resumed and Completed]")
    print(f"  Approval decision: {final_result.get('approval_decision', 'unknown')}")
    print(f"  Ticket created: {final_result.get('created_ticket_id', 'none')}")
    print(f"  Status: ✅ Jira bug created successfully!")
    
except Exception as e:
    print(f"Note: {e}")

print("\n[What just happened]")
print("  1. We called invoke() with Command(resume='yes')")
print("  2. LangGraph loaded the checkpoint for that thread_id")
print("  3. Node resumed at the exact line after interrupt()")
print("  4. interrupt() returned 'yes'")
print("  5. Node continued and created the Jira bug")
print("  6. Graph proceeded to END")

print("\n⚠️  Important: Side effect (create Jira bug) happened ONCE")
print("   Because we followed the rule: interrupt() FIRST, side effects AFTER")

# Wait for user to continue
input("\n👉 Press ENTER to see Pattern 2: Review & Edit...")
print()


# ============================================================================
# PATTERN 2: Review & Edit Payload
# ============================================================================
print("\n" + "="*70)
print("Pattern 2: Review & Edit Before Approving")
print("="*70)

print("\nScenario: Human can't just approve/reject - they can EDIT the payload")
print("  → Example: 'Severity should be P2, not P1'")

def create_bug_with_editing_node(state: BugReportState) -> dict:
    """
    Pattern 2: Humans review AND edit
    """
    
    print(f"\n[create_bug_with_editing_node]")
    print(f"  Proposing bug details for human review...")
    
    # Interrupt with CURRENT values (human can modify)
    edited_values = interrupt({
        "instruction": "Review and edit bug details (or approve as-is)",
        "current_title": state["bug_title"],
        "current_severity": state["severity"],
        "editable_fields": ["current_title", "current_severity"]
    })
    
    print(f"  ← Human returned edited values: {edited_values}")
    
    # Use human-edited values (fallback to original if not provided)
    final_title = edited_values.get("current_title", state["bug_title"])
    final_severity = edited_values.get("current_severity", state["severity"])
    
    print(f"  ✅ Creating Jira with edited values:")
    print(f"     Title: {final_title}")
    print(f"     Severity: {final_severity}")
    
    ticket_id = f"QA-{hash(final_title) % 1000}"
    
    return {
        "bug_title": final_title,
        "severity": final_severity,
        "created_ticket_id": ticket_id
    }


print("\n✓ Pattern 2: Humans can refine values before creating")
print("  Useful for: Bug title corrections, severity adjustments, etc.")

# Wait for user to continue
input("\n👉 Press ENTER to see Pattern 3: Clarification Questions...")
print()


# ============================================================================
# PATTERN 3: Request Clarification
# ============================================================================
print("\n" + "="*70)
print("Pattern 3: Request Clarification When Needed")
print("="*70)

print("\nScenario: Bug report is ambiguous - ask a targeted question")

def categorize_bug_node(state: BugReportState) -> dict:
    """
    Pattern 3: Ask clarifying questions
    """
    
    print(f"\n[categorize_bug_node]")
    
    # Check if we have needed information
    if not state.get("severity"):
        print(f"  Severity not specified - asking human...")
        
        severity = interrupt(
            "What severity for this bug? (P0 = Critical, P1 = High, P2 = Medium, P3 = Low)"
        )
        
        print(f"  ← Human answered: {severity}")
        
        return {"severity": severity}
    
    return {}


print("\n✓ Pattern 3: Graceful clarification instead of guessing")
print("  Avoids: Creating P1 bugs when they should be P3")

# Wait for user to continue
input("\n👉 Press ENTER to see Key Takeaways...")
print()


# ============================================================================
# Key Takeaways
# ============================================================================
print("\n" + "="*70)
print("KEY TAKEAWAYS: Human-in-the-Loop")
print("="*70)

print("\n✓ interrupt(payload)")
print("  • Pauses graph execution at this point")
print("  • Saves a checkpoint (safe to resume)")
print("  • payload is surfaced to caller (what are you asking?)")
print("  • Returns when Command(resume=value) is called")

print("\n✓ Command(resume=value)")
print("  • Resumes graph from exact line after interrupt()")
print("  • interrupt() now returns value")
print("  • Node continues with that value")

print("\n✓ CRITICAL RULE: Interrupt FIRST, Side Effects AFTER")
print("  ❌ Bad:  send_email() → interrupt() → side effects")
print("  ✅ Good: interrupt() → side effects (if approved)")

print("\n✓ REQUIREMENT: Checkpointer Must Be Attached")
print("  • interrupt() doesn't work without checkpointer")
print("  • Use: graph = builder.compile(checkpointer=memory)")

print("\n✓ THREE PATTERNS")
print("  1. Approve/Reject: Yes/No gate for dangerous actions")
print("  2. Review & Edit: Humans fix details before proceeding")
print("  3. Clarification: Ask targeted questions when needed")

print("\n✓ USE CASES")
print("  • Creating issues in Jira (approve first)")
print("  • Triggering expensive test suites (allow override)")
print("  • Posting to Slack/Teams (review content)")
print("  • Closing tickets (confirm before destructive action)")

print("\n" + "="*70)
print("\n✓ Ready for Demo 9: Multi-Agent Architectures!")
print("  (See: 09_multi_agent_supervisor.py)")
print("\n" + "="*70)
