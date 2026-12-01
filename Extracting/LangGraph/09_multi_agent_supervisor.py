"""
Day 2 Demo 3: Multi-Agent Supervisor Architecture with Command Routing
========================================================================

This file demonstrates a central Supervisor that coordinates multiple specialized
agents using Command(goto=...) to route work and Command(update=...) to merge results.

Learning Objectives:
- Understand supervisor pattern for multi-agent coordination
- Use Command(goto=...) to route work to different agents
- Use Command(update=...) to merge results from workers
- Implement a realistic QA automation workflow:
  * Test Designer (creates test cases)
  * Automation Engineer (implements tests)
  * QA Reviewer (validates test coverage)
  * Supervisor (orchestrates the workflow)

Key Concepts:
- Supervisor: Central node that makes routing decisions
- Specialized Agents: Each handles one domain/responsibility
- Command(goto=node_name): Route to specific node (not strictly linear)
- Command(update=dict): Merge worker results into shared State
- Stateful Routing: Decision based on current State
- Not truly parallel: Supervisor decides who works next (sequential coordination)
"""

from typing import TypedDict, Annotated, Literal
import operator

print("\n" + "="*70)
print("Demo 9: Supervisor Pattern with Multi-Agent Coordination")
print("="*70)

from langgraph.graph import StateGraph, START, END
from langgraph.types import Command
from langgraph.checkpoint.memory import MemorySaver

print("\n[Checking LangGraph imports]")
print("✓ Command with goto/update imported")
print("✓ StateGraph imported")


# ============================================================================
# THE PROBLEM: Need Multiple Agents with Different Skills
# ============================================================================
print("\n" + "="*70)
print("The Problem: One AI Agent Can't Do Everything")
print("="*70)

print("\n[Scenario: QA Test Creation Workflow]")
print("-" * 70)

roles = {
    "Test Designer": [
        "✓ Analyze requirements",
        "✓ Create test cases",
        "✓ Define test scenarios",
        "✗ Write code",
        "✗ Review coverage"
    ],
    "Automation Engineer": [
        "✗ Create test cases",
        "✓ Write Python/Selenium code",
        "✓ Implement automation",
        "✓ Handle error cases",
        "✗ Review overall coverage"
    ],
    "QA Reviewer": [
        "✗ Create test cases",
        "✗ Write code",
        "✓ Review test coverage",
        "✓ Validate scenarios",
        "✓ Check for gaps"
    ]
}

for role, capabilities in roles.items():
    print(f"\n{role}:")
    for cap in capabilities:
        print(f"  {cap}")

print("\n[The Challenge]")
print("  • Each role needs different expertise")
print("  • They work in a specific sequence")
print("  • Need a coordinator to manage workflow")
print("  → Solution: Supervisor Pattern")

# Wait for user to continue
input("\n👉 Press ENTER to learn about the Supervisor pattern...")
print()


# ============================================================================
# THE SOLUTION: Supervisor + Specialized Agents
# ============================================================================
print("\n" + "="*70)
print("The Solution: Supervisor Pattern")
print("="*70)

print("\n[Architecture Overview]")
print("""
START
  │
  ▼
┌─────────────────────────────┐
│   SUPERVISOR               │
│  (Decision Maker)           │
└────┬────────────────────────┘
     │
     ├─→ Routing Decision (based on State)
     │
     ├─→ Command(goto="test_designer")
     │   ↓
     │  ┌──────────────────┐
     │  │  TEST DESIGNER   │
     │  │  (Create cases)  │
     │  └────────┬─────────┘
     │           │
     │           ▼ Command(update=new_cases)
     │
     ├─→ Command(goto="automation_engineer")
     │   ↓
     │  ┌──────────────────────────┐
     │  │ AUTOMATION ENGINEER      │
     │  │ (Write test code)        │
     │  └────────┬─────────────────┘
     │           │
     │           ▼ Command(update=test_code)
     │
     ├─→ Command(goto="qa_reviewer")
     │   ↓
     │  ┌──────────────────┐
     │  │  QA REVIEWER     │
     │  │  (Validate)      │
     │  └────────┬─────────┘
     │           │
     │           ▼ Command(update=review_notes)
     │
     └─→ Command(goto=END)
         ▼
        END
""")

print("\n[Key Points]")
print("  • Supervisor is a node like any other")
print("  • It reads State to understand situation")
print("  • It makes routing decision (which agent next?)")
print("  • It uses Command(goto=...) to route")
print("  • Workers use Command(update=...) to merge results")
print("  • NOT truly parallel - orchestrated sequentially")

# Wait for user to continue
input("\n👉 Press ENTER to build the Supervisor graph...")
print()


# ============================================================================
# Define State
# ============================================================================
print("\n" + "="*70)
print("Step 1: Define Shared State")
print("="*70)

class QATestState(TypedDict):
    """Shared state for QA test automation workflow"""
    
    # Input
    requirement: str                  # What feature to test?
    
    # Test Designer output
    test_cases: Annotated[list[str], operator.add]
    
    # Automation Engineer output
    test_code: Annotated[list[str], operator.add]
    
    # QA Reviewer output
    review_notes: Annotated[list[str], operator.add]
    
    # Supervisor's current routing decision
    next_agent: str                   # Which agent to route to


print("\nQATestState fields:")
print("  • requirement: Input from stakeholder")
print("  • test_cases: Accumulates test cases (using operator.add)")
print("  • test_code: Accumulates test code (using operator.add)")
print("  • review_notes: Accumulates review comments")
print("  • next_agent: Supervisor's current routing decision")

print("\nNote: test_cases, test_code, review_notes use operator.add")
print("  → Each worker appends to these lists (accumulation)")

# Wait for user to continue
input("\n👉 Press ENTER to implement the SUPERVISOR node...")
print()


# ============================================================================
# Supervisor Node
# ============================================================================
print("\n" + "="*70)
print("Step 2: Implement SUPERVISOR Node")
print("="*70)

def supervisor_node(state: QATestState) -> Command:
    """
    Central coordinator that routes work to specialized agents.
    
    Key pattern:
    - Read state to understand workflow status
    - Decide: which agent should work next?
    - Return Command(goto=agent_name) to route
    - If done: return Command(goto=END) to finish
    """
    
    print(f"\n[supervisor_node]")
    print(f"  Current state:")
    print(f"    - requirement: {state.get('requirement', 'None')}")
    print(f"    - test_cases: {len(state.get('test_cases', []))} items")
    print(f"    - test_code: {len(state.get('test_code', []))} items")
    print(f"    - review_notes: {len(state.get('review_notes', []))} items")
    
    # Logic: Route based on what's been completed
    
    # Step 1: If no test cases yet → Test Designer
    if len(state.get("test_cases", [])) == 0:
        print(f"\n  Decision: No test cases yet")
        print(f"  → Route to: TEST DESIGNER")
        
        return Command(goto="test_designer")
    
    # Step 2: If cases exist but no code → Automation Engineer
    elif len(state.get("test_code", [])) == 0:
        print(f"\n  Decision: Test cases created, need implementation")
        print(f"  → Route to: AUTOMATION ENGINEER")
        
        return Command(goto="automation_engineer")
    
    # Step 3: If code exists but no review → QA Reviewer
    elif len(state.get("review_notes", [])) == 0:
        print(f"\n  Decision: Implementation done, need review")
        print(f"  → Route to: QA REVIEWER")
        
        return Command(goto="qa_reviewer")
    
    # Step 4: All done
    else:
        print(f"\n  Decision: Workflow complete!")
        print(f"  → Finish workflow")
        
        return Command(goto=END)


print("✓ Supervisor node implements routing logic")
print("  • Reads state to understand progress")
print("  • Makes intelligent routing decision")
print("  • Returns Command(goto=...) for routing")

# Wait for user to continue
input("\n👉 Press ENTER to implement WORKER nodes...")
print()


# ============================================================================
# Worker Nodes
# ============================================================================
print("\n" + "="*70)
print("Step 3: Implement WORKER Nodes")
print("="*70)

def test_designer_node(state: QATestState) -> Command:
    """
    Test Designer: Analyze requirements and create test cases
    
    Returns: Command(update=...) to merge results into State
    """
    
    print(f"\n[test_designer_node]")
    print(f"  Requirement: {state['requirement']}")
    print(f"  Task: Create comprehensive test cases")
    
    # Simulate LLM creating test cases
    test_cases = [
        "Test Case 1: User clicks checkout button",
        "Test Case 2: User enters shipping address",
        "Test Case 3: User selects payment method",
        "Test Case 4: Verify order confirmation",
        "Test Case 5: Error handling for invalid card"
    ]
    
    print(f"\n  Created {len(test_cases)} test cases:")
    for case in test_cases:
        print(f"    • {case}")
    
    # Use Command(update=...) to merge into shared State
    # operator.add concatenates lists
    return Command(
        update={
            "test_cases": test_cases  # Will be concatenated
        }
    )


def automation_engineer_node(state: QATestState) -> Command:
    """
    Automation Engineer: Convert test cases to Python code
    
    Takes: test_cases from State
    Returns: Command(update=...) with implementation code
    """
    
    print(f"\n[automation_engineer_node]")
    print(f"  Input: {len(state.get('test_cases', []))} test cases")
    print(f"  Task: Implement automation code")
    
    # Simulate LLM writing automation code
    code_snippets = [
        "def test_checkout_button():\n    browser.click('#checkout')",
        "def test_shipping_address():\n    form.fill('address', '123 Main St')",
        "def test_payment_method():\n    pay.select('credit_card')",
        "def test_order_confirmation():\n    assert 'thank you' in page.text()",
        "def test_invalid_card_error():\n    assert 'invalid' in page.text()"
    ]
    
    print(f"\n  Implemented {len(code_snippets)} test functions:")
    for i, snippet in enumerate(code_snippets, 1):
        lines = snippet.split('\n')
        print(f"    • Function {i}: {lines[0][:50]}")
    
    return Command(
        update={
            "test_code": code_snippets  # Will be concatenated
        }
    )


def qa_reviewer_node(state: QATestState) -> Command:
    """
    QA Reviewer: Validate test coverage
    
    Takes: test_cases and test_code from State
    Returns: Command(update=...) with review notes
    """
    
    print(f"\n[qa_reviewer_node]")
    print(f"  Input: {len(state.get('test_cases', []))} cases, " +
          f"{len(state.get('test_code', []))} implementations")
    print(f"  Task: Review and validate")
    
    # Simulate QA review
    review_notes = [
        "✓ All happy path scenarios covered",
        "✓ Error handling tested",
        "⚠️ Consider adding performance tests",
        "✓ Code is clean and maintainable",
        "✓ Ready for CI/CD pipeline"
    ]
    
    print(f"\n  Review completed:")
    for note in review_notes:
        print(f"    {note}")
    
    return Command(
        update={
            "review_notes": review_notes
        }
    )


print("✓ Worker nodes implemented:")
print("  • test_designer_node: Create test cases")
print("  • automation_engineer_node: Write code")
print("  • qa_reviewer_node: Validate coverage")
print("\n  All return Command(update={...}) to merge results")

# Wait for user to continue
input("\n👉 Press ENTER to build the graph...")
print()


# ============================================================================
# Build Graph
# ============================================================================
print("\n" + "="*70)
print("Step 4: Build and Compile Graph")
print("="*70)

builder = StateGraph(QATestState)

print("\n[Adding nodes]")

builder.add_node("supervisor", supervisor_node)
print("  ✓ supervisor (coordinator)")

builder.add_node("test_designer", test_designer_node)
print("  ✓ test_designer (creates cases)")

builder.add_node("automation_engineer", automation_engineer_node)
print("  ✓ automation_engineer (writes code)")

builder.add_node("qa_reviewer", qa_reviewer_node)
print("  ✓ qa_reviewer (validates)")

print("\n[Setting up edges]")

# Always start with supervisor
builder.add_edge(START, "supervisor")
print("  ✓ START → supervisor")

# From each worker, go back to supervisor for routing decision
builder.add_edge("test_designer", "supervisor")
print("  ✓ test_designer → supervisor (loop back)")

builder.add_edge("automation_engineer", "supervisor")
print("  ✓ automation_engineer → supervisor (loop back)")

builder.add_edge("qa_reviewer", "supervisor")
print("  ✓ qa_reviewer → supervisor (loop back)")

# Supervisor routes using Command(goto=...)
# (not an explicit edge - supervisor decides dynamically)

print("\n[Compiling graph]")

checkpointer = MemorySaver()
graph = builder.compile(checkpointer=checkpointer)

print("  ✓ Graph compiled with MemorySaver checkpointer")

# Wait for user to continue
input("\n👉 Press ENTER to run the workflow...")
print()


# ============================================================================
# Run Workflow
# ============================================================================
print("\n" + "="*70)
print("Step 5: Run the Supervisor Workflow")
print("="*70)

print("\n[Setup]")

thread_id = "qa-test-workflow-1"
config = {"configurable": {"thread_id": thread_id}}

initial_state = {
    "requirement": "Create automated tests for checkout page",
    "test_cases": [],
    "test_code": [],
    "review_notes": []
}

print(f"  thread_id: '{thread_id}'")
print(f"  requirement: {initial_state['requirement']}")

print("\n[Running workflow - Supervisor will route through agents]")
print("-" * 70)

result = graph.invoke(initial_state, config=config)

print("-" * 70)

print("\n[Workflow Completed]")
print(f"\nFinal State Summary:")
print(f"  Test Cases Created: {len(result.get('test_cases', []))}")
for case in result.get('test_cases', []):
    print(f"    • {case}")

print(f"\n  Test Code Implementations: {len(result.get('test_code', []))}")
for i, code in enumerate(result.get('test_code', []), 1):
    lines = code.split('\n')
    print(f"    • Function {i}: {lines[0][:50]}")

print(f"\n  Review Notes: {len(result.get('review_notes', []))}")
for note in result.get('review_notes', []):
    print(f"    {note}")

# Wait for user to continue
input("\n👉 Press ENTER to analyze what just happened...")
print()


# ============================================================================
# How It Works: Step by Step
# ============================================================================
print("\n" + "="*70)
print("How It Works: Supervisor Routing in Action")
print("="*70)

print("\n[Execution Trace]")
print("""
1. START
   ↓
2. supervisor_node()
   • Checks state: no test_cases yet
   • Decision: test_designer needs to run
   • Returns: Command(goto="test_designer")
   ↓
3. test_designer_node()
   • Creates 5 test cases
   • Returns: Command(update={"test_cases": [...]})
   • Result: test_cases merged into State
   ↓
4. supervisor_node() (again - looped back)
   • Checks state: test_cases exist, no test_code
   • Decision: automation_engineer needs to run
   • Returns: Command(goto="automation_engineer")
   ↓
5. automation_engineer_node()
   • Writes code for each test case
   • Returns: Command(update={"test_code": [...]})
   • Result: test_code merged into State
   ↓
6. supervisor_node() (again)
   • Checks state: test_code exists, no review_notes
   • Decision: qa_reviewer needs to run
   • Returns: Command(goto="qa_reviewer")
   ↓
7. qa_reviewer_node()
   • Reviews coverage
   • Returns: Command(update={"review_notes": [...]})
   • Result: review_notes merged into State
   ↓
8. supervisor_node() (again)
   • Checks state: all work complete
   • Decision: workflow done
   • Returns: Command(goto=END)
   ↓
9. END
""")

# Wait for user to continue
input("\n👉 Press ENTER to see Key Concepts...")
print()


# ============================================================================
# Key Concepts
# ============================================================================
print("\n" + "="*70)
print("KEY CONCEPTS: Supervisor Pattern")
print("="*70)

print("\n✓ Command(goto=node_name)")
print("  • Routes execution to a different node")
print("  • Not strictly linear flow")
print("  • Supervisor makes intelligent routing decision")
print("  • Common pattern: worker → supervisor → next worker")

print("\n✓ Command(update=dict)")
print("  • Merges dictionary into State")
print("  • Fields with Annotated[..., operator.add] concatenate")
print("  • Fields without operator.add are replaced")
print("  • Worker returns partial State updates")

print("\n✓ Supervisor Node")
print("  • Reads full current State")
print("  • Analyzes: What work is complete?")
print("  • Decides: Which agent should work next?")
print("  • Returns: Command(goto=...) for routing")
print("  • Acts as decision hub and workflow coordinator")

print("\n✓ Accumulation with operator.add")
print("  • Annotated[list[str], operator.add]")
print("  • Each worker appends to list (not replaces)")
print("  • Example: ['case1'] + ['case2'] → ['case1', 'case2']")
print("  • Useful for collecting outputs from multiple agents")

print("\n✓ NOT Truly Parallel")
print("  • Agents run sequentially (one after another)")
print("  • Supervisor makes routing decisions")
print("  • For truly parallel work: use Send() (Demo 10)")

# Wait for user to continue
input("\n👉 Press ENTER to see Real-World Use Cases...")
print()


# ============================================================================
# Real-World Use Cases
# ============================================================================
print("\n" + "="*70)
print("Real-World Use Cases for Supervisor Pattern")
print("="*70)

use_cases = {
    "1. QA Automation Workflow": [
        "Requirements Analyst → Test Designer → Automation Engineer → QA Reviewer",
        "Each role uses different expertise and tools"
    ],
    "2. Content Moderation": [
        "Content Checker → Classifier → Decision Maker → Notifier",
        "Route high-risk content to human review"
    ],
    "3. Customer Support": [
        "Classifier → FAQ Bot → Human Agent → Resolution",
        "Route complex issues to human support"
    ],
    "4. Document Processing": [
        "OCR → Data Extractor → Validator → Database Storer",
        "Each step specialized for its domain"
    ],
    "5. Bug Triage": [
        "Analyzer → Categorizer → Assignor → Notifier",
        "Route bugs to appropriate team based on category"
    ]
}

for title, steps in use_cases.items():
    print(f"\n{title}")
    for step in steps:
        print(f"  → {step}")

# Wait for user to continue
input("\n👉 Press ENTER to see Comparison with Other Patterns...")
print()


# ============================================================================
# Pattern Comparison
# ============================================================================
print("\n" + "="*70)
print("Pattern Comparison: Supervisor vs Others")
print("="*70)

print("""
╔════════════════════════════════════════════════════════════════════╗
║ Pattern      │ Execution    │ Routing       │ Use Case           ║
╠════════════════════════════════════════════════════════════════════╣
║ Supervisor   │ Sequential   │ Conditional   │ Multi-role workflow║
║              │              │ (based on     │ with orchestration ║
║              │              │  state)       │                    ║
║──────────────│──────────────│───────────────│────────────────────║
║ Send()       │ Parallel     │ Fan-out to    │ Concurrent tasks   ║
║              │ (async)      │ N workers     │ (all same type)    ║
║              │              │ at once       │                    ║
║──────────────│──────────────│───────────────│────────────────────║
║ Linear       │ Sequential   │ Fixed         │ Simple chains      ║
║ Chain        │              │ edges         │ (Day 1)            ║
║──────────────│──────────────│───────────────│────────────────────║
║ Subgraph     │ Reusable     │ Encapsulated  │ Modular complex    ║
║              │ workflow     │ inside        │ workflows          ║
║              │              │ graph         │                    ║
╚════════════════════════════════════════════════════════════════════╝

Today's Demo (09): Supervisor with Command(goto=...) and Command(update=...)
Next Demo (10):   Send() for true parallel fan-out
""")

# Wait for user to continue
input("\n👉 Press ENTER to see Key Takeaways...")
print()


# ============================================================================
# Key Takeaways
# ============================================================================
print("\n" + "="*70)
print("KEY TAKEAWAYS: Supervisor Pattern")
print("="*70)

print("\n✓ Supervisor Pattern = Orchestrated Multi-Agent Workflow")
print("  • One central coordinator (supervisor)")
print("  • Multiple specialized agents (workers)")
print("  • Stateful routing based on completion status")
print("  • Sequential but flexible coordination")

print("\n✓ Command(goto=node_name) for Routing")
print("  • Returns control to specified node")
print("  • Enables non-linear, decision-driven flows")
print("  • Common pattern: worker → supervisor → next worker")

print("\n✓ Command(update=dict) for Result Merging")
print("  • Workers append results to shared State")
print("  • Annotated[list, operator.add] accumulates")
print("  • State evolves as work is completed")

print("\n✓ Implementation Strategy")
print("  1. Define shared State with all needed fields")
print("  2. Create supervisor node with routing logic")
print("  3. Implement worker nodes that update State")
print("  4. Add edges: worker → supervisor (loop back)")
print("  5. Supervisor makes dynamic routing decisions")

print("\n✓ When to Use Supervisor")
print("  ✓ Multiple agents with different roles")
print("  ✓ Agents work in a logical sequence")
print("  ✓ Routing depends on current state")
print("  ✓ Results need to be accumulated")
print("  ✗ All agents work simultaneously (use Send() instead)")

print("\n" + "="*70)
print("\n✓ Ready for Demo 10: Parallel Fan-Out with Send()!")
print("  (See: 10_parallel_fanout.py)")
print("\n" + "="*70)
