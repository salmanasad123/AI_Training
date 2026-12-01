"""
Day 1 Demo 3: Building Your First Real LangGraph
=================================================

This file demonstrates how to build a complete LangGraph application.
We'll use the Ollama model (gemma4:latest) to generate and validate test cases.

Learning Objectives:
- Build a StateGraph with State definition
- Register nodes with add_node()
- Connect nodes with add_edge() (normal edges)
- Compile the graph into a Runnable
- Invoke the graph like you would with LCEL chains

Key Concepts:
- StateGraph is the foundation of any LangGraph
- add_node() registers a worker function
- add_edge() defines the control flow
- compile() creates the final executable graph
- invoke() and stream() work just like LCEL
"""

from typing import TypedDict, Annotated
import operator

print("\n" + "="*70)
print("Demo 3: Building Your First Real LangGraph")
print("="*70)

# First, let's check if Ollama is running
print("\n[Checking Ollama Installation]")
try:
    from langchain_ollama import ChatOllama
    print("✓ langchain_ollama is installed")
except ImportError:
    print("✗ langchain_ollama not found")
    print("  → Install with: pip install langchain-ollama")
    print("  → Make sure Ollama is running: ollama serve")
    print("  → Pull model: ollama pull gemma4:latest")

# Import LangGraph components
print("\n[Importing LangGraph Components]")
try:
    from langgraph.graph import StateGraph, START, END
    print("✓ langgraph is installed")
except ImportError:
    print("✗ langgraph not found")
    print("  → Install with: pip install langgraph")


# ============================================================================
# STEP 1: Define State
# ============================================================================
print("\n" + "="*70)
print("STEP 1: Define the State (Shared Data Schema)")
print("="*70)

class TestGenState(TypedDict):
    """
    This is our shared whiteboard for the test generation workflow.
    
    Every field here is something the graph needs to track:
    """
    # The input from the user
    requirement: str
    
    # The generated test cases (we want to APPEND, so we use a reducer)
    test_cases: Annotated[list[str], operator.add]
    
    # Validation feedback
    feedback: str
    
    # Safety counter to prevent infinite loops
    retry_count: int


print("\nState Schema:")
print("  - requirement: str (what we need to test)")
print("  - test_cases: list[str] with operator.add reducer (APPEND mode)")
print("  - feedback: str (validation results)")
print("  - retry_count: int (loop counter)")

print("\n✓ Why operator.add for test_cases?")
print("  → We want to APPEND new tests to existing tests")
print("  → operator.add(old_list, new_list) concatenates them")


# ============================================================================
# STEP 2: Define Nodes (Worker Functions)
# ============================================================================
print("\n" + "="*70)
print("STEP 2: Define Nodes (Worker Functions)")
print("="*70)

print("\n[Node 1: Draft Test Cases]")

def draft_tests_node(state: TestGenState) -> dict:
    """
    This node generates test cases for a given requirement.
    
    In a real scenario, we would call an LLM:
        model = ChatOllama(model="gemma4:latest")
        prompt = f"Generate 2-3 test cases for: {requirement}"
        response = model.invoke(prompt)
    
    For this demo, we return mock data to keep things simple.
    """
    
    requirement = state["requirement"]
    retry_count = state["retry_count"]
    
    print(f"\n[draft_tests_node] Running...")
    print(f"  Input requirement: '{requirement}'")
    print(f"  Retry attempt: {retry_count + 1}")
    
    # In a real scenario with Ollama:
    # try:
    #     model = ChatOllama(model="gemma4:latest", temperature=0.3)
    #     prompt = f"""Generate 2 clear test cases for: {requirement}
    #                  Focus on positive scenarios (happy path).
    #                  Format: - Test case description"""
    #     response = model.invoke(prompt)
    #     test_cases = [line.strip() for line in response.content.split('\n') if line.strip().startswith('-')]
    # except Exception as e:
    #     print(f"    Error calling Ollama: {e}")
    #     test_cases = []
    
    # For demo purposes, return mock test cases
    if retry_count == 0:
        # First attempt: just positive cases
        generated_tests = [
            f"✓ Verify that '{requirement}' works with valid input",
            f"✓ Verify that '{requirement}' completes in reasonable time"
        ]
        print(f"  Generated {len(generated_tests)} positive test cases")
    else:
        # Retry: add negative cases
        generated_tests = [
            f"✗ Verify that '{requirement}' fails gracefully with invalid input",
            f"✗ Verify that '{requirement}' handles boundary cases"
        ]
        print(f"  Generated {len(generated_tests)} negative test cases")
    
    # IMPORTANT: Return ONLY updated fields
    # test_cases uses operator.add, so this will APPEND to existing tests
    return {
        "test_cases": generated_tests,
        "retry_count": state["retry_count"] + 1  # Increment counter
    }


print("\n[Node 2: Validate Test Cases]")

def validate_tests_node(state: TestGenState) -> dict:
    """
    This node validates that the test cases are comprehensive.
    
    Good test suites should cover:
    1. Positive cases (happy path)
    2. Negative cases (error handling)
    3. Edge cases
    """
    
    test_cases = state["test_cases"]
    
    print(f"\n[validate_tests_node] Running...")
    print(f"  Current test cases: {len(test_cases)} cases")
    
    # Check the quality of tests
    # Simple heuristic: good if we have both ✓ and ✗ indicators
    has_positive = any("✓" in test or "positive" in test.lower() for test in test_cases)
    has_negative = any("✗" in test or "negative" in test.lower() or "error" in test.lower() for test in test_cases)
    
    if len(test_cases) < 2:
        feedback = "❌ Need at least 2 test cases"
        is_valid = False
    elif not has_negative:
        feedback = "⚠️  Need negative test cases (error scenarios)"
        is_valid = False
    else:
        feedback = "✅ Test suite looks good!"
        is_valid = True
    
    print(f"  Validation result: {feedback}")
    
    # Return ONLY the fields we're updating
    return {"feedback": feedback}


# ============================================================================
# STEP 3: Build the Graph
# ============================================================================
print("\n" + "="*70)
print("STEP 3: Build the Graph (Connect State, Nodes, Edges)")
print("="*70)

print("\n[Initializing StateGraph]")

# 1. Create a graph with our State schema
builder = StateGraph(TestGenState)

print("✓ Created StateGraph with TestGenState")

print("\n[Adding Nodes]")

# 2. Register the nodes
builder.add_node("draft", draft_tests_node)
print("  ✓ Added node: 'draft'")

builder.add_node("validate", validate_tests_node)
print("  ✓ Added node: 'validate'")

print("\n[Adding Edges]")

# 3. Connect edges
# START is a special virtual node representing user input
builder.add_edge(START, "draft")
print("  ✓ START → draft")

builder.add_edge("draft", "validate")
print("  ✓ draft → validate")

builder.add_edge("validate", END)
print("  ✓ validate → END")

print("\n[Graph Structure (Linear Flow)]")
print("\n  START → draft → validate → END")
print("\n  This is a simple linear workflow (no loops yet)")
print("  (We'll add conditional loops in Demo 4)")


# ============================================================================
# STEP 4: Compile the Graph
# ============================================================================
print("\n" + "="*70)
print("STEP 4: Compile the Graph")
print("="*70)

print("\n[Compiling graph into a Runnable]")

graph = builder.compile()

print("✓ Graph compiled successfully!")
print("\nNotice: The compiled graph is a Runnable")
print("        Just like LCEL chains, it has:")
print("        - .invoke(input)")
print("        - .stream(input)")
print("        - .batch([inputs])")


# ============================================================================
# STEP 5: Invoke the Graph
# ============================================================================
print("\n" + "="*70)
print("STEP 5: Invoke the Graph")
print("="*70)

print("\n[Preparing input]")

# Create the input for the graph
# START node will receive this as the initial state
input_data = {
    "requirement": "User login with email and password",
    "test_cases": [],  # Start with empty list
    "feedback": "",    # Will be filled by validate node
    "retry_count": 0   # Will be incremented by draft node
}

print(f"\nInput to graph:")
print(f"  requirement: '{input_data['requirement']}'")
print(f"  test_cases: {input_data['test_cases']} (empty initially)")
print(f"  retry_count: {input_data['retry_count']}")

# Wait for user to continue
input("\n👉 Press ENTER to invoke the graph...")
print()

print("\n[Invoking graph]")
print("-" * 70)

# Invoke the graph
result = graph.invoke(input_data)

print("-" * 70)

print("\n[Graph Execution Complete!]")

# Wait for user to continue
input("\n👉 Press ENTER to see the results...")
print()

print(f"\nFinal State:")
print(f"  requirement: '{result['requirement']}'")
print(f"  test_cases: {len(result['test_cases'])} cases generated")
for i, test in enumerate(result['test_cases'], 1):
    print(f"    {i}. {test}")
print(f"  feedback: {result['feedback']}")
print(f"  retry_count: {result['retry_count']}")


# ============================================================================
# Bonus: Visualize the Graph Structure
# ============================================================================
print("\n" + "="*70)
print("BONUS: Graph Visualization")
print("="*70)

print("\n[Getting Mermaid diagram]")

try:
    # Get the graph structure as Mermaid syntax
    mermaid_code = graph.get_graph().draw_mermaid()
    
    print("\nGraph Structure (Mermaid):")
    print("-" * 70)
    print(mermaid_code)
    print("-" * 70)
    
    # Wait for user to continue
    input("\n👉 Press ENTER to see key differences from LCEL...")
    print()
    
    print("\n✓ To render as PNG:")
    print("  png_data = graph.get_graph().draw_mermaid_png()")
    print("  with open('graph.png', 'wb') as f:")
    print("      f.write(png_data)")
    
except Exception as e:
    print(f"Note: Mermaid diagram not available ({e})")
    print("This requires graphviz to be installed")


# ============================================================================
# Key Differences from LCEL
# ============================================================================
print("\n" + "="*70)
print("Key Differences from LCEL")
print("="*70)

print("\nLCEL (LCEL chains):")
print("  prompt | model | parser")
print("  → Data flows through a pipeline")
print("  → Each step passes output to next step")
print("  → Hard to loop back or branch")

print("\nLangGraph:")
print("  State → Node A → Node B → Node C")
print("  → All nodes see and update the same State")
print("  → Nodes explicitly return partial updates")
print("  → Easy to add loops and branches (next demos)")
print("  → Similar .invoke() and .stream() interface")

# Wait for user to continue
input("\n👉 Press ENTER to see the key takeaways...")
print()


# ============================================================================
# Key Takeaways
# ============================================================================
print("\n" + "="*70)
print("KEY TAKEAWAYS: Building a LangGraph")
print("="*70)

print("\n1️⃣  DEFINE STATE")
print("   class MyState(TypedDict): ...")

print("\n2️⃣  DEFINE NODES")
print("   def my_node(state: MyState) -> dict: ...")

print("\n3️⃣  CREATE BUILDER")
print("   builder = StateGraph(MyState)")

print("\n4️⃣  ADD NODES & EDGES")
print("   builder.add_node('name', node_func)")
print("   builder.add_edge(source, target)")

print("\n5️⃣  COMPILE")
print("   graph = builder.compile()")

print("\n6️⃣  INVOKE (like LCEL!)")
print("   result = graph.invoke(input_data)")

print("\n✓ That's it! You've built a LangGraph!")

print("\n" + "="*70)

# Wait for user to continue
input("\n👉 Press ENTER to continue to Demo 4...")
print()

print("\n✓ Ready for Demo 4: Adding Loops with Conditional Edges!")
print("  (See: 04_conditional_edges_and_loops.py)")
print("\n" + "="*70)
