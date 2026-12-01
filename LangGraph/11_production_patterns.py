"""
Day 2 Demo 5: Production Patterns for LangGraph
===============================================

This file demonstrates critical production-readiness patterns:
- Streaming modes (values, updates, debug)
- Graceful error handling
- Token/cost budgeting
- LangSmith integration for observability
- Recursion limits to prevent infinite loops

Learning Objectives:
- Understand streaming modes and when to use each
- Implement error handling with retry logic
- Monitor token usage to control costs
- Set up LangSmith for production debugging
- Use recursion limits as safety guardrails

Key Concepts:
- Streaming: Different modes for different use cases
- Error Handling: Try/catch in tools, handle_tool_errors in ToolNode
- Token Budgeting: Track inputs/outputs, trim history
- LangSmith: Set 3 env vars, automatic tracing
- Recursion Limits: Prevent infinite loops in conditional routing
"""

from typing import TypedDict, Annotated, Literal
import operator

print("\n" + "="*70)
print("Demo 11: Production Patterns for LangGraph")
print("="*70)

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from langchain_core.messages import HumanMessage, AIMessage, BaseMessage

print("\n[Checking LangGraph imports]")
print("✓ StateGraph, MemorySaver imported")


# ============================================================================
# THE PROBLEM: Dev vs Production
# ============================================================================
print("\n" + "="*70)
print("The Problem: Development vs Production")
print("="*70)

print("\n[Development Environment]")
print("  • Single user, controlled inputs")
print("  • Errors are acceptable (you can debug)")
print("  • Cost is not a concern (testing)")
print("  • Observable failures (you watch it)")
print("  • Interactive debugging available")

print("\n[Production Environment]")
print("  • Thousands of concurrent users")
print("  • Unexpected inputs and edge cases")
print("  • Cost per request matters (billing)")
print("  • Automatic recovery required")
print("  • No human watching each invocation")
print("  • Complex bugs must be debuggable post-mortem")

print("\n[What Can Go Wrong in Production?]")
print("  ✗ Tool fails but graph keeps retrying (infinite cost)")
print("  ✗ Message history grows unbounded (token explosion)")
print("  ✗ Bug in conditional logic (infinite loop)")
print("  ✗ External API rate limits (cascading failures)")
print("  ✗ One user's large request (affects all users)")
print("  ✗ Error happens but no trace for debugging")

print("\n[The Solution: Production Patterns]")
print("  1. Streaming modes: Right data at right time")
print("  2. Error handling: Graceful degradation")
print("  3. Token budgeting: Control costs")
print("  4. LangSmith: Post-mortem debugging")
print("  5. Recursion limits: Prevent infinite loops")

# Wait for user to continue
input("\n👉 Press ENTER to learn Pattern 1: Streaming...")
print()


# ============================================================================
# PATTERN 1: Streaming Modes
# ============================================================================
print("\n" + "="*70)
print("Pattern 1: Streaming Modes")
print("="*70)

print("\n[The Question: What data do you need from graph.invoke()?]")
print("  • Full final state? (want everything at the end)")
print("  • Updates only? (see what changed)")
print("  • Debug details? (trace every step)")
print("  • Token counts? (how much did it cost)")

print("\n[Three Streaming Modes]")
print("""
╔════════════════════════════════════════════════════════════════╗
║ Mode      │ What You Get          │ Use Case                 ║
╠════════════════════════════════════════════════════════════════╣
║ "values"  │ Full State after each │ See entire graph state   ║
║           │ step                  │ at each checkpoint       ║
║           │                       │ → Best for: Debugging    ║
║           │                       │            Dev/Test      ║
║──────────│───────────────────────│──────────────────────────║
║ "updates" │ Only State fields     │ See what CHANGED        ║
║           │ that changed          │ → Best for: Streaming   ║
║           │                       │            UI updates    ║
║           │                       │            Efficiency    ║
║──────────│───────────────────────│──────────────────────────║
║ "debug"   │ Internal events:      │ Trace graph internals   ║
║           │ • Node executions     │ → Best for: Post-mortem ║
║           │ • Tool calls          │            debugging     ║
║           │ • Errors              │            observability║
║           │ • Token usage         │                         ║
╚════════════════════════════════════════════════════════════════╝
""")

print("\n[Example: Streaming 'values']")
print("""
# Streaming mode: return all data at each step
for event in graph.stream(input_state, config=config, stream_mode="values"):
    # event = full state after each node
    print(f"Messages: {event.get('messages', [])}")
    print(f"Tool calls: {event.get('tool_calls', [])}")
    # You get EVERYTHING at each step

Result: Lots of data, easier to debug
""")

print("\n[Example: Streaming 'updates']")
print("""
# Streaming mode: return only changed fields
for event in graph.stream(input_state, config=config, stream_mode="updates"):
    # event = only fields that changed
    print(f"Changed: {event}")
    # event might be: {'messages': [...]}  (only messages changed)
    # Skips fields that didn't change

Result: Less data, more efficient, easier to handle in UI
""")

print("\n[Example: Streaming 'debug']")
print("""
# Streaming mode: return internal events
for event in graph.stream(input_state, config=config, stream_mode="debug"):
    # event = internal LangGraph event
    if event.get('type') == 'on_chain_start':
        print(f"Chain started: {event['name']}")
    elif event.get('type') == 'on_llm_start':
        print(f"LLM call with tokens: {event['data']}")
    elif event.get('type') == 'on_chain_end':
        print(f"Chain finished: {event['output']}")
    
    # You see: start/end of nodes, tool calls, errors, tokens

Result: Maximum visibility for debugging
""")

print("\n[Production Recommendation]")
print("  • Use stream_mode='updates' for most cases")
print("  • More efficient (less data transfer)")
print("  • Easier to build UI on (only changed fields)")
print("  • Still see all relevant changes")

# Wait for user to continue
input("\n👉 Press ENTER to learn Pattern 2: Error Handling...")
print()


# ============================================================================
# PATTERN 2: Error Handling
# ============================================================================
print("\n" + "="*70)
print("Pattern 2: Graceful Error Handling")
print("="*70)

print("\n[Scenario: Tool Call Fails]")
print("  User: 'Create a Jira ticket'")
print("  LLM decides: Use tool create_jira()")
print("  Tool executes: API returns 503 Service Unavailable")
print("  Problem: Graph fails, no ticket, user gets error")
print("  → Need: Automatic retry and fallback")

print("\n[Error Handling Strategy]")
print("""
Level 1: Try/Catch Inside Tool
  def my_tool(input):
      try:
          return api.call()
      except APIError as e:
          if e.retryable:
              return f"Temporary error: {e} (will retry)"
          else:
              return f"Permanent error: {e} (needs manual review)"

Result: Tool is resilient, doesn't crash graph

Level 2: Retry Logic in Tool Node
  ToolNode(tools=[...], handle_tool_errors=True)
  
  When tool fails:
  1. Catches error
  2. Formats as message: "Tool failed: ..."
  3. Returns message to graph
  4. Graph can retry or proceed with fallback
  
  Result: Graph sees errors as data, not crashes

Level 3: Conditional Retry in Graph
  def handle_error_node(state):
      if "tool failed" in state.messages[-1]:
          return Command(goto="retry_node")  # Retry step
      else:
          return Command(goto=END)           # Give up
  
  Result: Intelligent retry decisions

Level 4: Fallback to Simpler Logic
  if api_failed:
      return simple_local_calculation()
  
  Result: Degraded but functional service
""")

print("\n[Example: Defensive Tool]")
print("""
from langchain_core.tools import tool

@tool
def create_jira_bug(title: str, severity: str) -> str:
    '''Create a bug in Jira. Returns ticket ID or error message.'''
    
    try:
        # Attempt API call
        response = jira_client.create_issue(
            project="QA",
            issuetype="Bug",
            summary=title,
            priority=severity
        )
        return f"Ticket created: {response.key}"
    
    except JiraConnectionError as e:
        # Recoverable: might work on retry
        return f"Jira unreachable (temporary): {e}"
    
    except JiraValidationError as e:
        # Not recoverable: bad data
        return f"Invalid input: {e} (check title/severity)"
    
    except Exception as e:
        # Unknown error: be safe
        return f"Unexpected error: {e} (contact support)"

Result: Tool never crashes. Graph always gets an answer.
""")

print("\n[handle_tool_errors=True Pattern]")
print("""
from langgraph.prebuilt import ToolNode

# Without error handling (crashes on failure):
tool_node_bad = ToolNode(tools=[...])  # handle_tool_errors=False

# With error handling (graceful):
tool_node_good = ToolNode(tools=[...], handle_tool_errors=True)

When tool fails with handle_tool_errors=True:
  1. Tool raises exception
  2. ToolNode catches it
  3. Adds message: "Tool error: description"
  4. Graph continues
  5. LLM sees error and can retry or fallback

Result: Resilient graphs that don't crash
""")

# Wait for user to continue
input("\n👉 Press ENTER to learn Pattern 3: Token Budgeting...")
print()


# ============================================================================
# PATTERN 3: Token/Cost Budgeting
# ============================================================================
print("\n" + "="*70)
print("Pattern 3: Token Budgeting for Cost Control")
print("="*70)

print("\n[The Cost Problem]")
print("  • Each LLM API call costs money")
print("  • Input tokens: $0.03 per 1M (GPT-4)")
print("  • Output tokens: $0.06 per 1M (GPT-4)")
print("  • Message history grows each turn")
print("  • One long conversation: expensive!")

print("\n[Example Cost Explosion]")
print("""
Scenario: QA agent with growing message history

Turn 1:  2KB input   → 500 input tokens   → $0.000015
Turn 2:  4KB input   → 1000 input tokens  → $0.000030
Turn 3:  6KB input   → 1500 input tokens  → $0.000045
Turn 4:  8KB input   → 2000 input tokens  → $0.000060
...
Turn 20: 40KB input  → 10000 input tokens → $0.000300

Each turn costs more than the last (history grows)
20 turns of 1KB each = costs like a 20KB call!

Solution: Trim message history before LLM call
""")

print("\n[Token Budgeting Strategy]")
print("""
1. Count tokens before LLM call
   from tiktoken import encoding_for_model
   enc = encoding_for_model("gpt-4")
   tokens = len(enc.encode(str(messages)))

2. Set budget: max tokens per call
   MAX_TOKENS = 4000  # Leave room for output

3. Trim history if needed
   while count_tokens(messages) > MAX_TOKENS:
       messages = messages[1:]  # Remove oldest
   
   Keep: system prompt, recent context
   Remove: old conversation history

4. Add context summary instead
   "Previous 10 messages not shown for brevity"
   "Summary: User created 5 bugs, all assigned"

Result: Bounded costs, still have context
""")

print("\n[Example: Trim Message History]")
print("""
def trim_messages_if_needed(messages, max_tokens=4000):
    '''Keep messages under token limit'''
    
    from tiktoken import encoding_for_model
    enc = encoding_for_model("gpt-4")
    
    # Count tokens
    token_count = sum(len(enc.encode(msg.content)) 
                      for msg in messages)
    
    if token_count <= max_tokens:
        return messages  # No trimming needed
    
    # Trimming strategy:
    # 1. Always keep system prompt (first message)
    # 2. Always keep last 2 messages (recent context)
    # 3. Remove middle messages oldest first
    
    system_msg = messages[0]
    recent = messages[-2:]
    middle = messages[1:-2]
    
    trimmed = [system_msg]
    
    # Add back middle messages from most recent
    for msg in reversed(middle):
        trimmed.insert(-2, msg)
        new_tokens = sum(len(enc.encode(m.content)) 
                         for m in trimmed)
        if new_tokens > max_tokens:
            trimmed.remove(msg)
        else:
            break
    
    trimmed.extend(recent)
    return trimmed

Result: Message history stays under control
""")

print("\n[Production Best Practice]")
print("  1. Set MAX_TOKENS based on your budget")
print("  2. Count tokens BEFORE LLM call")
print("  3. Trim old messages if needed")
print("  4. Keep system prompt and recent context")
print("  5. Log token usage for cost tracking")

# Wait for user to continue
input("\n👉 Press ENTER to learn Pattern 4: LangSmith...")
print()


# ============================================================================
# PATTERN 4: LangSmith for Production Debugging
# ============================================================================
print("\n" + "="*70)
print("Pattern 4: LangSmith for Observability")
print("="*70)

print("\n[The Challenge: Production Debugging]")
print("  • User: 'Your graph crashed and I lost my work'")
print("  • You: 'What input did you provide?'")
print("  • User: 'I don't remember'")
print("  • Problem: No trace of what happened")

print("\n[The Solution: LangSmith]")
print("  • Service by LangChain team")
print("  • Automatic tracing of all LLM calls, tools, etc.")
print("  • Web dashboard for exploring traces")
print("  • Search/filter by duration, tokens, errors")
print("  • No code changes needed (3 env vars)")

print("\n[Setup: 3 Environment Variables]")
print("""
export LANGCHAIN_TRACING_V2=true
export LANGCHAIN_API_KEY="<your-api-key>"
export LANGCHAIN_PROJECT="qa-automation"

That's it!
  • LANGCHAIN_TRACING_V2=true: Enable tracing
  • LANGCHAIN_API_KEY: Your LangSmith account key
  • LANGCHAIN_PROJECT: Group traces by project

No code changes needed. All graphs automatically traced.
""")

print("\n[What Gets Traced]")
print("""
Every execution is recorded:
  • Input to graph
  • Each node execution (name, duration)
  • Each LLM call (prompt, response, tokens)
  • Each tool call (name, input, output)
  • Errors (exception, traceback)
  • Final output

You can explore in LangSmith dashboard:
  • List all runs (sorted by duration)
  • Search by project, tags, duration
  • Click to see full trace (tree view)
  • See LLM prompts and responses
  • Analyze where time is spent
  • Replay exact scenario with same inputs
""")

print("\n[Production Debugging Example]")
print("""
User reports: "Graph got stuck and timed out"

Steps:
1. Go to LangSmith dashboard
2. Filter by project: "qa-automation"
3. Search by duration: > 30s
4. Find the problematic run
5. Click to see full trace:
   - Input: What did user provide?
   - Node timeline: Where did it get stuck?
   - LLM calls: What prompts? What responses?
   - Tool calls: Which tool failed?
   - Final state: What was the error?
6. Reproduce locally with same input
7. Fix and test

Result: Bugs fixed 10x faster
""")

print("\n[Production Recommendation]")
print("  1. Set up LangSmith account (free tier available)")
print("  2. Set 3 env vars in production")
print("  3. All graphs automatically traced")
print("  4. Use dashboard for debugging")
print("  5. Analyze metrics: duration, tokens, error rate")

# Wait for user to continue
input("\n👉 Press ENTER to learn Pattern 5: Recursion Limits...")
print()


# ============================================================================
# PATTERN 5: Recursion Limits
# ============================================================================
print("\n" + "="*70)
print("Pattern 5: Recursion Limits (Prevent Infinite Loops)")
print("="*70)

print("\n[The Bug: Infinite Loop]")
print("""
Scenario: Conditional routing with a subtle bug

def decision_node(state):
    if state['counter'] < 100:
        return Command(goto="increment_node")
    else:
        return Command(goto=END)

def increment_node(state):
    state['counter'] += 1  # Bug: forgot to return update!
    # Oops, counter doesn't actually increment
    return {}

Result:
  counter never changes
  decision_node keeps routing to increment_node
  Graph loops forever!
  
  User waits...
  Graph keeps executing...
  Tokens keep being spent...
  Bill keeps growing...
  
  Disaster!
""")

print("\n[The Fix: Recursion Limit]")
print("""
graph = builder.compile(
    checkpointer=memory,
    recursion_limit=100  # Max 100 node executions
)

Result:
  Graph runs for max 100 steps
  If still not done: raises RecursionError
  User gets error instead of infinite wait
  You can debug the loop
  Bill is bounded
  
  Much better!
""")

print("\n[Recursion Limit Recommendation]")
print("""
graph = builder.compile(
    checkpointer=memory,
    recursion_limit=50  # 50 steps should be plenty
)

Rule of thumb:
  • Simple linear graph: 5-10 steps (need 50 to be safe)
  • Multi-agent supervisor: 10-20 steps (need 50)
  • Complex conditional routing: 20-30 steps (need 50)
  • Default: 50 is good for most cases
  • Adjust up only if you have legitimate deep workflows
  
Never use:
  ✗ recursion_limit=None (unbounded, can loop forever)
  ✗ recursion_limit=10 (too low, legitimate graphs fail)
  
Always use:
  ✓ recursion_limit=50 (safe default)
  ✓ recursion_limit=100 (if you need deeper workflows)
""")

print("\n[Example: Before and After]")
print("""
❌ BEFORE (vulnerable to infinite loops):
   graph = builder.compile(checkpointer=memory)
   # No recursion limit
   # Could loop forever if bug exists

✅ AFTER (protected):
   graph = builder.compile(
       checkpointer=memory,
       recursion_limit=50
   )
   # Max 50 steps, then raises error
   # Safe to deploy
""")

# Wait for user to continue
input("\n👉 Press ENTER to see all Patterns in One Graph...")
print()


# ============================================================================
# Example: All Patterns Together
# ============================================================================
print("\n" + "="*70)
print("Example: All Production Patterns in One Graph")
print("="*70)

print("\n[Complete Production-Ready Setup]")
print("""
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from langgraph.prebuilt import ToolNode

# 1. DEFINE STATE
class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]
    tools: list[Tool]

# 2. CREATE NODES WITH ERROR HANDLING
def tool_node(state):
    # Pattern 2: Graceful error handling
    return ToolNode(
        tools=state['tools'],
        handle_tool_errors=True  # Catch tool failures
    ).invoke(state)

def llm_node(state):
    # Pattern 3: Token budgeting
    messages = state['messages']
    
    # Trim if needed
    if count_tokens(messages) > 4000:
        messages = trim_messages(messages, max_tokens=4000)
    
    response = llm.invoke(messages)
    return {'messages': [response]}

# 3. BUILD GRAPH
builder = StateGraph(AgentState)
builder.add_node("llm", llm_node)
builder.add_node("tools", tool_node)
builder.add_edge(START, "llm")
builder.add_edge("llm", "tools")
builder.add_edge("tools", "llm")

# 4. COMPILE WITH SAFETY MEASURES
graph = builder.compile(
    checkpointer=MemorySaver(),
    recursion_limit=50  # Pattern 5: Prevent infinite loops
)

# 5. RUN WITH STREAMING
# Pattern 1: Choose right streaming mode
for event in graph.stream(
    input_state,
    config=config,
    stream_mode="updates"  # Efficient streaming
):
    print(event)

# 6. SET ENV VARS FOR LANGSITH
# Pattern 4: Enable observability (3 env vars)
os.environ["LANGCHAIN_TRACING_V2"] = "true"
os.environ["LANGCHAIN_API_KEY"] = "..."
os.environ["LANGCHAIN_PROJECT"] = "my-project"

Result: Production-ready, safe, debuggable graph
""")

# Wait for user to continue
input("\n👉 Press ENTER to see Key Takeaways...")
print()


# ============================================================================
# Key Takeaways
# ============================================================================
print("\n" + "="*70)
print("KEY TAKEAWAYS: Production Patterns")
print("="*70)

print("\n✓ Pattern 1: Streaming Modes")
print("  • stream_mode='values': Full state at each step (dev/debug)")
print("  • stream_mode='updates': Only changed fields (production)")
print("  • stream_mode='debug': Internal events (tracing)")
print("  → Recommendation: Use 'updates' for efficiency")

print("\n✓ Pattern 2: Error Handling")
print("  • Tools: Try/catch inside tool functions")
print("  • ToolNode: Use handle_tool_errors=True")
print("  • Graph: Catch errors as data, not crashes")
print("  → Result: Resilient graphs that don't crash")

print("\n✓ Pattern 3: Token Budgeting")
print("  • Each LLM call costs money")
print("  • Message history grows each turn")
print("  • Trim old messages before LLM calls")
print("  • Keep system prompt and recent context")
print("  → Result: Bounded costs, controlled quality")

print("\n✓ Pattern 4: LangSmith Tracing")
print("  • Set 3 environment variables (no code changes)")
print("  • LANGCHAIN_TRACING_V2=true")
print("  • LANGCHAIN_API_KEY=...")
print("  • LANGCHAIN_PROJECT=...")
print("  • Browse traces in dashboard for debugging")
print("  → Result: Production debugging becomes easy")

print("\n✓ Pattern 5: Recursion Limits")
print("  • Always set recursion_limit when compiling")
print("  • Default: 50 steps (safe for most cases)")
print("  • Prevents infinite loops from bugs")
print("  • Bounds execution time and tokens")
print("  → Result: Graphs won't loop forever")

print("\n✓ Implementation Checklist")
print("  □ Define State with Annotated fields")
print("  □ Use ToolNode with handle_tool_errors=True")
print("  □ Implement token budgeting in LLM node")
print("  □ Set recursion_limit when compiling")
print("  □ Set 3 LangSmith env vars in production")
print("  □ Use stream_mode='updates' for efficiency")
print("  □ Monitor metrics: duration, tokens, error rate")
print("  □ Set up alerts for unusual patterns")

print("\n" + "="*70)
print("\n✓ Ready for Demo 12: Integration Testing!")
print("  (See: 12_integration_testing.py)")
print("\n" + "="*70)
