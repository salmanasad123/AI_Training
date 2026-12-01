"""
========================================================================
PROGRAM 14: Building Agents - Autonomous Tool-Calling Loops
========================================================================

CONCEPT: An Agent is an autonomous loop that:
1. Reasons about a task
2. Decides which tool to call
3. Executes the tool
4. Reads the result
5. Decides if it needs more tools or has the answer
6. Repeats until the task is complete

THE AGENT LOOP (ReAct Pattern - Reason + Act):
Turn 1:
  Agent: "I need to check ticket QA-101"
  Action: Call check_ticket_status
  Observation: "In Progress"

Turn 2:
  Agent: "The ticket is in progress. Let me get test coverage"
  Action: Call calculate_test_coverage  
  Observation: "80% coverage"

Turn 3:
  Agent: "I have enough info to answer"
  Final Answer: "Ticket QA-101 is In Progress with 80% test coverage"

KEY DIFFERENCE FROM TOOL CALLING:
- Tool calling: LLM decides to call tool, app executes once
- Agent: Loop continues until task complete
- Tool calling: One step
- Agent: Multi-step reasoning and execution

COMPONENTS NEEDED FOR AN AGENT:
1. Tools (what the agent can do)
2. Model (how it reasons)
3. Prompt (how to guide reasoning)
4. Executor (the loop that runs tool calls)

This is the foundation for autonomous AI systems!
========================================================================
"""

from langchain_core.tools import tool
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage, BaseMessage
from langchain_ollama import OllamaLLM
from typing import List, Union
import json

print("\n" + "="*70)
print("DEMO 14: Building Agents - Autonomous Tool-Calling Loops")
print("="*70)

# ========================================================================
# STEP 1: Define Tools (Same as Demo 13)
# ========================================================================
print("\n📋 STEP 1: Defining Agent Tools")
print("-" * 70)

@tool
def check_ticket_status(ticket_id: str) -> str:
    """
    Fetches the current status of a Jira ticket.
    Use when user asks about ticket status or progress.
    """
    mock_db = {
        "QA-101": "In Progress - Code review in progress",
        "QA-205": "Done - Merged to main",
        "QA-310": "To Do - Scheduled for next sprint",
        "BUG-45": "In Review - Waiting for approval",
    }
    return mock_db.get(ticket_id, "Ticket not found")

@tool
def calculate_test_coverage(lines_tested: int, total_lines: int) -> str:
    """
    Calculates the test coverage percentage.
    Use when calculating code coverage metrics.
    """
    if total_lines == 0:
        return "0% coverage (no code to test)"
    coverage = (lines_tested / total_lines) * 100
    return f"{coverage:.1f}% coverage ({lines_tested}/{total_lines} lines tested)"

@tool
def get_test_recommendations(coverage_percentage: float) -> str:
    """
    Provides testing recommendations based on code coverage.
    Use when user needs guidance on improving test coverage.
    """
    if coverage_percentage < 50:
        return "Coverage is low. Priority: Test critical business logic and edge cases first."
    elif coverage_percentage < 80:
        return "Coverage is moderate. Recommended: Add tests for edge cases and error handling."
    elif coverage_percentage < 95:
        return "Coverage is good. Recommended: Focus on complex algorithms and integration tests."
    else:
        return "Coverage is excellent. Recommended: Consider mutation testing for edge cases."

tools = [check_ticket_status, calculate_test_coverage, get_test_recommendations]

print(f"✓ Created toolkit with {len(tools)} tools")
for tool_obj in tools:
    print(f"  - {tool_obj.name}")

# ========================================================================
# STEP 2: Create the Model
# ========================================================================
print("\n📌 STEP 2: Creating the Model")
print("-" * 70)

model = OllamaLLM(
    model="neural-chat",
    base_url="http://localhost:11434",
    temperature=0.7,
)

# Bind tools to model
model_with_tools = model.bind_tools(tools)
print("✓ Created model with tools bound")

# ========================================================================
# STEP 3: Create Agent Prompt
# ========================================================================
print("\n📌 STEP 3: Creating Agent Prompt Template")
print("-" * 70)

print("""
Agent prompt structure:
1. System: Instructions for how to behave as an agent
2. History: Previous messages (for multi-turn reasoning)
3. Scratchpad: Where tool calls and results appear
4. User: Current task/question
""")

agent_prompt = ChatPromptTemplate.from_messages([
    ("system", """You are a helpful QA engineering assistant.
You have access to tools to check ticket status, calculate test coverage, and get testing recommendations.

When answering questions:
1. Use available tools to gather information
2. Think step-by-step about what information is needed
3. Call tools when you need data
4. Use tool results to form your answer

Always be helpful and thorough."""),
    
    MessagesPlaceholder(variable_name="agent_scratchpad"),
    
    ("user", "{input}"),
])

print("✓ Agent prompt created with structure:")
print("  - System message: Role and instructions")
print("  - MessagesPlaceholder: Tool calls and results")
print("  - User message: Current task")

# ========================================================================
# STEP 4: Understanding the Agent Loop
# ========================================================================
print("\n📌 STEP 4: The Agent Loop (Manual Implementation)")
print("-" * 70)

print("""
The agent loop flow:

STEP 1: Format prompt with history + user input
STEP 2: Call model → get response
  - If response has tool calls → STEP 3
  - If response has final answer → STEP 6

STEP 3: Execute tool calls
  - Parse tool call: name and args
  - Execute tool: call Python function
  - Collect results

STEP 4: Add results to history
  - Add tool call to history
  - Add tool result to history
  - Continue to STEP 2

STEP 5: Check if done
  - If model says "final answer" → STEP 6
  - Otherwise → STEP 2 (ask model again)

STEP 6: Return final answer
  - Extract text response from model
  - Return to user
""")

# ========================================================================
# STEP 5: Manual Agent Loop Implementation
# ========================================================================
print("\n📌 STEP 5: Implementing Agent Loop Manually")
print("-" * 70)

print("Building a simple agent loop...\n")

def execute_tool(tool_name: str, tool_args: dict) -> str:
    """Execute a tool and return its result."""
    for tool_obj in tools:
        if tool_obj.name == tool_name:
            return tool_obj.invoke(tool_args)
    return f"Tool {tool_name} not found"

def run_agent_loop(user_input: str, max_iterations: int = 5):
    """
    Manual agent loop implementation.
    Shows exactly what happens under the hood.
    """
    print(f"🤖 Starting agent with input: '{user_input}'")
    print("=" * 70)
    
    # Initialize history
    agent_history: List[BaseMessage] = []
    iteration = 0
    
    while iteration < max_iterations:
        iteration += 1
        print(f"\n📍 Iteration {iteration}")
        print("-" * 50)
        
        # STEP 1: Format prompt
        prompt_input = {
            "agent_scratchpad": agent_history,
            "input": user_input,
        }
        
        # STEP 2: Call model
        print("Calling model...")
        response = (agent_prompt | model_with_tools).invoke(prompt_input)
        
        print(f"Model response type: {type(response).__name__}")
        
        # Check if model wants to call tools
        if hasattr(response, 'tool_calls') and response.tool_calls:
            # STEP 3: Execute tool calls
            print(f"Model wants to call {len(response.tool_calls)} tool(s)")
            
            # Add model's reasoning to history
            agent_history.append(AIMessage(content=response.content or ""))
            
            # Execute each tool call
            for tool_call in response.tool_calls:
                tool_name = tool_call['name']
                tool_args = tool_call['args']
                tool_id = tool_call.get('id', 'unknown')
                
                print(f"\n  Calling: {tool_name}({tool_args})")
                
                # Execute the tool
                result = execute_tool(tool_name, tool_args)
                print(f"  Result: {result}")
                
                # STEP 4: Add result to history
                agent_history.append(ToolMessage(
                    content=result,
                    tool_call_id=tool_id,
                    name=tool_name,
                ))
        else:
            # Model has final answer
            print("Model provided final answer")
            if hasattr(response, 'content'):
                final_answer = response.content
                print(f"\n✅ FINAL ANSWER:\n{final_answer}")
            else:
                final_answer = str(response)
                print(f"\n✅ FINAL ANSWER:\n{final_answer}")
            
            return final_answer
    
    print(f"\n⚠️ Max iterations ({max_iterations}) reached")
    return "Agent loop limit exceeded"

# ========================================================================
# STEP 6: Test the Agent
# ========================================================================
print("\n📌 STEP 6: Testing the Agent Loop")
print("-" * 70)

# Test case 1: Simple question
print("\n🧪 Test 1: Check ticket status")
print("=" * 70)
run_agent_loop("What is the status of ticket QA-101?")

# Test case 2: Multi-step reasoning
print("\n\n🧪 Test 2: Multi-step task")
print("=" * 70)
run_agent_loop("Can you check ticket QA-205 status and then tell me if 450 out of 500 lines of code is good coverage?")

# ========================================================================
# STEP 7: Why Agents Are Powerful
# ========================================================================
print("\n💡 STEP 7: Why Agents Are Powerful")
print("-" * 70)

power_explanation = """
AGENT CAPABILITIES:

1. AUTONOMOUS REASONING:
   - Model decides what to do next
   - Can handle multi-step tasks
   - Adapts to new information
   - Breaks complex problems into steps

2. TOOL COMPOSITION:
   - Use multiple tools in one task
   - Each tool output informs next choice
   - Combine data from multiple sources
   - Solve complex problems

3. ERROR RECOVERY:
   - If tool fails, model can try alternative
   - Can request clarification
   - Self-correcting behavior

4. SCALABILITY:
   - Add new tools → agent automatically learns to use them
   - No code changes needed
   - Type hints and docstrings are the interface

5. PRODUCTION READINESS:
   - Repeatable, deterministic execution
   - Traceable decision-making (can see tool calls)
   - Auditable (tool calls are logged)
   - Reliable (error handling built-in)

REAL-WORLD AGENT APPLICATIONS:

CUSTOMER SUPPORT:
✓ Agent: Look up customer account
✓ Check order status
✓ Retrieve invoice
✓ Update ticket
✓ Escalate to human if needed

RESEARCH ASSISTANT:
✓ Agent: Search database for papers
✓ Summarize findings
✓ Check citations
✓ Compare methodologies
✓ Generate bibliography

DEVOPS AUTOMATION:
✓ Agent: Check server status
✓ Query logs for errors
✓ Scale services if needed
✓ Run diagnostics
✓ Trigger alerts

DATA ANALYSIS:
✓ Agent: Query database
✓ Calculate statistics
✓ Create visualizations
✓ Run comparisons
✓ Generate report

INVESTMENT RESEARCH:
✓ Agent: Get stock prices
✓ Retrieve company info
✓ Analyze financial data
✓ Compare competitors
✓ Generate recommendation
"""

print(power_explanation)

# ========================================================================
# STEP 8: Agent Loop Diagram
# ========================================================================
print("\n📚 STEP 8: Agent Loop Diagram")
print("-" * 70)

diagram = """
AGENT EXECUTION FLOW:

                    ┌─────────────────┐
                    │   START         │
                    │   (User Input)  │
                    └────────┬────────┘
                             │
                             ▼
                    ┌─────────────────┐
                    │  Format Prompt  │
                    │  + History      │
                    └────────┬────────┘
                             │
                             ▼
                    ┌─────────────────┐
                    │  Call Model     │
                    │  with Tools     │
                    └────────┬────────┘
                             │
                ┌────────────┴────────────┐
                │                         │
                ▼                         ▼
        ┌──────────────┐        ┌──────────────┐
        │ Tool Calls?  │        │ Final Answer │
        │   YES        │        │    YES       │
        └──────┬───────┘        └──────┬───────┘
               │                       │
               ▼                       ▼
        ┌──────────────┐        ┌──────────────┐
        │ Execute      │        │   Return     │
        │ Tool(s)      │        │   Answer     │
        └──────┬───────┘        └──────┬───────┘
               │                       │
               ▼                       ▼
        ┌──────────────┐        ┌──────────────┐
        │ Add Results  │        │   END        │
        │ to History   │        │              │
        └──────┬───────┘        └──────────────┘
               │
               └──────────────────────┘
                    (Loop back)
"""

print(diagram)

# ========================================================================
# STEP 9: When to Use Agents
# ========================================================================
print("\n🎯 STEP 9: When to Use Agents vs Simple Tools")
print("-" * 70)

decision_guide = """
USE AGENTS WHEN:
✅ Task requires multiple steps
✅ Each step depends on previous results
✅ Need autonomous decision-making
✅ User gives open-ended requests
✅ Solution isn't predefined
✅ Building general-purpose assistant

EXAMPLE: "Analyze our test coverage and recommend improvements"
Agent would:
1. Query current coverage metrics
2. Analyze results
3. Check best practices
4. Generate recommendations
5. Return full report

USE SIMPLE TOOL CALLING WHEN:
✅ Single tool call needed
✅ User explicitly asks for one action
✅ Sequential tools with predetermined steps
✅ Fast response time critical

EXAMPLE: "What is the status of ticket QA-101?"
Just call check_ticket_status once, return result.

USE NEITHER (JUST TEXT) WHEN:
✅ General knowledge question
✅ No external data needed
✅ User just wants explanation

EXAMPLE: "What is test automation?"
LLM provides answer from training data.
"""

print(decision_guide)

print("\n" + "="*70)
print("✅ DEMO COMPLETE: Agent Loop Mastered!")
print("="*70)
print("""
KEY TAKEAWAYS:
1. Agent = Loop that reasons, acts, and iterates
2. Model decides which tools to use
3. Tools are executed, results fed back to model
4. Loop continues until task complete
5. Powerful for multi-step autonomous tasks
6. Each tool call is traceable and auditable
7. Easy to add new tools without code changes
8. Foundation for sophisticated AI systems

NEXT: Putting it all together - advanced agent patterns!
""")
