"""
Day 1 Demo 2: Understanding LangGraph State & Primitives
==========================================================

This file demonstrates the THREE CORE PRIMITIVES of LangGraph:
1. STATE - The shared whiteboard / data schema
2. NODES - Worker functions that do the work
3. EDGES - Connections that determine flow

Learning Objectives:
- Understand TypedDict and how State works
- Learn how nodes read and return partial updates
- See how reducers prevent overwriting data
- Understand the difference between DEFAULT behavior and REDUCER behavior

Key Concepts:
- State is a TypedDict (typed dictionary)
- Nodes receive state as input, return a dictionary with updates
- Reducers control how returned values merge with existing state
- add_messages is a smart reducer for chat histories
"""

from typing import TypedDict, List, Annotated
import operator

print("\n" + "="*70)
print("Demo 2: LangGraph Core Primitives - State, Nodes, and Edges")
print("="*70)

# ============================================================================
# PRIMITIVE 1: STATE - The Shared Whiteboard
# ============================================================================
print("\n" + "="*70)
print("PRIMITIVE 1: STATE")
print("="*70)

print("\nWhat is State?")
print("- A TypedDict that defines EVERY piece of data your graph tracks")
print("- It's like a 'shared whiteboard' that all nodes can read and update")
print("- Every node receives the current State as input")
print("- Think of it as the 'memory' of your graph")

print("\n[Example 1: Simple Test Generation State]")

# This is a simple TypedDict - it's just a dictionary with type hints
class TestGenState(TypedDict):
    # The input requirement from the user
    requirement: str
    
    # The generated test cases
    test_cases: list[str]
    
    # Feedback from validation
    feedback: str
    
    # Safety counter to prevent infinite loops
    retry_count: int


print("\nState Schema defined:")
print("  - requirement: str (the input)")
print("  - test_cases: list[str] (what we generate)")
print("  - feedback: str (validation feedback)")
print("  - retry_count: int (how many times we've tried)")

print("\n[Creating a sample State instance]")

# This is what a State instance looks like
sample_state = {
    "requirement": "User login with email",
    "test_cases": ["Test valid login", "Test invalid password"],
    "feedback": "Need negative test cases",
    "retry_count": 1
}

print(f"\nSample State (like a whiteboard):")
for key, value in sample_state.items():
    print(f"  {key}: {value}")


# ============================================================================
# More Complex State Example
# ============================================================================
print("\n[Example 2: Chat Agent State - More Complex]")

# In a chat application, we need to track the conversation history
class SimpleChatState(TypedDict):
    # The messages in the conversation (each message is a dictionary)
    messages: list[dict]
    
    # Additional metadata
    user_id: str
    conversation_topic: str
    tool_calls_made: int


print("\nChat State Schema:")
print("  - messages: list[dict] (the conversation history)")
print("  - user_id: str (who is chatting)")
print("  - conversation_topic: str (what we're discussing)")
print("  - tool_calls_made: int (how many tools we've used)")

sample_chat_state = {
    "messages": [
        {"role": "user", "content": "What's my ticket status?"},
        {"role": "assistant", "content": "Let me check..."}
    ],
    "user_id": "user123",
    "conversation_topic": "QA Ticket Status",
    "tool_calls_made": 1
}

print("\nSample Chat State:")
for key, value in sample_chat_state.items():
    if key == "messages":
        print(f"  {key}:")
        for i, msg in enumerate(value, 1):
            print(f"    Message {i}: {msg}")
    else:
        print(f"  {key}: {value}")

# Wait for user to continue
input("\n👉 Press ENTER to learn about NODES...")
print()


# ============================================================================
# PRIMITIVE 2: NODES - Worker Functions
# ============================================================================
print("\n" + "="*70)
print("PRIMITIVE 2: NODES")
print("="*70)

print("\nWhat is a Node?")
print("- A Python function that takes State as input")
print("- Performs work (call LLM, validate data, call API, etc.)")
print("- Returns a PARTIAL dictionary with ONLY updated fields")
print("- LangGraph automatically merges the returned dict into State")

print("\n[Example 1: Simple Validation Node]")

def validate_tests_node(state: TestGenState) -> dict:
    """
    This node checks if the test cases are good enough.
    
    Parameters:
        state: The current State (contains test_cases, feedback, etc.)
    
    Returns:
        A dictionary with ONLY the fields we're updating
        (In this case, we're only updating 'feedback')
    
    Important: We DON'T return the entire state!
    We only return what changed!
    """
    
    # Read from state
    tests = state["test_cases"]
    
    print(f"\n  [validate_tests_node] Starting validation...")
    print(f"    Current test cases: {tests}")
    
    # Do some work (validation logic)
    # In a real scenario, this might call an LLM
    
    if len(tests) < 2:
        feedback = "Need at least 2 test cases"
        print(f"    Result: FAILED - {feedback}")
    elif any("negative" in test.lower() or "error" in test.lower() for test in tests):
        feedback = "PASS - Tests look good!"
        print(f"    Result: PASSED - {feedback}")
    else:
        feedback = "Add negative test cases"
        print(f"    Result: INCOMPLETE - {feedback}")
    
    # IMPORTANT: Return ONLY what we're updating!
    # We're updating "feedback" but NOT modifying other fields
    return {"feedback": feedback}


# Let's trace through what happens
print("\n[Tracing how a node works]")

initial_state = {
    "requirement": "User login",
    "test_cases": ["Test valid login", "Test invalid password"],
    "feedback": "",  # Will be updated by the node
    "retry_count": 0
}

print(f"\n1. Initial State:")
print(f"   feedback: '{initial_state['feedback']}'")

# Simulate calling the node
node_result = validate_tests_node(initial_state)

print(f"\n2. Node returns (partial update):")
print(f"   {node_result}")

print(f"\n3. After LangGraph merges the update:")
print(f"   feedback: '{node_result['feedback']}'")
print(f"   (other fields unchanged)")

# Wait for user to continue
input("\n👉 Press ENTER to see another node example...")
print()


print("\n[Example 2: Draft Test Cases Node]")

def draft_tests_node(state: TestGenState) -> dict:
    """
    This node generates test cases from a requirement.
    
    In a real scenario, we'd call an LLM like:
        response = model.invoke(state["requirement"])
        return {"test_cases": response.test_cases}
    
    For this demo, we just return mock data.
    """
    
    requirement = state["requirement"]
    
    print(f"\n  [draft_tests_node] Generating tests...")
    print(f"    Requirement: {requirement}")
    
    # In a real scenario, this would call an LLM
    # For now, we return mock test cases
    mock_tests = [
        f"Test Case 1: Verify that {requirement} works with valid input",
        f"Test Case 2: Verify that {requirement} fails gracefully with invalid input",
        f"Test Case 3: Verify that {requirement} handles edge cases"
    ]
    
    print(f"    Generated {len(mock_tests)} test cases")
    
    # Return ONLY what we're updating
    # We're not changing requirement or feedback, so don't return them!
    return {
        "test_cases": mock_tests,
        "retry_count": state["retry_count"] + 1  # Increment retry counter
    }


print("\n[Tracing draft node]")

draft_initial_state = {
    "requirement": "Password reset",
    "test_cases": [],  # Empty initially
    "feedback": "",
    "retry_count": 0
}

print(f"\n1. Initial State:")
print(f"   test_cases: {draft_initial_state['test_cases']}")
print(f"   retry_count: {draft_initial_state['retry_count']}")

draft_result = draft_tests_node(draft_initial_state)

print(f"\n2. Node returns (partial update):")
print(f"   test_cases: {draft_result['test_cases']}")
print(f"   retry_count: {draft_result['retry_count']}")

print(f"\n3. After LangGraph merges the update:")
print(f"   test_cases: {len(draft_result['test_cases'])} cases generated")
print(f"   retry_count: {draft_result['retry_count']} (incremented)")

# Wait for user to continue
input("\n👉 Press ENTER to learn about REDUCERS (the key primitive!)...")
print()


# ============================================================================
# THE OVERWRITE TRAP: Why We Need Reducers
# ============================================================================
print("\n" + "="*70)
print("THE OVERWRITE TRAP: Nodes OVERWRITE by Default")
print("="*70)

print("\nScenario: Building a chat history")
print("- We want to APPEND new messages to the conversation")
print("- But by default, returning a value OVERWRITES it!")

print("\n[Example of the Problem]")

class BadChatState(TypedDict):
    messages: list[str]  # NO REDUCER - this will overwrite!

print("\nWithout a reducer:")
print("  Before: messages = ['User: Hello', 'Bot: Hi there']")
print("  Node returns: {'messages': ['Bot: How can I help?']}")
print("  After: messages = ['Bot: How can I help?']  <-- USER MESSAGE LOST!")
print("\n  ❌ This is BAD! We lost the entire conversation!")


# ============================================================================
# PRIMITIVE 3: REDUCERS - Controlling How State Merges
# ============================================================================
print("\n" + "="*70)
print("PRIMITIVE 3: REDUCERS - Control How State Merges")
print("="*70)

print("\nWhat is a Reducer?")
print("- A function that controls how a returned value merges into State")
print("- By default: returned value REPLACES the old value")
print("- With a reducer: returned value is COMBINED with the old value")
print("- Python's operator.add is a simple reducer that concatenates")

print("\n[Example: Using operator.add as a reducer]")

class GoodChatState(TypedDict):
    # Annotated[type, reducer_function] tells LangGraph how to merge
    messages: Annotated[list[str], operator.add]  # USE A REDUCER!

print("\nWith a reducer using operator.add:")
print("  Before: messages = ['User: Hello', 'Bot: Hi there']")
print("  Node returns: {'messages': ['Bot: How can I help?']}")
print("  After: messages = ['User: Hello', 'Bot: Hi there', 'Bot: How can I help?']")
print("  ✓ Both messages preserved! Conversation history intact!")

print("\n[How the reducer works step by step]")
print("  1. operator.add(old_value, new_value)")
print("  2. operator.add(['User: Hello', 'Bot: Hi'], ['Bot: How can I help?'])")
print("  3. Result: ['User: Hello', 'Bot: Hi', 'Bot: How can I help?']")

print("\n[Built-in LangGraph Reducer: add_messages]")
print("  LangGraph provides add_messages - a smart message reducer:")
print("  - Appends new messages")
print("  - Updates existing messages by ID if the ID matches")
print("  - Very useful for chat applications")

print("\n  You can use MessagesState (shorthand):")
print("  from langgraph.graph import MessagesState")
print("  # MessagesState is equivalent to:")

# Wait for user to continue
input("\n👉 Press ENTER to see how state flows through nodes...")
print()
print("  # class MessagesState(TypedDict):")
print("  #     messages: Annotated[list, add_messages]")


# ============================================================================
# How State Flows Through Nodes
# ============================================================================
print("\n" + "="*70)
print("How State Flows Through Nodes: A Complete Trace")
print("="*70)

print("\nLet's trace through a complete workflow:")
print("\n1. User provides input → START")
print("2. START → draft_tests_node")
print("3. draft_tests_node → validate_tests_node")
print("4. validate_tests_node → END")

print("\n[Simulating the workflow]")

# Define helper function FIRST (before using it)
def print_state(s):
    for key, value in s.items():
        if isinstance(value, list) and value:
            print(f"   {key}: {len(value)} items - {value[:1]}...")
        else:
            print(f"   {key}: {value}")

# Start with initial state
state = {
    "requirement": "Email verification",
    "test_cases": [],
    "feedback": "",
    "retry_count": 0
}

print(f"\n📋 INITIAL STATE (at START):")
print_state(state)

# Step 1: Draft tests
print(f"\n▶️  STEP 1: draft_tests_node")
draft_update = draft_tests_node(state)
print(f"\n   Node returns: {list(draft_update.keys())}")

# LangGraph merges the update
for key, value in draft_update.items():
    state[key] = value

print(f"\n📋 STATE AFTER DRAFT:")
print_state(state)

# Step 2: Validate tests
print(f"\n▶️  STEP 2: validate_tests_node")
validate_update = validate_tests_node(state)
print(f"\n   Node returns: {list(validate_update.keys())}")

# LangGraph merges the update
for key, value in validate_update.items():
    state[key] = value

print(f"\n📋 FINAL STATE (at END):")
print_state(state)


# ============================================================================
# Key Takeaways
# ============================================================================
print("\n" + "="*70)
print("KEY TAKEAWAYS: State, Nodes, Reducers")
print("="*70)

print("\n✓ STATE:")
print("  - Define as a TypedDict with all fields you need to track")
print("  - Every node receives and can update State")
print("  - Think of it as the 'memory' of your graph")

print("\n✓ NODES:")
print("  - Python functions: (state: State) -> dict")
print("  - Return ONLY the fields you're updating")
print("  - LangGraph automatically merges your return value")

# Wait for user to continue
input("\n👉 Press ENTER to see the final takeaway...")
print()

print("\n✓ REDUCERS:")
print("  - Control how returned values merge with State")
print("  - Default: overwrite (dangerous for lists!)")
print("  - Use Annotated[type, operator.add] to append")
print("  - Use add_messages for chat histories")

print("\n✓ RULE OF THUMB:")
print("  - Never return a field unless you want to change it")
print("  - Always use a reducer for fields you want to append to")
print("  - Messages? Use add_messages reducer")
print("  - Lists? Use operator.add reducer")

# Wait for user to continue
input("\n👉 Press ENTER to continue to Demo 3...")
print()

print("\n" + "="*70)
print("\n✓ Ready for Demo 3: Building Your First Real LangGraph!")
print("  (See: 03_first_langgraph_simple.py)")
print("\n" + "="*70)
