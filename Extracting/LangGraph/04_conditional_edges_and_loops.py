"""
Day 1 Demo 4: Conditional Edges and Self-Correcting Loops
===========================================================

This file demonstrates how to add DYNAMIC ROUTING to your LangGraph.
Instead of a fixed linear flow, we'll route conditionally based on
validation results.

Learning Objectives:
- Understand conditional edges (dynamic routing)
- Write a router function
- Create self-correcting loops
- Understand retry_count as a safety mechanism
- Know the difference between retry_count and recursion_limit

Key Concepts:
- Router functions return the NEXT NODE NAME (string)
- add_conditional_edges() attaches a router to a node
- Loops let you refine output until it's good
- Always guard loops with retry counters and recursion limits
"""

from typing import TypedDict, Annotated, Literal
import operator

print("\n" + "="*70)
print("Demo 4: Conditional Edges and Self-Correcting Loops")
print("="*70)

# Import LangGraph components
from langgraph.graph import StateGraph, START, END

print("\n[Checking LangGraph installation]")
print("✓ langgraph imported successfully")


# ============================================================================
# STEP 1: Define State (Same as before)
# ============================================================================
print("\n" + "="*70)
print("STEP 1: Define State")
print("="*70)

class TestGenState(TypedDict):
    """State for test generation with retry capability"""
    requirement: str                                    # What to test
    test_cases: Annotated[list[str], operator.add]     # Generated tests (append)
    feedback: str                                       # Validation feedback
    retry_count: int                                    # Safety counter
    max_retries: int                                    # Maximum attempts


print("\nState fields:")
print("  - requirement: the user's request")
print("  - test_cases: generated tests (uses operator.add to append)")
print("  - feedback: validation results")
print("  - retry_count: how many times we've tried")
print("  - max_retries: maximum attempts to prevent infinite loops")

# Wait for user to continue
input("\n👉 Press ENTER to see the nodes...")
print()


# ============================================================================
# STEP 2: Define Nodes (From Demo 3)
# ============================================================================
print("\n" + "="*70)
print("STEP 2: Define Nodes")
print("="*70)

def draft_tests_node(state: TestGenState) -> dict:
    """Generate test cases based on feedback (if available)"""
    
    requirement = state["requirement"]
    retry_count = state["retry_count"]
    feedback = state.get("feedback", "")
    
    print(f"\n[draft_tests_node] Attempt #{retry_count + 1}")
    print(f"  Requirement: '{requirement}'")
    
    if feedback:
        print(f"  Previous feedback: {feedback}")
        print(f"  Action: Regenerating tests based on feedback...")
    else:
        print(f"  Action: Generating initial test cases...")
    
    # Simulate what the LLM would generate
    # On first attempt: positive cases only
    # On retry: add negative/edge cases
    
    if retry_count == 0:
        # First attempt: start with positive cases
        new_tests = [
            f"✓ Test: {requirement} with valid input",
            f"✓ Test: {requirement} with normal data"
        ]
    else:
        # Retry: add negative/edge cases
        new_tests = [
            f"✗ Test: {requirement} with invalid input",
            f"✗ Test: {requirement} with empty input",
            f"⚡ Test: {requirement} with boundary values"
        ]
    
    print(f"  Generated: {len(new_tests)} new test cases")
    
    # Return updated fields
    # Note: test_cases has operator.add, so this APPENDS
    return {
        "test_cases": new_tests,
        "feedback": "",  # Clear feedback for new generation
        "retry_count": state["retry_count"] + 1  # Increment
    }


def validate_tests_node(state: TestGenState) -> dict:
    """Validate the test suite"""
    
    test_cases = state["test_cases"]
    
    print(f"\n[validate_tests_node]")
    print(f"  Validating {len(test_cases)} test cases...")
    
    # Simple validation heuristic
    has_positive = any("✓" in test for test in test_cases)
    has_negative = any("✗" in test for test in test_cases)
    has_edge = any("⚡" in test for test in test_cases)
    
    print(f"    Positive cases: {has_positive}")
    print(f"    Negative cases: {has_negative}")
    print(f"    Edge cases: {has_edge}")
    
    # Determine validation status
    if len(test_cases) < 2:
        feedback = "Need at least 2 test cases"
        print(f"  Result: ❌ FAIL - {feedback}")
    elif not has_negative:
        feedback = "Add negative test cases (error handling)"
        print(f"  Result: ⚠️  INCOMPLETE - {feedback}")
    elif not has_edge:
        feedback = "Consider adding edge case tests"
        print(f"  Result: ⚠️  INCOMPLETE - {feedback}")
    else:
        feedback = "✅ PASS - Comprehensive test suite!"
        print(f"  Result: ✅ PASS")
    
    return {"feedback": feedback}

# Wait for user to continue
input("\n👉 Press ENTER to learn about ROUTER FUNCTIONS...")
print()


# ============================================================================
# STEP 3: Define the Router Function (NEW!)
# ============================================================================
print("\n" + "="*70)
print("STEP 3: Define the Router Function")
print("="*70)

print("\nWhat is a router function?")
print("- Takes the current State as input")
print("- Looks at the State and decides: which node should run next?")
print("- Returns the NAME of the next node (as a string)")
print("- Or returns END to finish the graph")

print("\n[Router Function: route_validation_result]")

def route_validation_result(state: TestGenState) -> Literal["draft", END]:
    """
    This router decides whether to:
    1. Loop back to draft (if validation failed and we have retries left)
    2. Exit to END (if validation passed or we've hit max retries)
    
    Parameters:
        state: Current State (contains feedback, retry_count, max_retries)
    
    Returns:
        Literal["draft", END]: The next node name or END
    
    Why Literal[...]?
        Type hints help LangGraph automatically create accurate diagrams
    """
    
    feedback = state["feedback"]
    retry_count = state["retry_count"]
    max_retries = state["max_retries"]
    
    print(f"\n[Router] Making routing decision...")
    print(f"  Current feedback: {feedback}")
    print(f"  Retry count: {retry_count}/{max_retries}")
    
    # Check if validation passed
    if feedback.startswith("✅"):
        print(f"  Decision: ✅ Validation PASSED → Go to END")
        return END
    
    # Check if we've hit max retries
    if retry_count >= max_retries:
        print(f"  Decision: ⚠️  Max retries reached → Go to END")
        return END
    
    # Otherwise, loop back to improve the tests
    print(f"  Decision: 🔄 Loop back to draft for improvement")
    return "draft"


print("\nRouter Logic:")
print("  IF feedback starts with '✅' (PASS)")
print("     → Return END (we're done!)")
print("  ELSE IF retry_count >= max_retries")
print("     → Return END (safety limit reached)")
print("  ELSE")
print("     → Return 'draft' (loop back to improve)")


# ============================================================================
# STEP 4: Build the Graph with Conditional Edges
# ============================================================================
print("\n" + "="*70)
print("STEP 4: Build Graph with Conditional Edges")
print("="*70)

print("\n[Creating StateGraph]")
builder = StateGraph(TestGenState)

print("\n[Adding Nodes]")
builder.add_node("draft", draft_tests_node)
print("  ✓ Added node: 'draft'")

builder.add_node("validate", validate_tests_node)
print("  ✓ Added node: 'validate'")

print("\n[Adding Edges]")

# Normal edge from START to draft
builder.add_edge(START, "draft")
print("  ✓ START → draft (normal edge)")

# Normal edge from draft to validate
builder.add_edge("draft", "validate")
print("  ✓ draft → validate (normal edge)")

# CONDITIONAL edge from validate
print("\n[Adding Conditional Edge]")
print("  This is new! Instead of a fixed target,")
print("  the router function decides the next node")

builder.add_conditional_edges(
    source="validate",              # Node that just finished
    path=route_validation_result,   # Router function to call
    # Optional: explicit path mapping (usually not needed)
    # path_map={"draft": "draft", END: END}
)

print("  ✓ validate → [router decides] → 'draft' OR END")

print("\n[Graph Structure (With Loop)]")
print("""
        ┌─────────────────────────┐
        │                         │
        ▼                         │
   START → draft → validate       │
                       │          │
                       └──────────┘
                         (loop if not ready)
""")


# ============================================================================
# STEP 5: Compile and Invoke
# ============================================================================
print("\n" + "="*70)
print("STEP 5: Compile and Invoke")
print("="*70)

print("\n[Compiling graph]")
graph = builder.compile()
print("✓ Graph compiled successfully!")

print("\n[Preparing input]")
input_data = {
    "requirement": "Password reset with email verification",
    "test_cases": [],
    "feedback": "",
    "retry_count": 0,
    "max_retries": 3  # Safety limit
}

print(f"\nInput:")
print(f"  requirement: '{input_data['requirement']}'")
print(f"  max_retries: {input_data['max_retries']}")

print("\n[Invoking graph - Self-Correcting Loop in Action!]")
print("=" * 70)

# Invoke with recursion_limit to prevent infinite loops
result = graph.invoke(
    input_data,
    config={"recursion_limit": 10}  # Framework-level safety limit
)

print("=" * 70)

print("\n[Execution Summary]")

# Wait for user to continue
input("\n👉 Press ENTER to see the results...")
print()

print(f"\nFinal State:")
print(f"  Total iterations: {result['retry_count']}")
print(f"  Test cases generated: {len(result['test_cases'])}")
print(f"  Final result: {result['feedback']}")

print(f"\nGenerated Test Cases:")
for i, test in enumerate(result['test_cases'], 1):
    print(f"  {i}. {test}")

# Wait for user to continue
input("\n👉 Press ENTER to learn about safety mechanisms...")
print()


# ============================================================================
# Safety Mechanisms
# ============================================================================
print("\n" + "="*70)
print("Safety Mechanisms: Preventing Infinite Loops")
print("="*70)

print("\nWhy we need TWO layers of protection:")

print("\n1️⃣  APPLICATION-LEVEL (retry_count):")
print("   - Track in State")
print("   - Router can exit gracefully")
print("   - Gives you control over when to stop")
print("   - Example: max_retries = 3")

print("\n2️⃣  FRAMEWORK-LEVEL (recursion_limit):")
print("   - Enforced by LangGraph")
print("   - Default: 25 steps")
print("   - Raises GraphRecursionError if exceeded")
print("   - Hard limit that can't be bypassed")
print("   - Example: config={'recursion_limit': 10}")

print("\n✓ Always use BOTH!")
print("   - retry_count lets you exit gracefully")
print("   - recursion_limit prevents runaway execution")


# ============================================================================
# Comparison with Conditional vs Linear
# ============================================================================
print("\n" + "="*70)
print("Comparison: Linear vs Conditional Flow")
print("="*70)

print("\nLinear Flow (Demo 3):")
print("  START → draft → validate → END")
print("  Each node runs ONCE")
print("  No feedback loop")

print("\nConditional Flow (This Demo):")
print("  START → draft → validate → [router decides]")
print("                                 ├→ END (if ready)")
print("                                 └→ draft (if not ready)")
print("  Nodes can run MULTIPLE times")
print("  Router makes dynamic decisions")
print("  SELF-CORRECTING!")


# ============================================================================
# Key Takeaways
# ============================================================================
print("\n" + "="*70)
print("KEY TAKEAWAYS: Conditional Edges and Loops")
print("="*70)

print("\n✓ ROUTER FUNCTION:")
print("  def router(state: State) -> Literal[...]: return node_name")
print("  Takes State, returns the NEXT node name as a string")

print("\n✓ add_conditional_edges():")
print("  builder.add_conditional_edges(source='node', path=router_func)")
print("  Attaches dynamic routing to a node")

print("\n✓ SELF-CORRECTING LOOPS:")
print("  Node → Router → (Node again or END)")
print("  Keeps running until validation passes or limit reached")

print("\n✓ TWO SAFETY LAYERS:")
print("  1. retry_count in State (application-level)")
print("  2. recursion_limit in config (framework-level)")

print("\n✓ RULE OF THUMB:")
print("  - Use retry_count for graceful degradation")
print("  - Use recursion_limit for hard safety")
print("  - Always guard loops with both!")

# Wait for user to continue
input("\n👉 Press ENTER to continue to Demo 5...")
print()

print("\n" + "="*70)
print("\n✓ Ready for Demo 5: Building a Transparent ReAct Agent!")
print("  (See: 05_react_agent_simple.py)")
print("\n" + "="*70)
