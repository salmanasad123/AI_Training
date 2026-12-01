# LangGraph Day 1 - File Summary

This document describes all files in the LangGraph Day 1 hands-on demonstration.

---

## 📋 Directory Structure

```
LangGraph/
├── 01_basic_linear_chain.py          # Demo 1: Why LangGraph?
├── 02_state_and_primitives.py        # Demo 2: Core primitives
├── 03_first_langgraph_simple.py      # Demo 3: First linear graph
├── 04_conditional_edges_and_loops.py # Demo 4: Conditional routing
├── 05_react_agent_simple.py          # Demo 5: ReAct agent
├── 06_streaming_and_observability.py # Demo 6: Streaming
├── requirements.txt                   # Python dependencies
├── commands.md                        # Setup and execution guide
├── summary.md                         # This file
└── venv/                             # Virtual environment (created by setup)
```

---

## 📄 File Details

### 1️⃣ `01_basic_linear_chain.py` - Why LangGraph?
**Concept:** Understanding limitations of LCEL and why LangGraph exists

**What it covers:**
- LCEL chains are DAGs (Directed Acyclic Graphs) - one-way flow only
- Problem: Can't loop back when validation fails
- Example: Manual retry loops with scattered state
- State management problems in production code
- Introduction to why LangGraph solves these issues

**Key concepts:**
- LCEL vs LangGraph comparison
- Limitations of linear pipelines
- State fragmentation problem
- Need for explicit cycles

**Example output:**
```
Problem 1: LCEL Pipelines Are One-Way (DAGs)
  [ Draft Tests ] ---> [ Validate Tests ] ---> [ Output ]
  
Problem 2: Manual Retry Loops Create Messy Code
  - Retry logic scattered across application
  - State tracked in multiple places
  
Problem 3: State Gets Scattered Everywhere
  - requirement, draft_tests, feedback, retry_count
  - No centralized state management
```

**Run with:** `python 01_basic_linear_chain.py`
**Duration:** ~2 minutes
**LLM calls:** None (educational only)

---

### 2️⃣ `02_state_and_primitives.py` - State, Nodes, Reducers
**Concept:** Understanding the three core primitives of LangGraph

**What it covers:**

**Part 1: STATE**
- TypedDict definition for shared whiteboard
- State schema design
- Example: TestGenState with requirement, test_cases, feedback, retry_count
- Example: QAAgentState extending MessagesState

**Part 2: NODES**
- Node functions: `(state: State) -> dict`
- Nodes receive full state as input
- Nodes return PARTIAL updates (not full state)
- Examples:
  - `validate_tests_node()` - returns only `{"feedback": "..."}`
  - `draft_tests_node()` - returns `{"test_cases": [...], "retry_count": ...}`

**Part 3: REDUCERS**
- Default behavior: returned values OVERWRITE
- Problem: Losing message history
- Solution: Use `Annotated[type, reducer_function]`
- Examples:
  - `operator.add` - concatenates lists (APPEND mode)
  - `add_messages` - smart merge for chat messages
  
**Key concepts:**
- State as shared whiteboard
- Partial updates
- Reducers control merge behavior
- add_messages for chat history

**Example output:**
```
STATE SCHEMA:
  - requirement: str (the input)
  - test_cases: list[str] (what we generate)
  - feedback: str (validation feedback)
  - retry_count: int (how many times we've tried)

OVERWRITE TRAP:
  Before: messages = ['User: Hello', 'Bot: Hi there']
  Node returns: {'messages': ['Bot: How can I help?']}
  After: messages = ['Bot: How can I help?']  <-- USER MESSAGE LOST!

REDUCER SOLUTION:
  messages: Annotated[list[str], operator.add]
  After: messages = ['User: Hello', 'Bot: Hi there', 'Bot: How can I help?']
```

**Run with:** `python 02_state_and_primitives.py`
**Duration:** ~2 minutes
**LLM calls:** None (educational only)

---

### 3️⃣ `03_first_langgraph_simple.py` - Your First LangGraph
**Concept:** Building a complete linear LangGraph application

**What it covers:**

**Step 1: Define State**
```python
class TestGenState(TypedDict):
    requirement: str
    test_cases: Annotated[list[str], operator.add]
    feedback: str
    retry_count: int
```

**Step 2: Define Nodes**
- `draft_tests_node()` - generates test cases
- `validate_tests_node()` - validates test coverage

**Step 3: Build Graph**
```
START → draft → validate → END
```

**Step 4: Compile**
- Graph becomes a Runnable (like LCEL chains)
- Implements `.invoke()`, `.stream()`, `.batch()`

**Step 5: Invoke**
- Call like any LCEL chain: `graph.invoke(input_data)`
- Get final state back

**Step 6: Visualize**
- Get Mermaid diagram: `graph.get_graph().draw_mermaid()`
- Save PNG: `graph.get_graph().draw_mermaid_png()`

**Key concepts:**
- StateGraph initialization
- add_node() and add_edge()
- compile() creates Runnable
- .invoke() just like LCEL
- Mermaid visualization

**Example output:**
```
STEP 1: Draft Test Cases
  Generating tests for 'User login with email and password'
  Generated 2 positive test cases

STEP 2: Validate Test Cases
  Validating 2 test cases...
  Result: ⚠️ INCOMPLETE - Need negative test cases

FINAL STATE:
  test_cases: 2 cases generated
  feedback: Need negative test cases
  retry_count: 1
```

**Run with:** `python 03_first_langgraph_simple.py`
**Duration:** ~1 minute
**LLM calls:** None (uses mock data)

---

### 4️⃣ `04_conditional_edges_and_loops.py` - Self-Correcting Loops
**Concept:** Adding dynamic routing and self-correcting feedback loops

**What it covers:**

**Router Function**
```python
def route_validation_result(state) -> Literal["draft", END]:
    if feedback.startswith("✅"):
        return END  # Done!
    if retry_count >= max_retries:
        return END  # Safety limit
    return "draft"  # Loop back
```

**Conditional Edges**
```python
builder.add_conditional_edges(
    source="validate",
    path=route_validation_result
)
```

**Graph Flow (with loop)**
```
START → draft → validate → [router decides] 
                                ├→ END (if ready)
                                └→ draft (if not ready)
```

**Safety Mechanisms**
1. Application-level: `retry_count` in State
2. Framework-level: `recursion_limit` in config

**Example workflow:**
```
Iteration 1:
  draft: generates 2 positive tests (retry_count = 1)
  validate: sees no negative test → feedback = "Add negative test"
  router: feedback != PASS and retry_count < 3 → goes to draft

Iteration 2:
  draft: adds negative tests (retry_count = 2)
  validate: all criteria met → feedback = "PASS"
  router: feedback == PASS → goes to END
```

**Key concepts:**
- Router function logic
- Conditional edges
- Self-correcting loops
- Two-layer safety (retry_count + recursion_limit)

**Example output:**
```
[Router] Making routing decision...
  Current feedback: ⚠️ INCOMPLETE - Add negative test cases
  Retry count: 1/3
  Decision: 🔄 Loop back to draft for improvement

[draft_tests_node] Attempt #2
  Regenerating tests based on feedback...
  Generated: 3 new test cases (negative/edge cases)

[validate_tests_node]
  Validating 5 test cases...
  Result: ✅ PASS - Comprehensive test suite!

[Router] Making routing decision...
  Current feedback: ✅ PASS - Comprehensive test suite!
  Decision: ✅ Validation PASSED → Go to END
```

**Run with:** `python 04_conditional_edges_and_loops.py`
**Duration:** ~2 minutes
**LLM calls:** None (uses mock data)

---

### 5️⃣ `05_react_agent_simple.py` - ReAct Agent from Scratch
**Concept:** Building a tool-using agent without AgentExecutor

**What it covers:**

**Step 1: Define Tools**
```python
@tool
def check_ticket_status(ticket_id: str) -> str:
    """Fetches current ticket status"""
    ...

@tool
def calculate_coverage(tested_lines: int, total_lines: int) -> float:
    """Calculates test coverage percentage"""
    ...

@tool
def get_test_results(test_id: str) -> str:
    """Retrieves test execution results"""
    ...
```

**Step 2: Bind Tools to LLM**
```python
model = ChatOllama(model="gemma4:latest")
model_with_tools = model.bind_tools(tools)
```

**Step 3: Use MessagesState**
```python
class QAAgentState(MessagesState):
    ticket_id: str
    test_coverage: float
```

**Step 4: Agent Node**
```python
def agent_node(state: QAAgentState) -> dict:
    response = model_with_tools.invoke(state["messages"])
    return {"messages": [response]}
```

**Step 5: Tools Node**
```python
tool_node = ToolNode(tools)  # Automatic tool execution
```

**Step 6: Router**
```python
from langgraph.prebuilt import tools_condition
builder.add_conditional_edges("agent", tools_condition)
```

**Agent Loop**
```
START → agent → [check tool_calls] 
                    ├→ tools → agent (loop back)
                    └→ END (no tools)
```

**Key concepts:**
- @tool decorator (same as LangChain)
- MessagesState for chat
- agent node (LLM + tools)
- ToolNode (pre-built tool executor)
- tools_condition router
- Transparent ReAct loop

**Example output:**
```
[agent_node] Making decision...
  LLM response received
  2 tool calls planned

[tools node] Executing tools...
  • check_ticket_status: QA-101
  • calculate_coverage: 85.0%

[agent_node] Making decision...
  No more tools needed
  Ready to respond to user
```

**Run with:** `python 05_react_agent_simple.py`
**Duration:** ~2 minutes (longer if Ollama processes)
**LLM calls:** Yes, calls Ollama gemma4:latest (uses mock fallback if unavailable)

---

### 6️⃣ `06_streaming_and_observability.py` - Real-Time Monitoring
**Concept:** Monitoring graph execution and understanding observability

**What it covers:**

**Part 1: stream_mode="updates"**
- Emits ONLY partial update each node returns
- Smaller payload
- Shows exactly what changed
- Best for understanding node contributions

**Part 2: stream_mode="values"**
- Emits ENTIRE State after each node
- Complete picture at each step
- Larger payload
- Best for understanding full state evolution

**Part 3: Graph Visualization**
```python
mermaid_code = graph.get_graph().draw_mermaid()
png_data = graph.get_graph().draw_mermaid_png()
```

**Part 4: Streaming with Loops**
- Shows how stream captures multiple iterations
- Useful for debugging self-correcting loops

**Part 5: Processing Stream Events**
```python
for event in graph.stream(input_data, stream_mode="updates"):
    for node_name, update in event.items():
        # Custom processing of each node's update
        execution_log.append({"node": node_name, "update": update})
```

**Part 6: Real-World Web API Pattern**
```python
@app.post("/run-agent")
async def run_agent(request):
    async def generate():
        for event in graph.stream(request.data):
            yield json.dumps(event)
    return StreamingResponse(generate())
```

**Key concepts:**
- .invoke() - wait for complete result
- .stream() - get updates as they happen
- stream_mode options (updates vs values)
- Mermaid visualization
- Streaming for observability
- Real-time monitoring patterns

**Example output:**
```
Streaming node updates:

  ▶️  Node 'draft' completed
      Returned update:
        - test_cases: ['Test for User login']
        - retry_count: 1

  ▶️  Node 'validate' completed
      Returned update:
        - feedback: PASS

Notice: Each event shows ONLY what that node returned
```

**Run with:** `python 06_streaming_and_observability.py`
**Duration:** ~2 minutes
**LLM calls:** None (uses mock data)

---

## 📦 `requirements.txt`

Lists all Python packages needed for the demos.

**Key packages:**
- `langchain-core` - Core LangChain abstractions
- `langchain` - Main LangChain library
- `langgraph` - LangGraph framework
- `langchain-ollama` - Ollama integration

**Optional:**
- `graphviz` - For PNG visualization
- `colorama` - For colored terminal output

Install with:
```bash
pip install -r requirements.txt
```

---

## 📘 `commands.md`

Complete guide for setup and execution.

**Sections:**
1. Prerequisites (Python, Ollama)
2. Creating virtual environment
3. Installing requirements
4. Verifying setup
5. Running each demo
6. Running all demos in sequence
7. Troubleshooting common issues
8. Quick reference cheat sheet

---

## 🎯 Learning Path

**Recommended order:**

1. **01_basic_linear_chain.py** (5 min)
   - Understand the problem LangGraph solves

2. **02_state_and_primitives.py** (10 min)
   - Learn the three core primitives

3. **03_first_langgraph_simple.py** (10 min)
   - Build your first working graph

4. **04_conditional_edges_and_loops.py** (15 min)
   - Add self-correcting loops

5. **05_react_agent_simple.py** (20 min)
   - Build a tool-using agent

6. **06_streaming_and_observability.py** (10 min)
   - Monitor and debug your graphs

**Total:** ~70 minutes of hands-on learning

---

## 🔑 Key Concepts by Demo

| Concept | Demo |
|---------|------|
| Why LangGraph | 01 |
| State schema | 02, 03 |
| Nodes | 02, 03 |
| Edges | 03 |
| Reducers | 02 |
| Conditional edges | 04 |
| Self-correcting loops | 04 |
| Tools | 05 |
| MessagesState | 05 |
| Agent architecture | 05 |
| Streaming | 06 |
| Visualization | 06 |

---

## 💡 Tips for Learning

1. **Read comments carefully** - Each file has detailed comments explaining the concepts

2. **Run and modify** - After running each demo, modify the code and re-run to see effects

3. **Print statements** - Each file has generous print statements. Read the terminal output carefully

4. **Start simple** - Demos 1-4 don't need Ollama (use mock data). Start there to understand concepts

5. **Then go real** - Demos 5-6 can use Ollama for real LLM interactions

6. **Visualize** - Run the visualization code to see your graph structure

7. **Stream everything** - In production, always use `.stream()` for monitoring

---

## 🚀 Next Steps After Day 1

After completing all 6 demos:

1. **Modify and Experiment**
   - Change state fields
   - Add new nodes
   - Create new tools

2. **Combine Concepts**
   - Add loops to agent (Demo 4 + 5)
   - Add streaming to self-correcting loop (Demo 4 + 6)

3. **Day 2 Preparation**
   - Persistence (saving/loading state)
   - Memory management
   - Human-in-the-loop approval

4. **Production Patterns**
   - Error handling
   - Logging and monitoring
   - Cost optimization

---

## 📚 Additional Resources

- **LangGraph Documentation:** https://langchain-ai.github.io/langgraph/
- **LangChain Documentation:** https://python.langchain.com/
- **Ollama Documentation:** https://ollama.ai/
- **Python Virtual Environments:** https://docs.python.org/3/tutorial/venv.html

---

## ❓ Questions?

Each demo file has:
- Detailed comments explaining concepts
- Print statements showing each step
- Example outputs in the docstrings
- Learning objectives at the top

If stuck:
1. Read the comments in the Python file
2. Check the terminal output carefully
3. See commands.md Troubleshooting section
4. Review the slide deck (day_1_langgraph_fundamentals_slides.md)

---

**Happy Learning! 🎉**

You now have everything needed to master LangGraph fundamentals on Day 1!
