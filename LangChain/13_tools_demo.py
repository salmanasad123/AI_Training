"""
========================================================================
PROGRAM 13: Tools and Tool Calling - Giving LLMs the Ability to Act
========================================================================

CONCEPT: LLMs are locked in a box with training data from the past.
Tools give them "hands" to interact with the external world - APIs,
databases, calculators, search engines, and custom functions.

WHAT ARE TOOLS?
- Functions that the LLM can decide to call
- Defined with type hints and docstrings (this IS the prompt!)
- Called by the application, not by the model directly
- Return results that the LLM uses to reason

THE TOOL CALLING FLOW:
1. We define tools with @tool decorator
2. Bind them to the model with model.bind_tools()
3. Model decides when to call a tool (outputs tool call request)
4. Application parses and executes the tool
5. Application returns result to model
6. Model continues reasoning with tool output

BEFORE TOOLS:
- Model: "I think ticket QA-101 is probably in progress"
- Application: Guess? Not reliable for production!

AFTER TOOLS:
- Model: "Let me call check_ticket_status for QA-101"
- Application: Calls function, gets "In Progress"
- Model: "Ticket QA-101 is In Progress. Here's what to do next..."

TOOL DESIGN PRINCIPLES:
1. Clear, descriptive names
2. Thorough docstrings (this is the LLM's prompt!)
3. Type hints (required - LLM needs to know parameter types)
4. Single responsibility (do one thing well)
5. Fast execution (model waits for result)
========================================================================
"""

from langchain_core.tools import tool
from langchain_ollama import ChatOllama
from inspect import signature
from typing import List, Dict

print("\n" + "="*70)
print("DEMO 13: Tools and Tool Calling")
print("="*70)

# ========================================================================
# PART 1: Defining Tools with @tool Decorator
# ========================================================================
print("\n📌 PART 1: Defining Custom Tools")
print("-" * 70)

print("""
The @tool decorator converts a Python function into an LLM tool.
The function signature and docstring are CRITICAL:
- Type hints: Tell LLM what parameters to provide
- Docstring: Tells LLM when and how to use the tool
- Return type: Documents the function's output for developers

@tool is applied to any Python function.
LLM will understand the tool based on:
1. Function name (what the tool is called)
2. Parameter names and types
3. Docstring (description and usage)
""")

# TOOL 1: Check ticket status
@tool
def check_ticket_status(ticket_id: str) -> str:
    """
    Fetches the current status of a Jira ticket.
    
    Use this tool when:
    - User asks about a specific ticket status
    - You need to know if a bug is fixed or still open
    - Checking progress on a task
    
    Args:
        ticket_id: The ticket ID, e.g., "QA-101", "BUG-205"
    
    Returns:
        Current status of the ticket
    """
    # In real app, this would call Jira API
    mock_db = {
        "QA-101": "In Progress",
        "QA-205": "Done",
        "QA-310": "To Do",
        "BUG-45": "In Review",
    }
    return mock_db.get(ticket_id, "Ticket not found")

print("✓ Tool defined: check_ticket_status")
print(f"  - Takes parameter: ticket_id (str)")
print(f"  - Returns: status string")

# TOOL 2: Calculate test coverage
@tool
def calculate_test_coverage(lines_tested: int, total_lines: int) -> float:
    """
    Calculates the test coverage percentage.
    
    Use this tool when:
    - User asks what percentage of code is tested
    - Calculating coverage from code metrics
    - Comparing coverage across versions
    
    Args:
        lines_tested: Number of lines covered by tests
        total_lines: Total lines of code
    
    Returns:
        Coverage percentage (0-100)
    """
    if total_lines == 0:
        return 0.0
    return round((lines_tested / total_lines) * 100, 2)

print("✓ Tool defined: calculate_test_coverage")
print(f"  - Takes parameters: lines_tested, total_lines (int)")
print(f"  - Returns: coverage percentage (float)")

# TOOL 3: Get test recommendations
@tool
def get_test_recommendations(coverage_percentage: float) -> str:
    """
    Provides testing recommendations based on code coverage.
    
    Use this tool when:
    - User needs guidance on testing strategy
    - Determining if coverage is acceptable
    - Planning additional tests
    
    Args:
        coverage_percentage: Current code coverage percentage (0-100)
    
    Returns:
        Recommendation for testing
    """
    if coverage_percentage < 50:
        return "Coverage is low. Focus on critical paths first."
    elif coverage_percentage < 80:
        return "Coverage is moderate. Add tests for edge cases."
    else:
        return "Coverage is good. Consider testing error scenarios."

print("✓ Tool defined: get_test_recommendations")
print(f"  - Takes parameter: coverage_percentage (float)")
print(f"  - Returns: recommendation string")

# ========================================================================
# PART 2: Creating a Tool List
# ========================================================================
print("\n📌 PART 2: Organizing Tools into a Toolkit")
print("-" * 70)

print("""
Group related tools together:
- Tools are passed as a list to the model
- Model decides which tool to use for each step
- Each tool call is explicit and traceable
""")

# Create tool collection
tools = [
    check_ticket_status,
    calculate_test_coverage,
    get_test_recommendations,
]

print(f"✅ Created toolkit with {len(tools)} tools:")
for i, tool_obj in enumerate(tools, 1):
    print(f"  {i}. {tool_obj.name}: {tool_obj.description[:60]}...")

# ========================================================================
# PART 3: Understanding Tool Structure
# ========================================================================
print("\n📌 PART 3: Tool Metadata")
print("-" * 70)

print("Tool metadata and the function's return annotation:")
for tool_obj in tools[:1]:  # Show details for first tool
    print(f"\nTool: {tool_obj.name}")
    print(f"Description: {tool_obj.description}")
    print(f"Args schema: {tool_obj.args}")
    print(f"Return annotation: {signature(tool_obj.func).return_annotation}")

# ========================================================================
# PART 4: Invoking Tools Directly
# ========================================================================
print("\n📌 PART 4: Direct Tool Invocation")
print("-" * 70)

print("""
Tools can be invoked directly (without model):
- Useful for testing tools before using with model
- Verify tool works as expected
- Debug tool issues
""")

print("\n✓ Testing tools directly...")

# Test tool 1
print("\nTest 1: check_ticket_status('QA-101')")
result = check_ticket_status.invoke({"ticket_id": "QA-101"})
print(f"  Result: {result}")

# Test tool 2
print("\nTest 2: calculate_test_coverage(lines_tested=400, total_lines=500)")
result = calculate_test_coverage.invoke({"lines_tested": 400, "total_lines": 500})
print(f"  Result: {result}% coverage")

# Test tool 3
print("\nTest 3: get_test_recommendations(coverage_percentage=75)")
result = get_test_recommendations.invoke({"coverage_percentage": 75})
print(f"  Result: {result}")

print("\n✅ All tools working correctly!")

# ========================================================================
# PART 5: Binding Tools to the Model
# ========================================================================
print("\n📌 PART 5: Binding Tools to the Model")
print("-" * 70)

print("""
The .bind_tools() method tells the model:
"Here are tools you can use. When appropriate, tell me to call them."

The model's response will include tool_calls instead of regular text
when it wants to use a tool.
""")

model = ChatOllama(
    model="gemma4:latest",
    base_url="http://localhost:11434",
)

print("\n✓ Creating model with bound tools...")
model_with_tools = model.bind_tools(tools)
print("✅ Model now knows about all available tools")

# ========================================================================
# PART 6: Model Decision-Making with Tools
# ========================================================================
print("\n📌 PART 6: Model Deciding When to Use Tools")
print("-" * 70)

print("""
When you ask the model a question:

1. NORMAL QUESTION (doesn't need tools):
   Q: "What is machine learning?"
   A: Text response (no tool calls)

2. TOOL-REQUIRING QUESTION (needs tools):
   Q: "What is the status of ticket QA-101?"
   A: Tool call request + status text

The model decides based on the question type.
""")

# Example 1: Question without tools
print("\nExample 1: General knowledge question")
print("-" * 50)
q1 = "What is test-driven development?"
print(f"Question: {q1}")
response1 = model_with_tools.invoke(q1)
print(f"Response type: {type(response1).__name__}")
print(f"Has tool_calls: {hasattr(response1, 'tool_calls') and response1.tool_calls}")

if hasattr(response1, 'content'):
    print(f"Text response: {str(response1.content)[:200]}...")

# Example 2: Question requiring tools
print("\nExample 2: Question that needs tool")
print("-" * 50)
q2 = "What is the status of ticket QA-101?"
print(f"Question: {q2}")
response2 = model_with_tools.invoke(q2)

print(f"Response type: {type(response2).__name__}")
if hasattr(response2, 'tool_calls'):
    print(f"Tool calls: {response2.tool_calls}")
if hasattr(response2, 'content'):
    print(f"Text: {response2.content}")

# ========================================================================
# PART 7: Tool Calling Mechanics
# ========================================================================
print("\n📌 PART 7: Understanding Tool Call Structure")
print("-" * 70)

print("""
When model decides to call a tool, it returns a ToolCall object with:

{
  'name': 'function_name',
  'args': {'param1': value1, 'param2': value2},
  'id': 'unique_identifier'
}

Example:
  'name': 'check_ticket_status'
  'args': {'ticket_id': 'QA-101'}
  'id': 'call_abc123'

This tells the application:
"Call check_ticket_status with ticket_id='QA-101'"
""")

# Demonstrate with a question likely to trigger tool call
print("\n✓ Demonstrating tool call structure...")
print("Question: I need the test coverage for 320 lines tested out of 400 total")
print("-" * 50)

try:
    response = model_with_tools.invoke(
        "I need the test coverage for 320 lines tested out of 400 total"
    )
    if hasattr(response, 'tool_calls') and response.tool_calls:
        print("Tool call detected:")
        for call in response.tool_calls:
            print(f"  Tool: {call.get('name')}")
            print(f"  Arguments: {call.get('args')}")
            print(f"  ID: {call.get('id')}")
except Exception as e:
    print(f"Note: {e}")
    print("(Tool calling may not work with all Ollama models)")

# ========================================================================
# PART 8: Why Tools Matter
# ========================================================================
print("\n💡 PART 8: Real-World Tool Applications")
print("-" * 70)

applications = """
REAL-WORLD TOOL USE CASES:

INFORMATION RETRIEVAL:
✓ Database queries: SELECT * FROM users WHERE id = ?
✓ API calls: Get weather, stock prices, news
✓ File reading: Load documents, configurations
✓ Web search: Find current information

BUSINESS OPERATIONS:
✓ Ticket management: Check/update Jira tickets
✓ Billing: Check customer accounts
✓ CRM: Look up customer info
✓ Calendar: Schedule meetings

CALCULATIONS & ANALYSIS:
✓ Math: Calculate statistics, conversions
✓ Code analysis: Check complexity, test coverage
✓ Financial: Compute interest, taxes
✓ Scientific: Perform calculations

ACTIONS & SIDE EFFECTS:
✓ Send email: Compose and send messages
✓ Create tickets: File bugs, feature requests
✓ Update databases: Create/modify records
✓ Execute workflows: Trigger processes

DATA TRANSFORMATION:
✓ Parse documents: Extract information
✓ Format output: Convert between formats
✓ Validate data: Check schemas
✓ Translate: Convert between languages

THE POWER:
- LLM provides reasoning
- Tools provide capability
- Combined: Intelligent automation
"""

print(applications)

# ========================================================================
# PART 9: Tool Design Best Practices
# ========================================================================
print("\n📌 PART 9: Tool Design Best Practices")
print("-" * 70)

best_practices = """
TOOL DESIGN PRINCIPLES:

1. CLEAR NAMING:
   ✓ check_ticket_status (clear verb + noun)
   ✓ calculate_test_coverage (action + object)
   ✗ get_data (vague)
   ✗ do_stuff (not clear)

2. COMPREHENSIVE DOCSTRINGS:
   Include:
   - What the tool does
   - When to use it
   - Parameters explanation
   - Return value description
   - Example usage

3. TYPE HINTS:
   Use type hints to describe:
   - Parameter types (str, int, List[str])
   - Return type (str, bool, Dict, etc.) for developers
   
   def tool_name(param: str) -> str:
       # Parameter hints define the tool's input schema

4. SINGLE RESPONSIBILITY:
   Each tool should do ONE thing well
   ✓ check_ticket_status (just status)
   ✗ manage_jira (too broad - create/update/delete)

5. FAST EXECUTION:
   Model waits for tool results
   Keep tools fast (< 1 second if possible)
   For slow operations, return async status

6. CLEAR PARAMETERS:
   Make parameters self-explanatory
   ✓ ticket_id: str
   ✗ id: str (unclear what ID)

7. CONSISTENT RESPONSES:
   Always return same type of response
   ✓ Always return string status
   ✗ Sometimes string, sometimes dict

8. ERROR HANDLING:
   Return helpful error messages
   ✓ "Ticket not found"
   ✗ "Error" (not helpful)
"""

print(best_practices)

# ========================================================================
# PART 10: Tool Ecosystem
# ========================================================================
print("\n📌 PART 10: Building a Tool Ecosystem")
print("-" * 70)

print("""
Large systems use multiple tools organized by domain:

QA TOOLS:
- check_ticket_status
- get_test_results
- calculate_coverage
- run_regression_suite

DEVELOPER TOOLS:
- search_code_repository
- check_git_history
- get_build_status
- deploy_service

ADMIN TOOLS:
- check_server_status
- monitor_logs
- scale_service
- rollback_deployment

Each domain has related tools.
Model learns to chain them together.
Sophisticated reasoning emerges.
""")

print("\n" + "="*70)
print("✅ DEMO COMPLETE: Tools and Tool Calling Mastered!")
print("="*70)
print("""
KEY TAKEAWAYS:
1. @tool decorator converts functions to LLM tools
2. Type hints and docstrings are CRITICAL (LLM's prompt)
3. .bind_tools() tells model what tools are available
4. Model decides when to call tools based on input
5. Tool calls return structured requests to application
6. Application executes tools and returns results
7. Single responsibility principle: each tool does one thing
8. Tool ecosystem: related tools organized by domain

NEXT: Learn about Agents - autonomous tool-calling loops!
""")
