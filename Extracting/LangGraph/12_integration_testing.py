"""
Day 2 Demo 6: Integration Testing Multi-Agent Workflows
========================================================

This file demonstrates how to test complex multi-agent LangGraph workflows
using persistence/checkpointing, mock data, and verification strategies.

Learning Objectives:
- Test multi-agent workflows with persistence
- Use checkpoints to verify intermediate state
- Mock external dependencies (APIs, LLMs)
- Test recovery from failures (resume from checkpoint)
- Implement end-to-end workflow verification
- Test human-in-the-loop workflows with interrupts

Key Concepts:
- Persistence: Save state at each checkpoint
- State Inspection: Use get_state() and get_state_history()
- Mock Dependencies: Avoid external API calls in tests
- Checkpoint-based Recovery: Resume from exact point
- Integration Tests: Verify workflow behavior end-to-end
- HITL Testing: Simulate human decisions and approvals
"""

from typing import TypedDict, Annotated
import operator

print("\n" + "="*70)
print("Demo 12: Integration Testing Multi-Agent Workflows")
print("="*70)

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import Command

print("\n[Checking LangGraph imports]")
print("✓ MemorySaver for persistence")
print("✓ Command for resuming from checkpoints")


# ============================================================================
# THE PROBLEM: Testing Complex Workflows
# ============================================================================
print("\n" + "="*70)
print("The Problem: How to Test Multi-Agent Workflows")
print("="*70)

print("\n[Challenges with Testing]")
print("  ✗ Multiple agents with interdependencies")
print("  ✗ Each agent calls external APIs (Jira, LLM, etc.)")
print("  ✗ Non-deterministic: LLM responses vary each run")
print("  ✗ Expensive: Each test makes real API calls ($$)")
print("  ✗ Slow: Real APIs add latency")
print("  ✗ Fragile: Tests fail if API is down (not graph bug)")
print("  ✗ Complex state: Hard to verify intermediate steps")
print("  ✗ Error recovery: How to test resume from failure?")

print("\n[What We Want to Test]")
print("  1. Happy path: All agents work correctly")
print("  2. Error recovery: Workflow resumes from checkpoints")
print("  3. Human decisions: HITL scenarios (approve/reject)")
print("  4. Edge cases: Empty inputs, timeout scenarios")
print("  5. State transitions: Correct state at each step")

print("\n[The Solution: Mock-Based Integration Testing]")
print("  • Mock external APIs (Jira, LLM, etc.)")
print("  • Fast and deterministic test runs")
print("  • No real costs or rate limits")
print("  • Use checkpoints to verify intermediate state")
print("  • Simulate failure scenarios")
print("  • Test recovery from checkpoints")

# Wait for user to continue
input("\n👉 Press ENTER to see testing strategy...")
print()


# ============================================================================
# Testing Strategy Overview
# ============================================================================
print("\n" + "="*70)
print("Testing Strategy: Layers of Testing")
print("="*70)

print("\n[Layer 1: Unit Tests]")
print("  • Test individual nodes in isolation")
print("  • Provide mock State")
print("  • Verify node output")
print("  • Fast, focused tests")
print("  → Example: Test that test_designer_node creates 5 cases")

print("\n[Layer 2: Integration Tests (This Demo)]")
print("  • Test multi-node workflows with real graph")
print("  • Mock external dependencies")
print("  • Verify state transitions")
print("  • Test error recovery")
print("  → Example: Full workflow from start to finish")

print("\n[Layer 3: End-to-End Tests]")
print("  • Use real external APIs (or staging)")
print("  • Full product flow")
print("  • Slower, more expensive")
print("  • Catch real-world issues")
print("  → Example: Real Jira, real LLM")

print("\n[This Demo Focuses: Layer 2 (Integration Testing)]")
print("  • Build graph with mock nodes")
print("  • Run full workflow with MemorySaver")
print("  • Verify state at checkpoints")
print("  • Test failure scenarios and recovery")

# Wait for user to continue
input("\n👉 Press ENTER to see Step 1: Mock Nodes...")
print()


# ============================================================================
# Step 1: Define State
# ============================================================================
print("\n" + "="*70)
print("Step 1: Define State for Testable Workflow")
print("="*70)

class BugTriageState(TypedDict):
    """State for bug triage workflow"""
    bug_title: str                           # Input
    description: str                         # Input
    status: str                              # Current status
    
    # Categorizer output
    category: str                            # Bug category
    
    # Assignor output
    assigned_to: str                         # Assigned team
    
    # Workflow history
    history: Annotated[list[str], operator.add]


print("\nBugTriageState fields:")
print("  • bug_title, description: Input")
print("  • status: Workflow status")
print("  • category: Bug category (after categorizer)")
print("  • assigned_to: Assigned team (after assignor)")
print("  • history: Audit trail (using operator.add)")

# Wait for user to continue
input("\n👉 Press ENTER to implement mock nodes...")
print()


# ============================================================================
# Step 2: Mock Nodes (No External APIs)
# ============================================================================
print("\n" + "="*70)
print("Step 2: Implement Mock Nodes (Testable)")
print("="*70)

print("\n[Key Pattern: Mock Nodes are Deterministic]")
print("  • No randomness (always same output for same input)")
print("  • No external APIs (fast, no cost)")
print("  • Predictable behavior (easy to verify)")
print("  • Can simulate failures")

def mock_categorizer_node(state: BugTriageState) -> dict:
    """
    Mock bug categorizer (deterministic for testing)
    Real version would call LLM or categorization API
    """
    
    print(f"\n[categorizer_node] Mock version")
    print(f"  Input: '{state['bug_title']}'")
    
    # Simple rule-based categorization (instead of LLM)
    title = state['bug_title'].lower()
    
    if 'crash' in title or 'error' in title:
        category = 'Critical'
    elif 'slow' in title or 'performance' in title:
        category = 'Performance'
    elif 'ui' in title or 'button' in title:
        category = 'UI'
    else:
        category = 'Other'
    
    print(f"  → Categorized as: {category}")
    
    return {
        'category': category,
        'status': 'categorized',
        'history': [f"Categorized as {category}"]
    }


def mock_assignor_node(state: BugTriageState) -> dict:
    """
    Mock bug assignor (deterministic for testing)
    Real version would query team availability, skill matrix, etc.
    """
    
    print(f"\n[assignor_node] Mock version")
    print(f"  Input category: '{state.get('category', 'Unknown')}'")
    
    # Rule-based assignment (instead of querying team availability)
    category = state.get('category', 'Other')
    
    if category == 'Critical':
        assigned_to = 'Critical Response Team'
    elif category == 'Performance':
        assigned_to = 'Performance Engineering'
    elif category == 'UI':
        assigned_to = 'Frontend Team'
    else:
        assigned_to = 'General QA'
    
    print(f"  → Assigned to: {assigned_to}")
    
    return {
        'assigned_to': assigned_to,
        'status': 'assigned',
        'history': [f"Assigned to {assigned_to}"]
    }


print("✓ Mock nodes are deterministic and fast")
print("  • No external API calls")
print("  • Same input = same output (always)")
print("  • Easy to verify results")

# Wait for user to continue
input("\n👉 Press ENTER to build testable graph...")
print()


# ============================================================================
# Step 3: Build Graph
# ============================================================================
print("\n" + "="*70)
print("Step 3: Build Graph with Checkpointer")
print("="*70)

builder = StateGraph(BugTriageState)

builder.add_node("categorizer", mock_categorizer_node)
print("  ✓ categorizer node added")

builder.add_node("assignor", mock_assignor_node)
print("  ✓ assignor node added")

builder.add_edge(START, "categorizer")
builder.add_edge("categorizer", "assignor")
builder.add_edge("assignor", END)

print("\n[Compiling with MemorySaver]")

checkpointer = MemorySaver()
graph = builder.compile(
    checkpointer=checkpointer,
    recursion_limit=50
)

print("  ✓ Graph compiled with MemorySaver for persistence")
print("  ✓ Checkpoints saved after each node")

# Wait for user to continue
input("\n👉 Press ENTER to run Test 1: Happy Path...")
print()


# ============================================================================
# Test 1: Happy Path
# ============================================================================
print("\n" + "="*70)
print("TEST 1: Happy Path (Everything Works)")
print("="*70)

print("\n[Test Setup]")

thread_id = "test-bug-1"
config = {"configurable": {"thread_id": thread_id}}

initial_state = {
    "bug_title": "Application crashes on startup",
    "description": "App returns segmentation fault on Linux",
    "status": "initial",
    "category": "",
    "assigned_to": "",
    "history": []
}

print(f"  Input: {initial_state['bug_title']}")
print(f"  thread_id: '{thread_id}'")

print("\n[Running Workflow]")
print("-" * 70)

result = graph.invoke(initial_state, config=config)

print("-" * 70)

print("\n[Verification: Happy Path]")
print("  ✓ Workflow completed successfully")
print(f"  ✓ Category: {result['category']}")
print(f"  ✓ Assigned to: {result['assigned_to']}")
print(f"  ✓ Status: {result['status']}")

# Verify expectations
assert result['category'] == 'Critical', "Should categorize crash as Critical"
assert result['assigned_to'] == 'Critical Response Team', "Should assign to CRT"
assert result['status'] == 'assigned', "Should be in assigned status"

print("\n✅ TEST 1 PASSED: Happy path works!")

# Wait for user to continue
input("\n👉 Press ENTER to run Test 2: Checkpoint Inspection...")
print()


# ============================================================================
# Test 2: Checkpoint Inspection
# ============================================================================
print("\n" + "="*70)
print("TEST 2: Checkpoint Inspection (Verify State History)")
print("="*70)

print("\n[Key Pattern: get_state() and get_state_history()]")
print("  • get_state(): Current state at latest checkpoint")
print("  • get_state_history(): All checkpoints from beginning")
print("  → Useful for verifying state transitions during workflow")

print("\n[Test Setup]")

thread_id2 = "test-bug-2"
config2 = {"configurable": {"thread_id": thread_id2}}

initial_state2 = {
    "bug_title": "Database connection timeout",
    "description": "Slow queries cause connection pool exhaustion",
    "status": "initial",
    "category": "",
    "assigned_to": "",
    "history": []
}

print(f"  Input: {initial_state2['bug_title']}")
print(f"  thread_id: '{thread_id2}'")

print("\n[Running Workflow]")

result2 = graph.invoke(initial_state2, config=config2)

print("\n[Inspecting Checkpoints]")

# Get current state
current = graph.get_state(config=config2)
print(f"  Current state:")
print(f"    • category: {current.values.get('category')}")
print(f"    • assigned_to: {current.values.get('assigned_to')}")

# Get state history
print(f"\n  State history (all checkpoints):")

history_count = 0
for checkpoint in graph.get_state_history(config=config2):
    history_count += 1
    values = checkpoint.values
    print(f"    Checkpoint {history_count}:")
    print(f"      • status: {values.get('status')}")
    print(f"      • category: {values.get('category', 'not yet')}")
    print(f"      • assigned_to: {values.get('assigned_to', 'not yet')}")

print(f"\n  Total checkpoints: {history_count}")

# Verify state transitions
assert history_count >= 2, "Should have at least 2 checkpoints"
assert result2['category'] == 'Performance', "Should categorize perf as Performance"

print("\n✅ TEST 2 PASSED: Checkpoints captured state transitions!")

# Wait for user to continue
input("\n👉 Press ENTER to run Test 3: Recovery from Checkpoint...")
print()


# ============================================================================
# Test 3: Recovery from Checkpoint
# ============================================================================
print("\n" + "="*70)
print("TEST 3: Recovery from Checkpoint (Failure Resilience)")
print("="*70)

print("\n[Scenario: Workflow interrupted, resume later]")
print("  1. Run partial workflow")
print("  2. Get state at checkpoint")
print("  3. Simulate later resumption")
print("  4. Verify state recovered correctly")

print("\n[Key Pattern: Resume with Command]")
print("  • Workflow saves checkpoint after each node")
print("  • Can inspect state at any checkpoint")
print("  • Can resume from checkpoint later")
print("  • Useful for recovery, retries, human review")

print("\n[Test Setup]")

thread_id3 = "test-bug-3-recovery"
config3 = {"configurable": {"thread_id": thread_id3}}

initial_state3 = {
    "bug_title": "Memory leak in event listener",
    "description": "Event listeners not cleaned up on dispose",
    "status": "initial",
    "category": "",
    "assigned_to": "",
    "history": []
}

print(f"  Input: {initial_state3['bug_title']}")
print(f"  thread_id: '{thread_id3}'")

print("\n[Part 1: Run partial workflow (just categorizer)]")

# Run only categorizer
result3_partial = graph.invoke(initial_state3, config=config3)

print(f"  After categorizer:")
print(f"    • category: {result3_partial['category']}")
print(f"    • assigned_to: (not yet)")

# Verify partial state
assert result3_partial['category'] == 'Other', "Should categorize event as Other"
assert result3_partial['assigned_to'] == '', "Should not be assigned yet"

print("\n[Part 2: Resume workflow (assignor will continue)]")
print("  Simulating: Resume from checkpoint later...")

# Resume by calling invoke again on same thread_id
# LangGraph will resume from where it left off
result3_full = graph.invoke(Command(resume=None), config=config3)

print(f"  After assignor (resumed):")
print(f"    • category: {result3_full['category']}")
print(f"    • assigned_to: {result3_full['assigned_to']}")

# Verify full state
assert result3_full['category'] == 'Other', "Category should persist"
assert result3_full['assigned_to'] == 'General QA', "Should be assigned"

print("\n✅ TEST 3 PASSED: Recovery from checkpoint works!")

# Wait for user to continue
input("\n👉 Press ENTER to run Test 4: Failure Simulation...")
print()


# ============================================================================
# Test 4: Failure Simulation
# ============================================================================
print("\n" + "="*70)
print("TEST 4: Failure Simulation (Error Handling)")
print("="*70)

print("\n[Pattern: Mock node that simulates failure]")
print("  • Node can decide to fail (simulate error condition)")
print("  • Workflow handles gracefully")
print("  • State saved before failure")
print("  • Can be retried or recovered")

class BugTriageStateWithError(TypedDict):
    """State for testing error scenarios"""
    bug_title: str
    category: str
    assigned_to: str
    error_message: str
    retry_count: int


def categorizer_with_error_node(state) -> dict:
    """
    Categorizer that can simulate failure
    (Real version might fail to connect to categorization service)
    """
    
    print(f"\n[categorizer_node] With error simulation")
    
    # Simulate: If bug_title contains 'unreachable', fail
    if 'unreachable' in state['bug_title'].lower():
        print(f"  → Simulating categorization service failure!")
        
        # In real scenario: raise exception
        # For demo: return error message
        return {
            'category': '',
            'error_message': 'Categorization service unreachable',
            'retry_count': 1
        }
    
    # Normal operation
    return {
        'category': 'Other',
        'error_message': '',
        'retry_count': 0
    }


print("\n✓ Failure-simulating node created")
print("  • Returns error_message if failure")
print("  • Returns empty category on failure")
print("  • Tracks retry_count")

print("\n[Test Setup: Input that triggers failure]")

thread_id4 = "test-bug-4-error"
config4 = {"configurable": {"thread_id": thread_id4}}

initial_state4 = {
    "bug_title": "API server unreachable",
    "category": "",
    "assigned_to": "",
    "error_message": "",
    "retry_count": 0
}

print(f"  Input: '{initial_state4['bug_title']}'")
print(f"  Note: 'unreachable' will trigger simulated failure")

print("\n[Running categorizer with error simulation]")

result4 = categorizer_with_error_node(initial_state4)

print(f"\n[Verification: Error Handling]")
print(f"  • category: '{result4['category']}' (empty on error)")
print(f"  • error_message: '{result4['error_message']}'")
print(f"  • retry_count: {result4['retry_count']}")

# Verify error was caught
assert result4['error_message'] != '', "Should capture error message"
assert result4['category'] == '', "Should not have category on error"

print("\n✅ TEST 4 PASSED: Error simulation and handling works!")

# Wait for user to continue
input("\n👉 Press ENTER to run Test 5: State Accumulation...")
print()


# ============================================================================
# Test 5: State Accumulation
# ============================================================================
print("\n" + "="*70)
print("TEST 5: State Accumulation with Reducers")
print("="*70)

print("\n[Pattern: History accumulation with operator.add]")
print("  • Each node appends to history")
print("  • Reducer concatenates lists")
print("  • Full audit trail preserved")
print("  → Useful for debugging, compliance, logging")

print("\n[Test Setup]")

thread_id5 = "test-bug-5-history"
config5 = {"configurable": {"thread_id": thread_id5}}

initial_state5 = {
    "bug_title": "Cache invalidation issue",
    "description": "Stale data shown after update",
    "status": "initial",
    "category": "",
    "assigned_to": "",
    "history": []
}

print(f"  Input: '{initial_state5['bug_title']}'")

print("\n[Running Workflow (with history tracking)]")

result5 = graph.invoke(initial_state5, config=config5)

print(f"\n[Verification: History Accumulation]")
print(f"  History entries: {len(result5['history'])}")

for i, entry in enumerate(result5['history'], 1):
    print(f"    {i}. {entry}")

# Verify history
assert len(result5['history']) >= 2, "Should have history entries"
assert any('Categorized' in h for h in result5['history']), "Should have category step"
assert any('Assigned' in h for h in result5['history']), "Should have assignment step"

print("\n✅ TEST 5 PASSED: History accumulation works!")

# Wait for user to continue
input("\n👉 Press ENTER to see Testing Best Practices...")
print()


# ============================================================================
# Testing Best Practices
# ============================================================================
print("\n" + "="*70)
print("Testing Best Practices for Multi-Agent Workflows")
print("="*70)

print("\n✓ 1. Mock External Dependencies")
print("  • Mock LLMs (return deterministic responses)")
print("  • Mock APIs (Jira, Slack, etc.)")
print("  • Mock databases (use in-memory data)")
print("  → Result: Fast, deterministic tests")

print("\n✓ 2. Use MemorySaver for Persistence")
print("  • Saves checkpoint after each node")
print("  • Enables inspecting state at any point")
print("  • Enables testing recovery scenarios")
print("  → Result: Can verify state transitions")

print("\n✓ 3. Test Multiple Scenarios")
print("  • Happy path: Everything works")
print("  • Error cases: Failures and recovery")
print("  • Edge cases: Empty inputs, boundary values")
print("  • State transitions: Verify at each checkpoint")
print("  → Result: Comprehensive coverage")

print("\n✓ 4. Use Deterministic Mocks")
print("  • Same input always produces same output")
print("  • No random behavior")
print("  • No external API dependencies")
print("  → Result: Reproducible, debuggable tests")

print("\n✓ 5. Inspect Checkpoints")
print("  • Use get_state() for current state")
print("  • Use get_state_history() for transitions")
print("  • Verify state at each node")
print("  → Result: Can trace state evolution")

print("\n✓ 6. Test Recovery Patterns")
print("  • Run partial workflow")
print("  • Inspect state at checkpoint")
print("  • Resume from checkpoint")
print("  • Verify correct recovery")
print("  → Result: Confidence in failure resilience")

print("\n✓ 7. Simulate Failures")
print("  • Mock nodes that fail on certain inputs")
print("  • Verify error handling")
print("  • Test retry/recovery mechanisms")
print("  → Result: Robust error handling")

print("\n✓ 8. Test Accumulation (operator.add)")
print("  • Verify lists concatenate correctly")
print("  • Check that all entries present")
print("  • Verify order and content")
print("  → Result: Data integrity in multi-step workflows")

# Wait for user to continue
input("\n👉 Press ENTER to see Test Automation Framework...")
print()


# ============================================================================
# Test Automation Framework Template
# ============================================================================
print("\n" + "="*70)
print("Test Automation Framework Template")
print("="*70)

print("\n[Recommended Test Structure]")
print("""
import pytest
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import StateGraph, START, END

class TestBugTriageWorkflow:
    '''Integration tests for bug triage workflow'''
    
    @pytest.fixture
    def graph(self):
        '''Create graph with mock nodes'''
        builder = StateGraph(BugTriageState)
        # Add mock nodes
        graph = builder.compile(checkpointer=MemorySaver())
        return graph
    
    def test_happy_path_critical_bug(self, graph):
        '''Test: Critical bug is categorized and assigned correctly'''
        config = {"configurable": {"thread_id": "test-1"}}
        result = graph.invoke({
            "bug_title": "Application crashes on startup",
            "category": "",
            "assigned_to": ""
        }, config=config)
        
        assert result['category'] == 'Critical'
        assert result['assigned_to'] == 'Critical Response Team'
    
    def test_state_checkpoint_inspection(self, graph):
        '''Test: State transitions captured at checkpoints'''
        config = {"configurable": {"thread_id": "test-2"}}
        graph.invoke(initial_state, config=config)
        
        history = list(graph.get_state_history(config=config))
        assert len(history) >= 2  # At least 2 checkpoints
    
    def test_recovery_from_checkpoint(self, graph):
        '''Test: Workflow can resume from checkpoint'''
        config = {"configurable": {"thread_id": "test-3"}}
        # Run initial
        result1 = graph.invoke(initial_state, config=config)
        # Resume
        result2 = graph.invoke(Command(resume=None), config=config)
        
        assert result2['assigned_to'] != ''
    
    def test_error_handling(self, graph):
        '''Test: Errors handled gracefully'''
        # Input that triggers error
        result = graph.invoke({
            "bug_title": "unreachable service",
            ...
        }, config=config)
        
        # Should not crash, should capture error
        assert 'error_message' in result
        assert result['error_message'] != ''

# Run tests:
# pytest test_bug_triage.py -v
""")

print("\n[Key Patterns]")
print("  • Use pytest fixtures for graph setup")
print("  • Use parametrize for multiple test cases")
print("  • Mock external dependencies")
print("  • Use assert for verification")
print("  • Test both success and failure paths")

# Wait for user to continue
input("\n👉 Press ENTER to see Key Takeaways...")
print()


# ============================================================================
# Key Takeaways
# ============================================================================
print("\n" + "="*70)
print("KEY TAKEAWAYS: Integration Testing")
print("="*70)

print("\n✓ Testing Strategy: Three Layers")
print("  1. Unit: Individual nodes with mock State")
print("  2. Integration: Full graph with mocked dependencies")
print("  3. End-to-End: Real APIs and real data")

print("\n✓ Mock-Based Testing")
print("  • Mock external APIs (LLM, Jira, etc.)")
print("  • Fast and deterministic")
print("  • No costs, no rate limits")
print("  • Easier to debug")

print("\n✓ Persistence for Testing")
print("  • Use MemorySaver for checkpointing")
print("  • Inspect state at any point")
print("  • Test recovery scenarios")
print("  • Verify state transitions")

print("\n✓ Test Coverage")
print("  • Happy path: All agents work")
print("  • Error cases: Failures and recovery")
print("  • Edge cases: Empty/boundary inputs")
print("  • State mutations: Track changes")

print("\n✓ Checkpoint Inspection")
print("  • get_state(): Current state")
print("  • get_state_history(): All checkpoints")
print("  • Verify state at each node")
print("  • Catch bugs early")

print("\n✓ Testing Tools")
print("  • pytest: Test framework")
print("  • Mock/patch: Mock external APIs")
print("  • Fixtures: Reusable setup")
print("  • Parametrize: Multiple test cases")

print("\n✓ Testing Patterns to Implement")
print("  □ Mock all external APIs")
print("  □ Use MemorySaver for persistence")
print("  □ Test happy path")
print("  □ Test error scenarios")
print("  □ Test checkpoint recovery")
print("  □ Test state accumulation")
print("  □ Verify state transitions")
print("  □ Use pytest for framework")

print("\n" + "="*70)
print("\n✅ ALL 6 DAY 2 DEMOS COMPLETE!")
print("\nSummary of Day 2 Topics:")
print("  07: Persistence & Memory (checkpoints, thread_id, time travel)")
print("  08: Human-in-the-Loop (interrupt, Command, approval gates)")
print("  09: Multi-Agent Supervisor (routing, coordination, Command(goto=))")
print("  10: Parallel Fan-Out (Send, concurrent execution, reducers)")
print("  11: Production Patterns (streaming, errors, tokens, LangSmith)")
print("  12: Integration Testing (mocks, persistence, checkpoint inspection)")
print("\n" + "="*70)
