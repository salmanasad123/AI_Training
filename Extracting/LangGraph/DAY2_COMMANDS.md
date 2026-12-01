# LangGraph Day 2 - Setup and Execution Commands

This document contains all commands needed to run the Day 2 advanced demos.

> **Note:** Day 2 builds on Day 1. If you haven't completed Day 1 yet, start with `commands.md` first.

---

## Prerequisites

Verify you have completed Day 1 setup:

- ✓ Python 3.9+ installed
- ✓ Virtual environment created
- ✓ Requirements installed (`pip install -r requirements.txt`)
- ✓ Ollama installed with `gemma4:latest` model

---

## Step 1: Verify Virtual Environment

Before running any demos, activate the virtual environment:

### macOS / Linux

```bash
# Navigate to the LangGraph directory
cd /Users/mparekh/Documents/workspace/2026-AI-Accelerator-B2/LangGraph

# Activate the virtual environment
source venv/bin/activate

# Verify activation (should see (venv) in prompt)
echo $VIRTUAL_ENV
```

### Windows (PowerShell)

```powershell
# Navigate to the LangGraph directory
cd C:\path\to\LangGraph

# Activate the virtual environment
.\venv\Scripts\Activate.ps1

# Verify activation
$env:VIRTUAL_ENV
```

### Windows (Command Prompt)

```cmd
# Navigate to the LangGraph directory
cd C:\path\to\LangGraph

# Activate the virtual environment
venv\Scripts\activate.bat

# Verify activation
echo %VIRTUAL_ENV%
```

---

## Step 2: Verify Ollama is Running

Day 2 demos use Ollama for LLM calls (or mock data if unavailable).

```bash
# Test connection to Ollama
curl http://localhost:11434/api/tags

# If this fails, start Ollama in a separate terminal:
ollama serve
```

---

## Step 3: Run Each Day 2 Demo

**Important:** Always ensure your virtual environment is activated first.

### Demo 7: Persistence and Memory (State Checkpointing)

```bash
python 07_persistence_and_memory.py
```

**What to expect:**
- Understanding MemorySaver for saving State checkpoints
- Using `thread_id` to isolate conversations
- Multi-turn memory: each invoke() continues from last checkpoint
- `get_state()`: Retrieve current state at latest checkpoint
- `get_state_history()`: Travel back in time through all checkpoints
- **Duration:** ~3 minutes
- **Learning:** Foundation for all other Day 2 patterns
- **Interactive:** Multiple continue prompts for step-by-step learning

---

### Demo 8: Human-in-the-Loop Workflows

```bash
python 08_human_in_the_loop.py
```

**What to expect:**
- Using `interrupt()` to pause graph execution and ask for approval
- Using `Command(resume=value)` to continue with human input
- **Critical Rule:** Interrupt FIRST, side effects AFTER
- **Three HITL Patterns:**
  1. Approve/Reject gate (yes/no decisions)
  2. Review & Edit payload (humans modify values)
  3. Clarification questions (ask for missing info)
- **Duration:** ~3 minutes
- **Use cases:** Jira creation, test triggering, Slack posting
- **Interactive:** Demonstrates interrupt() workflow

---

### Demo 9: Multi-Agent Supervisor Architecture

```bash
python 09_multi_agent_supervisor.py
```

**What to expect:**
- Central coordinator routing work to specialized agents
- Using `Command(goto=node_name)` for intelligent routing
- Using `Command(update=dict)` to merge worker results
- Stateful routing based on workflow completion status
- **Multi-Agent Example:** Test Designer → Automation Engineer → QA Reviewer
- **Key Pattern:** Worker → Supervisor → Next Worker loop
- **Accumulation:** Using `operator.add` to collect outputs
- **Duration:** ~3 minutes
- **Different from:** Supervisor is sequential; Send() is parallel (Demo 10)

---

### Demo 10: Parallel Execution with Send()

```bash
python 10_parallel_fanout.py
```

**What to expect:**
- Using `Send()` to spawn N parallel task branches
- Reducers: Why they're required for parallel workers
- Example: Run 5 test suites concurrently instead of sequentially
- **Performance:** 5 sequential @ 2s each = 10s total
  vs. 5 parallel @ 2s each = 2s total
- **Key Pattern:** Send() for identical/similar tasks at scale
- **State Merging:** How `operator.add` concatenates worker results
- **Duration:** ~3 minutes
- **Difference:** Send() = parallel; Supervisor (Demo 9) = sequential

---

### Demo 11: Production Patterns

```bash
python 11_production_patterns.py
```

**What to expect:**
- **5 Critical Production Patterns:**
  1. **Streaming Modes:** `stream_mode="updates"` vs `"values"` vs `"debug"`
  2. **Error Handling:** `handle_tool_errors=True`, graceful degradation
  3. **Token Budgeting:** Trim message history to control costs
  4. **LangSmith Integration:** 3 env vars for automatic tracing
  5. **Recursion Limits:** Prevent infinite loops in buggy code
- **Learning:** Production readiness checklist
- **Duration:** ~3 minutes
- **Practical:** Every production system needs these patterns

---

### Demo 12: Integration Testing Multi-Agent Workflows

```bash
python 12_integration_testing.py
```

**What to expect:**
- Testing strategy: Unit → Integration → End-to-End
- Mock-based testing: Fast, deterministic, no external APIs
- Using MemorySaver to inspect state at any checkpoint
- Testing scenarios:
  1. Happy path (everything works)
  2. Checkpoint inspection (verify state transitions)
  3. Recovery from checkpoint (resume after interruption)
  4. Failure simulation (error handling)
  5. State accumulation (audit trails)
- **Duration:** ~3 minutes
- **Learning:** How to build confidence in complex workflows

---

## Running All Day 2 Demos in Sequence

```bash
# Run all 6 Day 2 demos in order
python 07_persistence_and_memory.py && echo "✓ Demo 7 complete" && sleep 1
python 08_human_in_the_loop.py && echo "✓ Demo 8 complete" && sleep 1
python 09_multi_agent_supervisor.py && echo "✓ Demo 9 complete" && sleep 1
python 10_parallel_fanout.py && echo "✓ Demo 10 complete" && sleep 1
python 11_production_patterns.py && echo "✓ Demo 11 complete" && sleep 1
python 12_integration_testing.py && echo "✓ Demo 12 complete"

echo "✅ All Day 2 demos complete!"
```

---

## Running All Demos (Day 1 + Day 2)

```bash
# Run all 12 demos
echo "Starting Day 1 demos..."
python 01_basic_linear_chain.py && sleep 1
python 02_state_and_primitives.py && sleep 1
python 03_first_langgraph_simple.py && sleep 1
python 04_conditional_edges_and_loops.py && sleep 1
python 05_react_agent_simple.py && sleep 1
python 06_streaming_and_observability.py && sleep 1

echo "Starting Day 2 demos..."
python 07_persistence_and_memory.py && sleep 1
python 08_human_in_the_loop.py && sleep 1
python 09_multi_agent_supervisor.py && sleep 1
python 10_parallel_fanout.py && sleep 1
python 11_production_patterns.py && sleep 1
python 12_integration_testing.py

echo "✅ All 12 demos complete! You're a LangGraph expert!"
```

---

## Troubleshooting

### Issue: `ModuleNotFoundError: No module named 'langgraph'`

**Solution:** Verify virtual environment is activated:

```bash
# Check activation
echo $VIRTUAL_ENV  # macOS/Linux
# or
echo %VIRTUAL_ENV%  # Windows

# If empty, activate:
source venv/bin/activate  # macOS/Linux
# or
.\venv\Scripts\activate  # Windows

# Reinstall requirements
pip install -r requirements.txt
```

---

### Issue: Demos pause at `input("\n👉 Press ENTER to continue...")`

**This is intentional!** Each demo has interactive continue prompts.

- **Press ENTER** to proceed through each section
- Allows time to read explanations
- Shows concepts step-by-step
- Recommended for learning

If you want to run non-interactively:

```bash
# Pipe ENTER through stdin
python 07_persistence_and_memory.py < /dev/null  # macOS/Linux

# Windows PowerShell
Get-Content /dev/null | python 07_persistence_and_memory.py
```

---

### Issue: `ConnectionError` when calling Ollama

**This is not critical.** Demos fall back to mock data.

- Day 2 demos don't require LLM calls for core concepts
- Mock data is used for demonstration
- If you want to use real LLM:

```bash
# In separate terminal, start Ollama:
ollama serve

# Then run demo:
python 08_human_in_the_loop.py
```

---

### Issue: `RecursionError: maximum recursion depth exceeded`

**Unlikely but possible if you modify demos.**

Verify `recursion_limit` is set when compiling:

```python
graph = builder.compile(
    checkpointer=memory,
    recursion_limit=50  # Must be present
)
```

---

## Environment Variables for LangSmith

To enable automatic tracing (Demo 11 covers this):

### macOS / Linux

```bash
# Set environment variables
export LANGCHAIN_TRACING_V2=true
export LANGCHAIN_API_KEY="<your-api-key>"
export LANGCHAIN_PROJECT="langgraph-day2"

# Then run demo
python 11_production_patterns.py
```

### Windows (PowerShell)

```powershell
$env:LANGCHAIN_TRACING_V2="true"
$env:LANGCHAIN_API_KEY="<your-api-key>"
$env:LANGCHAIN_PROJECT="langgraph-day2"

python 11_production_patterns.py
```

### Windows (Command Prompt)

```cmd
set LANGCHAIN_TRACING_V2=true
set LANGCHAIN_API_KEY=<your-api-key>
set LANGCHAIN_PROJECT=langgraph-day2

python 11_production_patterns.py
```

---

## Next Steps After Day 2

1. **Review Summary:** Read `DAY2_SUMMARY.md` for detailed file descriptions
2. **Experiment:** Modify demos to deepen understanding
3. **Practice:** Try combining patterns from different demos
4. **Build:** Create your own workflows using these patterns
5. **Day 3:** Advanced topics (custom nodes, subgraphs, etc.)

---

## Learning Path Recommendation

### For Beginners

1. Day 1: Foundation (demos 01-06)
2. Day 2 Part 1: Persistence & HITL (demos 07-08)
3. Day 2 Part 2: Multi-Agent (demos 09-10)
4. Day 2 Part 3: Production (demos 11-12)

### For Quick Review

1. Skip Day 1 if familiar with LangGraph basics
2. Start with Demo 07 (persistence foundation)
3. Focus on Demo 09-10 (most valuable patterns)
4. Review Demo 11 for production checklist

### For Deep Learning

1. Run each demo multiple times
2. Read all comments carefully
3. Modify demos to test understanding
4. Use debugger to step through code
5. Try implementing with your own use cases

---

## Quick Reference - Commands Cheat Sheet

```bash
# Activate virtual environment (macOS/Linux)
source venv/bin/activate

# Activate virtual environment (Windows)
.\venv\Scripts\activate

# Install/update requirements
pip install -r requirements.txt

# Run specific demo
python 07_persistence_and_memory.py
python 08_human_in_the_loop.py
python 09_multi_agent_supervisor.py
python 10_parallel_fanout.py
python 11_production_patterns.py
python 12_integration_testing.py

# Start Ollama (if needed)
ollama serve

# Deactivate virtual environment
deactivate

# Run all demos non-interactively (macOS/Linux)
python 07_persistence_and_memory.py < /dev/null && \
python 08_human_in_the_loop.py < /dev/null && \
# ... etc
```

---

## Support

For issues or questions:

1. Check **Troubleshooting** section above
2. Verify virtual environment: `echo $VIRTUAL_ENV`
3. Check requirements: `pip list | grep langgraph`
4. Review LangGraph docs: https://langchain-ai.github.io/langgraph/
5. Review LangChain docs: https://python.langchain.com/

---

## Demo Completion Tracking

Use this checklist to track your progress:

```
Day 2 Demos:
☐ 07: Persistence and Memory
☐ 08: Human-in-the-Loop
☐ 09: Multi-Agent Supervisor
☐ 10: Parallel Fanout
☐ 11: Production Patterns
☐ 12: Integration Testing

Completion Date: ___________
```

---

Good luck! 🚀 You're learning advanced LangGraph patterns!
