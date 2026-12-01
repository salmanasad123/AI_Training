"""
Day 1 Demo 1: Basic Linear Chain (LCEL vs LangGraph Introduction)
=================================================================

This file demonstrates the LIMITATION of LCEL (LangChain Expression Language) 
when we need to loop back and retry.

Learning Objectives:
- Understand why LCEL pipelines are "one-way" (Directed Acyclic Graphs)
- See the problem when validation fails
- Learn why LangGraph solves this problem

Key Concepts:
- LCEL chains flow forward only (no loops)
- When something fails, you have to handle retries outside the chain
- This creates messy code and scattered state
"""

# Step 1: Import the libraries we need
# These are the same libraries from LangChain that you already know!
print("\n" + "="*70)
print("Demo 1: Why We Need LangGraph - Understanding LCEL Limitations")
print("="*70)

from typing import TypedDict, List

print("\n[Step 1] Loading libraries...")
print("         - For this demo, we'll use Ollama with gemma4:latest model")
print("         - No API keys needed!")

# Wait for user to continue
input("\n👉 Press ENTER to continue...")
print()

# Simple mock LLM function to simulate what would call an LLM
# In a real scenario, this would call: ChatOllama(model="gemma4:latest")
def mock_llm_generate_tests(requirement: str) -> str:
    """
    Simulates calling an LLM to generate test cases.
    
    In production, you'd call:
        from langchain_ollama import ChatOllama
        model = ChatOllama(model="gemma4:latest")
        response = model.invoke(requirement)
    
    For this demo, we return mock test cases.
    """
    test_cases = [
        f"Test Case 1: Verify that {requirement} works correctly",
        f"Test Case 2: Verify that {requirement} handles edge cases"
    ]
    
    # In a real scenario, we'd get these from the LLM
    return "\n".join(test_cases)


def mock_llm_validate_tests(tests: str, requirement: str) -> dict:
    """
    Simulates calling an LLM to validate test cases.
    
    Returns a dictionary with:
    - is_valid: boolean indicating if tests are good
    - feedback: string explaining what's wrong (if invalid)
    
    Good test suites should cover:
    1. Positive cases (happy path)
    2. Negative cases (error handling)
    3. Edge cases
    """
    # Let's check if the tests cover negative cases
    if "negative" in tests.lower() or "error" in tests.lower() or "invalid" in tests.lower():
        return {
            "is_valid": True,
            "feedback": "PASS - Tests cover positive, negative, and edge cases!"
        }
    else:
        return {
            "is_valid": False,
            "feedback": "FAIL - Add test cases for negative scenarios and error handling"
        }


# ============================================================================
# THE LCEL LIMITATION: One-Way Pipeline
# ============================================================================
print("\n" + "-"*70)
print("Problem 1: LCEL Pipelines Are One-Way (DAGs)")
print("-"*70)

print("\nLCEL Pipeline Flow:")
print("  [ Draft Tests ] ---> [ Validate Tests ] ---> [ Output ]")
print("        |                      |")
print("        └──────────────────────┘")
print("        Problem: Can't loop back easily!")

# Wait for user to continue
input("\n👉 Press ENTER to continue...")
print()

# Simulating what LCEL does (without LangGraph)
print("\n[Demonstrating LCEL Limitation]")

requirement = "User Login with Email and Password"
print(f"\nRequirement: {requirement}")

# Step 1: Draft tests
print("\n--- STEP 1: Draft Tests ---")
draft_tests = mock_llm_generate_tests(requirement)
print("Generated tests:")
print(draft_tests)

# Step 2: Validate tests
print("\n--- STEP 2: Validate Tests ---")
validation_result = mock_llm_validate_tests(draft_tests, requirement)
print(f"Validation Result: {validation_result}")

# Step 3: What if validation FAILS?
# With LCEL alone, we can't easily go back to Step 1
print("\n--- THE PROBLEM ---")
if not validation_result["is_valid"]:
    print("❌ Validation failed!")
    print(f"❌ Feedback: {validation_result['feedback']}")
    print("\n❌ With LCEL alone, we now have to:")
    print("   1. Write a 'while loop' OUTSIDE the chain")
    print("   2. Manually manage retry state")
    print("   3. Call the chain multiple times")
    print("   4. Keep track of all history ourselves")
    print("\nThis is MESSY and ERROR-PRONE!")

# Wait for user to continue
input("\n👉 Press ENTER to see why this is problematic...")
print()

# ============================================================================
# Manual Retry Loop (The Old LCEL Way)
# ============================================================================
print("\n" + "-"*70)
print("Problem 2: Manual Retry Loops Create Messy Code")
print("-"*70)

print("\n[Manually implementing retry loop without LangGraph]")

# Here's what developers used to do BEFORE LangGraph
max_retries = 3
retry_count = 0
current_tests = draft_tests
all_history = []  # We have to manually track history!

print(f"\nStarting retry loop (max {max_retries} attempts)...")

while retry_count < max_retries:
    print(f"\n>>> Retry Attempt #{retry_count + 1}")
    
    # Validate current tests
    validation = mock_llm_validate_tests(current_tests, requirement)
    print(f"    Validation: {validation['feedback']}")
    
    # Manually append to history
    all_history.append({
        "step": f"validation_{retry_count}",
        "result": validation['feedback']
    })
    
    if validation['is_valid']:
        print(f"✓ Validation PASSED after {retry_count + 1} attempt(s)!")
        break
    else:
        # Need to generate new tests
        print(f"    Feedback: {validation['feedback']}")
        print(f"    Re-generating tests...")
        
        # In reality, we'd pass the feedback to the LLM
        # For this demo, we just add a note
        current_tests += "\nTest Case 3: Verify error handling for invalid password"
        retry_count += 1

if retry_count >= max_retries:
    print(f"✗ Failed after {max_retries} attempts. Giving up.")

print("\n--- WHY THIS IS PROBLEMATIC ---")
print("1. Retry logic is scattered across the application")
print("2. State (history, retry_count) is scattered across variables")
print("3. Hard to test because the control flow is hidden in business logic")
print("4. Hard to change retry behavior without rewriting code")
print("5. Easy to introduce bugs (off-by-one errors, forgotten state)")

# Wait for user to continue
input("\n👉 Press ENTER to continue to the final problem...")
print()


# ============================================================================
# The State Problem: Where Does Our Data Live?
# ============================================================================
print("\n" + "-"*70)
print("Problem 3: State Gets Scattered Everywhere")
print("-"*70)

print("\n[Imagine a real application with multiple concerns]")
print("\nIn a real QA workflow, we need to track:")
print("  - requirement (the input)")
print("  - draft_tests (what we generated)")
print("  - validation_feedback (what failed)")
print("  - retry_count (how many times we tried)")
print("  - approved_by_qa (did a human review it?)")
print("  - test_artifacts (links to files, screenshots, etc.)")
print("\nWithout LangGraph, we'd have to:")
print("  - Pass these as function parameters")
print("  - Store in class attributes")
print("  - Put in a database prematurely")
print("  - Write lots of 'glue code' to coordinate state")
print("\nResult: State is SPREAD ACROSS YOUR CODE")


# ============================================================================
# Key Insight: Why LangGraph Exists
# ============================================================================
print("\n" + "="*70)
print("WHY LANGGRAPH EXISTS")
print("="*70)

print("\n✓ LangGraph solves ALL three problems:")
print("\n1. EXPLICIT CYCLES")
print("   - Conditional edges let you loop back deterministically")
print("   - Or based on what the LLM decides")
print("   - No weird retry logic hidden in business code")

print("\n2. CENTRALIZED STATE")
print("   - All state lives in ONE shared dictionary/TypedDict")
print("   - Every node reads from and writes to the same place")
print("   - Like a 'shared whiteboard' for all your workers")

print("\n3. CLEAR CONTROL FLOW")
print("   - Graph edges are explicit: you can visualize them")
print("   - Conditional routing is a first-class concept")
print("   - Easy to understand and modify")

# Wait for user to continue
input("\n👉 Press ENTER to see the solution in Demo 2...")
print()

print("\n" + "="*70)
print("\n✓ Ready for Demo 2: Building Your First LangGraph!")
print("  (See: 02_first_langgraph_state.py)")
print("\n" + "="*70)
