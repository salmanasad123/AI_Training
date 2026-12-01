"""
Day 1 Demo 6: Streaming and Observability
===========================================

This file demonstrates how to observe what's happening inside your LangGraph.

Learning Objectives:
- Use .stream() instead of .invoke()
- Understand stream_mode="updates" vs stream_mode="values"
- Visualize your graph with Mermaid diagrams
- Debug node-by-node execution
- Track state changes in real-time

Key Concepts:
- .invoke() waits for everything and returns final state
- .stream() yields updates as each node completes
- stream_mode controls what information is emitted
- get_graph().draw_mermaid_png() creates architecture diagrams
- Streaming is essential for understanding and debugging
"""

from typing import TypedDict, Annotated, Literal
import operator

print("\n" + "="*70)
print("Demo 6: Streaming and Observability")
print("="*70)

from langgraph.graph import StateGraph, START, END

print("\n[Checking LangGraph installation]")
print("✓ langgraph imported successfully")


# ============================================================================
# Quick Setup: Simple Test Generation Graph
# ============================================================================
print("\n" + "="*70)
print("Quick Setup: Simple Test Generation Graph")
print("="*70)

print("\nWe'll use a simple graph to demonstrate streaming/observability")

class TestGenState(TypedDict):
    requirement: str
    test_cases: Annotated[list[str], operator.add]
    feedback: str
    retry_count: int


def draft_node(state: TestGenState) -> dict:
    print("  [draft_node executing]")
    return {
        "test_cases": [f"Test for {state['requirement']}"],
        "retry_count": state["retry_count"] + 1
    }


def validate_node(state: TestGenState) -> dict:
    print("  [validate_node executing]")
    return {"feedback": "PASS"}


# Build graph
builder = StateGraph(TestGenState)
builder.add_node("draft", draft_node)
builder.add_node("validate", validate_node)
builder.add_edge(START, "draft")
builder.add_edge("draft", "validate")
builder.add_edge("validate", END)

graph = builder.compile()

print("✓ Simple linear graph created for demonstration")

# Wait for user to continue
input("\n👉 Press ENTER to learn about streaming with updates...")
print()


# ============================================================================
# Part 1: Streaming with stream_mode="updates"
# ============================================================================
print("\n" + "="*70)
print("Part 1: Streaming Node Updates (stream_mode='updates')")
print("="*70)

print("\nWhat is stream_mode='updates'?")
print("  - Emits ONLY the partial update each node returns")
print("  - Smaller payload")
print("  - Shows exactly what changed")
print("  - Best for seeing individual node contributions")

print("\n[Invoking with stream_mode='updates']")
print("-" * 70)

input_data = {
    "requirement": "User login",
    "test_cases": [],
    "feedback": "",
    "retry_count": 0
}

print(f"Input requirement: '{input_data['requirement']}'")
print("\nStreaming node updates:")

# Use .stream() with mode="updates"
for event in graph.stream(input_data, stream_mode="updates"):
    # event is a dict: {node_name: state_update}
    for node_name, state_update in event.items():
        print(f"\n  ▶️  Node '{node_name}' completed")
        print(f"      Returned update:")
        for key, value in state_update.items():
            if isinstance(value, list):
                print(f"        - {key}: {value}")
            else:
                print(f"        - {key}: {value}")

print("\n" + "-" * 70)
print("Notice: Each event shows ONLY what that node returned")

# Wait for user to continue
input("\n👉 Press ENTER to see streaming with full state values...")
print()


# ============================================================================
# Part 2: Streaming with stream_mode="values"
# ============================================================================
print("\n" + "="*70)
print("Part 2: Streaming Full State (stream_mode='values')")
print("="*70)

print("\nWhat is stream_mode='values'?")
print("  - Emits the ENTIRE State after each node")
print("  - Complete picture at each step")
print("  - Larger payload")
print("  - Best for understanding full state evolution")

print("\n[Invoking with stream_mode='values']")
print("-" * 70)

print(f"Input requirement: '{input_data['requirement']}'")
print("\nStreaming full state values:")

step_num = 0
for full_state in graph.stream(input_data, stream_mode="values"):
    # "values" emits the state itself, unlike "updates", which includes node names.
    step_num += 1
    print(f"\n  State snapshot {step_num}:")
    print(f"    requirement: '{full_state['requirement']}'")
    print(f"    test_cases: {full_state['test_cases']}")
    print(f"    feedback: '{full_state['feedback']}'")
    print(f"    retry_count: {full_state['retry_count']}")

print("\n" + "-" * 70)
print("Notice: Each event shows a COMPLETE State snapshot, including the initial state")

# Wait for user to continue
input("\n👉 Press ENTER to compare the two streaming modes...")
print()


# ============================================================================
# Part 3: Comparison of Stream Modes
# ============================================================================
print("\n" + "="*70)
print("Part 3: Comparison - Updates vs Values")
print("="*70)

print("\nUse stream_mode='updates' when:")
print("  ✓ You want to see what each node changed")
print("  ✓ Debugging: 'Why did this value change?'")
print("  ✓ Performance: Smaller events")
print("  ✓ Interested in node outputs only")

print("\nUse stream_mode='values' when:")
print("  ✓ You want the complete picture")
print("  ✓ Debugging: 'What's the full state now?'")
print("  ✓ Logging: Record complete state at each step")
print("  ✓ Interested in full state evolution")

# Wait for user to continue
input("\n👉 Press ENTER to learn about graph visualization...")
print()


# ============================================================================
# Part 4: Graph Visualization
# ============================================================================
print("\n" + "="*70)
print("Part 4: Visualizing Your Graph")
print("="*70)

print("\nLangGraph can visualize your graph as a Mermaid diagram")

print("\n[Graph diagram in the console]")
try:
    graph.get_graph().print_ascii()
except ImportError as e:
    print(f"Could not render the console diagram: {e}")
    print("Install the visualization dependency: pip install grandalf")

print("\n[Getting Mermaid syntax]")

try:
    mermaid_code = graph.get_graph().draw_mermaid()
    
    print("\nGraph Structure (Mermaid):")
    print("-" * 70)
    print(mermaid_code)
    print("-" * 70)
    
    print("\nMermaid Explanation:")
    print("  Each box is a node")
    print("  Each arrow is an edge")
    print("  __start__ is the START virtual node")
    print("  __end__ is the END virtual node")
    
except Exception as e:
    print(f"Note: Could not generate Mermaid ({e})")
    print("This might require additional packages like graphviz")


# ============================================================================
# Part 5: Saving Graph as PNG
# ============================================================================
print("\n" + "="*70)
print("Part 5: Save Graph as PNG Image")
print("="*70)

print("\nYou can save your graph visualization as a PNG file")
print("This is an example only; it is not executed by this demo.")
print("The default renderer sends the Mermaid graph definition to an online service.")

print("\n[Code to save graph as PNG]")
print("""
png_data = graph.get_graph().draw_mermaid_png()

with open("graph_visualization.png", "wb") as f:
    f.write(png_data)

print("Graph saved as graph_visualization.png")
""")

print("\n✓ Why visualize?")
print("  - PR reviews: Show graph structure")
print("  - Architecture docs: Document your workflow")
print("  - Debugging: Verify edges are correct")
print("  - Team communication: Explain the flow")

# Wait for user to continue
input("\n👉 Press ENTER to see streaming with loops...")
print()


# ============================================================================
# Part 6: Real-World Streaming Example with Loop
# ============================================================================
print("\n" + "="*70)
print("Part 6: Streaming with Loops (Real-World Example)")
print("="*70)

print("\nLet's create a graph WITH conditional edges and stream through it")

def route_validation(state: TestGenState) -> Literal["draft", END]:
    if state["feedback"].startswith("PASS"):
        return END
    if state["retry_count"] >= 2:
        return END
    return "draft"

# Build a graph with loops
builder2 = StateGraph(TestGenState)
builder2.add_node("draft", draft_node)
builder2.add_node("validate", validate_node)
builder2.add_edge(START, "draft")
builder2.add_edge("draft", "validate")
builder2.add_conditional_edges("validate", route_validation)

graph_with_loop = builder2.compile()

print("[Graph with conditional edges - will show looping behavior]")
print("\nGraph: START → draft → validate → [router: branch to draft or END]")

input_data_loop = {
    "requirement": "Password reset flow",
    "test_cases": [],
    "feedback": "",
    "retry_count": 0
}

print(f"\n[Streaming through graph with loops]")
print("-" * 70)

event_num = 0
for event in graph_with_loop.stream(input_data_loop, stream_mode="updates"):
    event_num += 1
    for node_name, update in event.items():
        print(f"\nEvent {event_num}: {node_name}")
        for key, val in update.items():
            if isinstance(val, list):
                print(f"  {key}: [{len(val)} items]")
            else:
                print(f"  {key}: {val}")

print("\n" + "-" * 70)
print("Notice how the graph looped (draft → validate → draft → validate → END)")


# ============================================================================
# Part 7: Processing Stream Events
# ============================================================================
print("\n" + "="*70)
print("Part 7: Processing Stream Events Programmatically")
print("="*70)

print("\nCommon pattern: Track metrics while streaming")

print("\n[Example: Collecting execution metrics]")

execution_log = []
node_times = {}

for event in graph.stream(input_data, stream_mode="updates"):
    for node_name, update in event.items():
        # Log node execution
        execution_log.append({
            "node": node_name,
            "keys_updated": list(update.keys())
        })
        
        # Could track time here (requires datetime)
        # Could validate outputs
        # Could implement custom hooks

print(f"\nExecution Log:")
for entry in execution_log:
    print(f"  Node '{entry['node']}' updated: {entry['keys_updated']}")

print("\n✓ Common uses for processing events:")
print("  - Logging and auditing")
print("  - Collecting metrics (latency, tokens, costs)")
print("  - Custom validation hooks")
print("  - Real-time UI updates")
print("  - Debugging and monitoring")


# ============================================================================
# Part 8: Streaming vs Invoke Comparison
# ============================================================================
print("\n" + "="*70)
print("Part 8: Streaming vs Invoke - When to Use Which")
print("="*70)

print("\nUse .invoke() when:")
print("  ✓ You just want the final result")
print("  ✓ Blocking operation is acceptable")
print("  ✓ Simple use cases")
print("  ✓ Demo/testing")

print("\nUse .stream() when:")
print("  ✓ You need to monitor progress")
print("  ✓ Building a web interface (send updates to client)")
print("  ✓ Long-running operations (show user something is happening)")
print("  ✓ Debugging complex graphs")
print("  ✓ Collecting execution metrics")
print("  ✓ Implementing cancellation/pause (can break mid-stream)")


# ============================================================================
# Part 9: Streaming for User Feedback
# ============================================================================
print("\n" + "="*70)
print("Part 9: Real-World: Streaming for User Feedback")
print("="*70)

print("""
Example: Web API sending graph updates to frontend

@app.post("/run-agent")
async def run_agent(request):
    '''Stream agent execution updates to the client'''
    
    async def generate():
        for event in graph.stream(request.data, stream_mode="updates"):
            for node_name, update in event.items():
                # Send update to client
                yield json.dumps({
                    "node": node_name,
                    "update": update
                }) + "\\n"
    
    return StreamingResponse(generate(), media_type="text/event-stream")


# Frontend receives updates in real-time
document.addEventListener('open', (event) => {
    fetch('/run-agent', { method: 'POST' })
        .then(response => response.body.getReader())
        .then(async (reader) => {
            while (true) {
                const { done, value } = await reader.read()
                if (done) break
                
                const event = JSON.parse(decoder.decode(value))
                updateUI(`Node: ${event.node}`)
            }
        })
})
""")

print("\n✓ This pattern:")
print("  - Shows progress to user")
print("  - Prevents timeout for long operations")
print("  - Enables responsive UI")
print("  - Used by ChatGPT, Claude, Copilot, etc.")

# Wait for user to continue
input("\n👉 Press ENTER to see key takeaways...")
print()


# ============================================================================
# Key Takeaways
# ============================================================================
print("\n" + "="*70)
print("KEY TAKEAWAYS: Streaming and Observability")
print("="*70)

print("\n✓ .stream() vs .invoke():")
print("  .invoke(input) → Returns complete final state")
print("  .stream(input) → Yields updates after each node")

print("\n✓ stream_mode options:")
print("  stream_mode='updates' → Each event shows partial update")
print("  stream_mode='values' → Each event shows full state")

print("\n✓ Visualization:")
print("  graph.get_graph().print_ascii() → console diagram")
print("  graph.get_graph().draw_mermaid() → Mermaid syntax")
print("  graph.get_graph().draw_mermaid_png() → PNG image")

print("\n✓ Why streaming matters:")
print("  - Real-time visibility into execution")
print("  - Debugging complex graphs")
print("  - User feedback for long operations")
print("  - Collecting execution metrics")

print("\n✓ Rule of thumb:")
print("  - Use .invoke() for simple cases")
print("  - Use .stream() for production and debugging")
print("  - Always visualize your graph with Mermaid")

# Wait for user to continue
input("\n👉 Press ENTER to see the conclusion...")
print()

print("\n" + "="*70)
print("\n✓ Congratulations! You've completed Day 1!")
print("  You now understand:")
print("  • Why LangGraph (beyond LCEL)")
print("  • State, Nodes, Edges (Core Primitives)")
print("  • Conditional Edges and Loops")
print("  • ReAct Agents (from scratch)")
print("  • Streaming and Observability")
print("\n  Next: Day 2 - Persistence, Memory, and Human-in-the-Loop!")
print("\n" + "="*70)
