"""
Day 1 Demo 5: Building a Transparent ReAct Agent
=================================================

This file demonstrates how to build a simple QA agent using LangGraph.
Instead of using LangChain's AgentExecutor (black box), we'll build it
from scratch using LangGraph's primitives.

Learning Objectives:
- Understand the ReAct (Reasoning + Acting) loop
- Replace AgentExecutor with explicit LangGraph nodes
- Use MessagesState for chat history
- Understand tool binding and execution
- Create a transparent, debuggable agent

Key Concepts:
- MessagesState: built-in State with messages reducer
- agent node: calls LLM and appends response
- tools node: executes requested tools
- tools_condition: router that checks for tool_calls
- ToolNode: pre-built convenience for executing tools
"""

print("\n" + "="*70)
print("Demo 5: Building a Transparent ReAct Agent")
print("="*70)

from typing import Annotated, Literal

print("\n[Checking required imports]")

try:
    from langchain_core.tools import tool
    print("✓ langchain_core.tools imported")
except ImportError:
    print("✗ Please install: pip install langchain-core")

try:
    from langchain_ollama import ChatOllama
    print("✓ langchain_ollama imported (will use gemma4:latest)")
except ImportError:
    print("✗ Please install: pip install langchain-ollama")
    print("  Also ensure Ollama is running: ollama serve")

try:
    from langgraph.graph import StateGraph, MessagesState, START, END
    print("✓ langgraph imported")
except ImportError:
    print("✗ Please install: pip install langgraph")


# ============================================================================
# BACKGROUND: What is a ReAct Agent?
# ============================================================================
print("\n" + "="*70)
print("Background: What is a ReAct Agent?")
print("="*70)

print("""
ReAct = Reasoning + Acting

Concept: Instead of just calling an LLM, loop until solved
1. REASON: LLM decides what to do (or picks a tool)
2. ACT: Execute the tool and get results
3. OBSERVE: Get the tool output
4. REPEAT: Loop back if needed

Traditional LangChain:
  AgentExecutor → (black box) → result
  Problem: Can't see/modify the internal loop

LangGraph ReAct:
  agent node → tool check → tools node → agent node
  Problem: SOLVED! Full transparency!
""")

print("\nGraph Structure:")
print("""
            ┌────────────────────────────────┐
            │ ToolMessages appended to chat  │
            ▼                                │
  START → agent → has tool_calls? ───→ tools ──┘
            │
            └──→ no tool_calls → END
""")

# Wait for user to continue
input("\n👉 Press ENTER to see how to define tools...")
print()


# ============================================================================
# STEP 1: Define Tools (Same as LangChain)
# ============================================================================
print("\n" + "="*70)
print("STEP 1: Define Tools (@tool functions)")
print("="*70)

print("\nTools are just @tool decorated functions")
print("These are the EXACT SAME as LangChain Module 5!")

@tool
def check_ticket_status(ticket_id: str) -> str:
    """
    Fetches the current status of a Jira ticket.
    
    Args:
        ticket_id: The ticket ID (e.g., 'QA-101')
    
    Returns:
        The status of the ticket
    """
    # Mock database of tickets
    mock_db = {
        "QA-101": "🟢 In Progress",
        "QA-205": "🟢 Done (Ready for Review)",
        "QA-312": "🔴 Blocked (Waiting for Dev)",
        "QA-99": "🟡 On Hold"
    }
    
    status = mock_db.get(ticket_id, "❓ Ticket not found")
    return f"Ticket {ticket_id}: {status}"


@tool
def calculate_coverage(tested_lines: int, total_lines: int) -> float:
    """
    Calculates the test coverage percentage.
    
    Args:
        tested_lines: Number of lines tested
        total_lines: Total number of lines in the code
    
    Returns:
        Coverage percentage (0-100)
    """
    if total_lines == 0:
        return 0.0
    
    coverage = (tested_lines / total_lines) * 100
    return round(coverage, 2)


@tool
def get_test_results(test_id: str) -> str:
    """
    Retrieves test execution results.
    
    Args:
        test_id: The test identifier
    
    Returns:
        Test results summary
    """
    # Mock test results
    mock_results = {
        "login_test": "✅ PASSED (10/10 assertions passed, 150ms)",
        "payment_flow": "⚠️  PARTIAL (8/10 assertions passed, 1 failure)",
        "api_contract": "✅ PASSED (All endpoints validated)"
    }
    
    return mock_results.get(test_id, "❓ Test not found")


# Collect all tools into a list
tools = [
    check_ticket_status,
    calculate_coverage,
    get_test_results
]

print("\nTools defined:")
for t in tools:
    print(f"  • {t.name}: {t.description.split(chr(10))[0]}")

# Wait for user to continue
input("\n👉 Press ENTER to set up the LLM...")
print()


# ============================================================================
# STEP 2: Create LLM with Bound Tools
# ============================================================================
print("\n" + "="*70)
print("STEP 2: Create LLM with Bound Tools")
print("="*70)

print("\nSetting up Ollama LLM...")
print("  Model: gemma4:latest")
print("  Temperature: 0.3 (more deterministic)")
print("  Tools: check_ticket_status, calculate_coverage, get_test_results")

try:
    # In production, replace with:
    # from langchain_openai import ChatOpenAI
    # model = ChatOpenAI(model="gpt-4o-mini")
    
    # For this demo with Ollama:
    model = ChatOllama(
        model="gemma4:latest",
        temperature=0.3,  # Lower temperature for more consistent tool use
        base_url="http://localhost:11434"  # Default Ollama endpoint
    )
    
    # Bind the tools to the model
    # This tells the model: "You have access to these tools"
    model_with_tools = model.bind_tools(tools)
    
    print("✓ LLM created with tools bound")
    print("  The model can now use: check_ticket_status, calculate_coverage, get_test_results")
    
except Exception as e:
    print(f"⚠️  Warning: {e}")
    print("  Make sure Ollama is running: ollama serve")
    print("  And model is pulled: ollama pull gemma4:latest")
    
    # For demo purposes, we'll continue even if Ollama isn't available
    model_with_tools = None

# Wait for user to continue
input("\n👉 Press ENTER to learn about MessagesState...")
print()


# ============================================================================
# STEP 3: Use MessagesState
# ============================================================================
print("\n" + "="*70)
print("STEP 3: Use MessagesState for Chat History")
print("="*70)

print("\nWhat is MessagesState?")
print("  - Built-in State type optimized for chat/agent applications")
print("  - Has a 'messages' field with add_messages reducer built-in")
print("  - Perfect for agents that maintain conversation history")

print("\nMessagesState definition:")
print("""
class MessagesState(TypedDict):
    # Automatically appends new messages (doesn't overwrite!)
    messages: Annotated[list[BaseMessage], add_messages]
""")

print("\nWe can easily extend MessagesState:")

from langgraph.graph import MessagesState

class QAAgentState(MessagesState):
    """
    Extended MessagesState for a QA Agent.
    
    Inherits 'messages' field with add_messages reducer.
    We add custom fields:
    """
    ticket_id: str  # Which ticket we're working on
    test_coverage: float  # Current coverage percentage


print("✓ QAAgentState created with custom fields")
print("  - messages: list (inherited, with add_messages)")
print("  - ticket_id: str")
print("  - test_coverage: float")

# Wait for user to continue
input("\n👉 Press ENTER to see the agent node...")
print()


# ============================================================================
# STEP 4: Define Agent Node
# ============================================================================
print("\n" + "="*70)
print("STEP 4: Define the Agent Node")
print("="*70)

print("\nThe agent node does one thing:")
print("  1. Take current conversation history from state['messages']")
print("  2. Send to LLM")
print("  3. Append LLM response to messages")

def agent_node(state: QAAgentState) -> dict:
    """
    The agent node that makes decisions and calls the LLM.
    
    This is the REASONING step in ReAct.
    """
    
    print(f"\n[agent_node] Making decision...")
    print(f"  Messages in history: {len(state['messages'])}")
    
    # In production:
    # response = model_with_tools.invoke(state["messages"])
    
    # For this demo (if model unavailable):
    if model_with_tools is None:
        from langchain_core.messages import AIMessage
        # Mock response for demo
        mock_response = AIMessage(
            content="I'll help you check the ticket status and calculate coverage.",
            tool_calls=[
                {"id": "1", "name": "check_ticket_status", "args": {"ticket_id": "QA-101"}},
                {"id": "2", "name": "calculate_coverage", "args": {"tested_lines": 850, "total_lines": 1000}}
            ]
        )
        response = mock_response
        print(f"  Using mock response (Ollama not available)")
    else:
        # Send all messages to the LLM
        response = model_with_tools.invoke(state["messages"])
        print(f"  LLM response received")
    
    # Return with append behavior (messages has add_messages reducer)
    return {"messages": [response]}


# ============================================================================
# STEP 5: Define Tools Node
# ============================================================================
print("\n" + "="*70)
print("STEP 5: Define the Tools Node")
print("="*70)

print("\nThe tools node executes requested tools.")
print("LangGraph provides ToolNode which does this automatically!")

print("\nWhat ToolNode does:")
print("  1. Reads last AIMessage from messages")
print("  2. Looks at tool_calls in that message")
print("  3. Executes each tool in parallel")
print("  4. Wraps results in ToolMessage")
print("  5. Appends ToolMessages to state")

try:
    from langgraph.prebuilt import ToolNode
    
    tool_node = ToolNode(tools)
    print("\n✓ ToolNode created")
    print("  Ready to execute:", ", ".join([t.name for t in tools]))
    
except ImportError:
    print("✗ langgraph.prebuilt not found")
    print("  Make sure langgraph is installed: pip install langgraph")
    tool_node = None

# Wait for user to continue
input("\n👉 Press ENTER to learn about the router...")
print()


# ============================================================================
# STEP 6: Define Router
# ============================================================================
print("\n" + "="*70)
print("STEP 6: Define the Router Function")
print("="*70)

print("\nThe router (tools_condition) checks:")
print("  - Does the last AIMessage have tool_calls?")
print("  - If YES: route to 'tools' node")
print("  - If NO: route to END (agent is done)")

try:
    from langgraph.prebuilt import tools_condition
    
    print("\n✓ Using LangGraph's built-in tools_condition")
    print("  This is the standard router for tool-using agents")
    
except ImportError:
    # Fallback: define our own router
    def tools_condition(state: QAAgentState) -> Literal["tools", END]:
        """Route based on whether the last message has tool_calls"""
        last_message = state["messages"][-1]
        
        # Check if there are tool calls in the last message
        if hasattr(last_message, "tool_calls") and last_message.tool_calls:
            return "tools"
        return END
    
    print("\n✓ Using custom tools_condition router")


# ============================================================================
# STEP 7: Build the Graph
# ============================================================================
print("\n" + "="*70)
print("STEP 7: Build the ReAct Graph")
print("="*70)

try:
    from langgraph.graph import StateGraph, MessagesState, START, END
    
    # Create the graph
    builder = StateGraph(QAAgentState)
    
    print("[Adding nodes]")
    builder.add_node("agent", agent_node)
    print("  ✓ agent node")
    
    if tool_node is not None:
        builder.add_node("tools", tool_node)
        print("  ✓ tools node")
    
    print("\n[Adding edges]")
    builder.add_edge(START, "agent")
    print("  ✓ START → agent")
    
    if tool_node is not None:
        # Conditional edge: check if agent wants to use tools
        builder.add_conditional_edges("agent", tools_condition)
        print("  ✓ agent → [router] → tools OR END")
        
        # Loop back after tool execution
        builder.add_edge("tools", "agent")
        print("  ✓ tools → agent (loop back)")
    else:
        # Simple path without tools
        builder.add_edge("agent", END)
        print("  ✓ agent → END")
    
    print("\n[Compiling graph]")
    graph = builder.compile()
    print("✓ Graph compiled successfully!")
    
except Exception as e:
    print(f"✗ Error building graph: {e}")
    graph = None


# ============================================================================
# STEP 8: Invoke the Agent
# ============================================================================
print("\n" + "="*70)
print("STEP 8: Invoke the Agent")
print("="*70)

if graph is not None:
    # Prepare input
    from langchain_core.messages import HumanMessage
    
    input_data = {
        "messages": [
            HumanMessage(content="What's the status of QA-101? Also, what's the coverage if we have 850 tested lines out of 1000?")
        ],
        "ticket_id": "QA-101",
        "test_coverage": 0.0
    }
    
    print("\nUser Question:")
    print(f"  '{input_data['messages'][0].content}'")
    
    print("\n[Invoking agent - Multi-turn ReAct Loop!]")
    print("=" * 70)
    
    try:
        result = graph.invoke(
            input_data,
            config={"recursion_limit": 10}
        )
        
        print("=" * 70)
        
        print("\n[Agent Execution Complete]")
        
        # Wait for user to continue
        input("\n👉 Press ENTER to see the results...")
        print()
        
        print(f"\nFinal conversation ({len(result['messages'])} messages):")
        
        for i, msg in enumerate(result['messages'], 1):
            msg_type = type(msg).__name__
            if hasattr(msg, 'content'):
                content = msg.content[:100] if len(msg.content) > 100 else msg.content
                print(f"  {i}. {msg_type}: {content}...")
            elif hasattr(msg, 'tool_calls'):
                print(f"  {i}. {msg_type}: {len(msg.tool_calls)} tool calls")
            else:
                print(f"  {i}. {msg_type}")
        
    except Exception as e:
        print(f"⚠️  Error during invocation: {e}")
        print("  This might happen if Ollama isn't running")
        print("  Run: ollama serve")
else:
    print("⚠️  Graph not available (import error)")


# ============================================================================
# Key Differences from AgentExecutor
# ============================================================================
print("\n" + "="*70)
print("Key Differences: LangGraph vs AgentExecutor")
print("="*70)

print("\nAgentExecutor (Black Box):")
print("  - Internal loop hidden from you")
print("  - Hard to modify behavior")
print("  - Hard to track custom state")
print("  - Hard to interrupt or pause")

print("\nLangGraph ReAct (Transparent):")
print("  - explicit nodes: agent + tools")
print("  - explicit routing: tools_condition")
print("  - You can see/modify everything")
print("  - Easy to add custom state")
print("  - Easy to interrupt or pause")
print("  - Same .invoke() and .stream() interface!")

# Wait for user to continue
input("\n👉 Press ENTER to see key takeaways...")
print()


# ============================================================================
# Key Takeaways
# ============================================================================
print("\n" + "="*70)
print("KEY TAKEAWAYS: Building a ReAct Agent")
print("="*70)

print("\n1️⃣  TOOLS")
print("   @tool def my_function(args) -> str: ...")
print("   Same as LangChain! Bind with model.bind_tools(tools)")

print("\n2️⃣  MESSAGESSTATE")
print("   from langgraph.graph import MessagesState")
print("   Built-in with add_messages reducer for chat history")

print("\n3️⃣  AGENT NODE")
print("   def agent_node(state) -> dict:")
print("       response = model_with_tools.invoke(state['messages'])")
print("       return {'messages': [response]}")

print("\n4️⃣  TOOLS NODE")
print("   from langgraph.prebuilt import ToolNode")
print("   tool_node = ToolNode(tools)  # Automatic tool execution")

print("\n5️⃣  TOOLS_CONDITION ROUTER")
print("   from langgraph.prebuilt import tools_condition")
print("   builder.add_conditional_edges('agent', tools_condition)")

print("\n6️⃣  THE LOOP")
print("   agent → [router] → tools → agent")
print("   Repeat until agent stops using tools")

print("\n✓ That's a complete ReAct agent with ZERO magic!")

# Wait for user to continue
input("\n👉 Press ENTER to continue to Demo 6...")
print()

print("\n" + "="*70)
print("\n✓ Ready for Demo 6: Observability and Streaming!")
print("  (See: 06_streaming_and_observability.py)")
print("\n" + "="*70)
