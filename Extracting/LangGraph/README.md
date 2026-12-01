# LangGraph Day 1 - Fundamentals Hands-On Workshop

Welcome to the LangGraph Day 1 hands-on demonstration! This workshop covers all concepts from the slide deck with practical, working Python code.

## 🎯 Workshop Overview

This repository contains **6 complete Python demonstrations** that teach you LangGraph from scratch, starting from "why we need it" all the way to building production-ready agents.

**Total Duration:** ~70 minutes of hands-on learning

**Prerequisite Knowledge:**
- Basic Python programming (functions, dictionaries, lists)
- Familiarity with LangChain basics (optional but helpful)
- Understanding of LLMs and prompting (covered in earlier modules)

---

## 📚 The 6 Demonstrations

### Demo 1: Why LangGraph? (5 min)
📄 **File:** [`01_basic_linear_chain.py`](01_basic_linear_chain.py)

**Key Learning:** Understand why LCEL pipelines (DAGs) can't handle loops and retry logic.

Learn about:
- LCEL limitations (one-way flow)
- Manual retry loops (messy code)
- State fragmentation problem

**Run:** `python 01_basic_linear_chain.py`

---

### Demo 2: State, Nodes, and Reducers (10 min)
📄 **File:** [`02_state_and_primitives.py`](02_state_and_primitives.py)

**Key Learning:** Master the three core primitives that make LangGraph work.

Learn about:
- **State:** Shared whiteboard (TypedDict)
- **Nodes:** Worker functions that do the work
- **Reducers:** Control how data merges (operator.add, add_messages)

**Run:** `python 02_state_and_primitives.py`

---

### Demo 3: Your First LangGraph (10 min)
📄 **File:** [`03_first_langgraph_simple.py`](03_first_langgraph_simple.py)

**Key Learning:** Build your first working LangGraph application.

Learn about:
- Creating a StateGraph
- Adding nodes with `add_node()`
- Connecting edges with `add_edge()`
- Compiling and invoking like LCEL chains
- Visualizing with Mermaid diagrams

**Run:** `python 03_first_langgraph_simple.py`

---

### Demo 4: Self-Correcting Loops (15 min)
📄 **File:** [`04_conditional_edges_and_loops.py`](04_conditional_edges_and_loops.py)

**Key Learning:** Add dynamic routing and loops to your graphs.

Learn about:
- Router functions (decide next node based on State)
- Conditional edges (`add_conditional_edges()`)
- Self-correcting feedback loops
- Safety mechanisms (retry_count + recursion_limit)

**Run:** `python 04_conditional_edges_and_loops.py`

---

### Demo 5: Building a ReAct Agent (20 min)
📄 **File:** [`05_react_agent_simple.py`](05_react_agent_simple.py)

**Key Learning:** Replace `AgentExecutor` with transparent LangGraph.

Learn about:
- Defining tools with `@tool` decorator
- Binding tools to LLM
- MessagesState for chat history
- Agent node (LLM decision-making)
- ToolNode (automatic tool execution)
- tools_condition router

**Run:** `python 05_react_agent_simple.py`

---

### Demo 6: Streaming and Observability (10 min)
📄 **File:** [`06_streaming_and_observability.py`](06_streaming_and_observability.py)

**Key Learning:** Monitor and debug graph execution in real-time.

Learn about:
- `.invoke()` vs `.stream()`
- stream_mode="updates" (what changed)
- stream_mode="values" (full state)
- Graph visualization (console diagram and Mermaid; optional PNG example)
- Real-time monitoring for production

**Run:** `python 06_streaming_and_observability.py`

---

## 🚀 Quick Start

### Step 1: Setup (5 minutes)

```bash
# Navigate to the LangGraph directory
cd /Users/mparekh/Documents/workspace/2026-AI-Accelerator-B2/LangGraph

# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate  # macOS/Linux
# or
.\venv\Scripts\activate   # Windows

# Install dependencies
pip install -r requirements.txt
```

### Step 2: Run First Demo

```bash
python 01_basic_linear_chain.py
```

You should see detailed output explaining LCEL limitations and why LangGraph exists.

### Step 3: Run All Demos in Sequence

```bash
python 01_basic_linear_chain.py
python 02_state_and_primitives.py
python 03_first_langgraph_simple.py
python 04_conditional_edges_and_loops.py
python 05_react_agent_simple.py
python 06_streaming_and_observability.py
```

---

## 📋 Important Files

| File | Purpose |
|------|---------|
| `01_basic_linear_chain.py` | Why LangGraph matters |
| `02_state_and_primitives.py` | Core concepts (State, Nodes, Reducers) |
| `03_first_langgraph_simple.py` | First working graph |
| `04_conditional_edges_and_loops.py` | Loops and routing |
| `05_react_agent_simple.py` | Building agents |
| `06_streaming_and_observability.py` | Real-time monitoring |
| **`commands.md`** | 📘 **Complete setup guide** |
| **`summary.md`** | 📘 **Detailed file descriptions** |
| `requirements.txt` | Python dependencies |
| `README.md` | This file |

---

## ✅ Prerequisites

Before starting, ensure you have:

1. **Python 3.9+**
   ```bash
   python --version
   # Should output: Python 3.9.x or higher
   ```

2. **Ollama installed** (for Demo 5)
   - Download: https://ollama.ai
   - Pull model: `ollama pull gemma4:latest`
   - Verify: `ollama list`

3. **Git** (optional, for version control)

---

## 🛠️ Installation

### For macOS/Linux:

```bash
# 1. Navigate to directory
cd /Users/mparekh/Documents/workspace/2026-AI-Accelerator-B2/LangGraph

# 2. Create virtual environment
python3 -m venv venv

# 3. Activate virtual environment
source venv/bin/activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. Verify installation
python -c "import langgraph; print('✓ LangGraph ready!')"
```

### For Windows (PowerShell):

```powershell
# 1. Navigate to directory
cd C:\path\to\LangGraph

# 2. Create virtual environment
python -m venv venv

# 3. Activate virtual environment
.\venv\Scripts\Activate.ps1

# 4. Install dependencies
pip install -r requirements.txt

# 5. Verify installation
python -c "import langgraph; print('✓ LangGraph ready!')"
```

---

## 📖 How to Use This Workshop

### Recommended Approach:

1. **Read the code comments first** - Each file has detailed comments explaining every concept
2. **Run the demo** - Execute the Python file and read the output carefully
3. **Understand the output** - Each demo prints step-by-step execution
4. **Experiment** - Modify the code and run again to see effects
5. **Move to next demo** - Build knowledge progressively

### For Visual Learners:

- Each demo file has ASCII diagrams showing graph structure
- Demo 3 and 6 show how to generate Mermaid diagrams
- Read the slide deck: `day_1_langgraph_fundamentals_slides.md`

### For Hands-On Learners:

1. Run all demos first to see them work
2. Go back and modify each one
3. Try building your own graph based on the patterns

---

## 🔧 Customization Guide

### Using a Different LLM Model

In `05_react_agent_simple.py`, change:

```python
# From:
model = ChatOllama(model="gemma4:latest")

# To:
model = ChatOllama(model="phi")  # Faster but less capable
# or
model = ChatOllama(model="mistral")  # More capable
```

Pull models with: `ollama pull model-name`

### Using OpenAI Instead of Ollama

```python
# Instead of:
from langchain_ollama import ChatOllama
model = ChatOllama(model="gemma4:latest")

# Use:
from langchain_openai import ChatOpenAI
model = ChatOpenAI(model="gpt-4o-mini", api_key="YOUR_KEY")
```

---

## 🐛 Troubleshooting

### "ModuleNotFoundError: No module named 'langgraph'"

```bash
# Check if virtual environment is activated (look for (venv) in prompt)
source venv/bin/activate  # macOS/Linux

# Reinstall
pip install -r requirements.txt
```

### "ConnectionError" when running Demo 5

Ollama is not running:

```bash
# Terminal 1: Start Ollama
ollama serve

# Terminal 2: Run your demo
python 05_react_agent_simple.py
```

### Slow performance

This is normal for large models. Options:

1. Use a smaller model: `ollama pull phi`
2. Wait for Ollama to process (first run is slower)
3. Use OpenAI API for faster responses

### Console graph diagram is unavailable

The console diagram uses `grandalf`, included in `requirements.txt`. If it is missing:

```bash
pip install grandalf
```

The PNG example uses an online renderer by default and sends it the Mermaid graph definition.

See `commands.md` for more troubleshooting help.

---

## 💡 Key Concepts Summary

| Concept | File | Explanation |
|---------|------|-------------|
| Why LangGraph | 01 | LCEL can't loop; LangGraph can |
| State (TypedDict) | 02, 03 | Shared whiteboard for all nodes |
| Nodes | 02, 03 | Functions that do work |
| Edges | 03 | Connections between nodes |
| Reducers | 02 | Control how data merges |
| Conditional Edges | 04 | Dynamic routing (if/else) |
| Self-Correcting Loops | 04 | Keep refining until satisfied |
| Tools | 05 | Functions the agent can call |
| MessagesState | 05 | Built-in state for chat |
| Agent Architecture | 05 | LLM + Tools loop |
| Streaming | 06 | Real-time execution monitoring |
| Visualization | 06 | Graph diagrams (Mermaid) |

---

## 📊 Concept Flow

```
Demo 1: Problem
   ↓
Demo 2: Solution (the parts)
   ↓
Demo 3: Put it together (simple)
   ↓
Demo 4: Make it smart (loops)
   ↓
Demo 5: Make it autonomous (agents)
   ↓
Demo 6: Monitor and debug (observability)
```

---

## 🎓 Learning Outcomes

After completing this workshop, you will understand:

✅ Why LangGraph exists and when to use it  
✅ The three core primitives: State, Nodes, Edges  
✅ How reducers prevent data loss  
✅ How to build linear graphs  
✅ How to add conditional routing and loops  
✅ How to build transparent ReAct agents  
✅ How to monitor graph execution with streaming  
✅ How to visualize graph architecture  

---

## 🚀 Next Steps

After completing Day 1:

1. **Review code thoroughly** - Re-read and understand every detail
2. **Modify the demos** - Change logic, add nodes, create new tools
3. **Combine concepts** - Mix patterns from different demos
4. **Build your own** - Create a graph for your use case
5. **Day 2 preparation** - Persistence, Memory, Human-in-the-Loop

---

## 📚 Additional Resources

| Resource | Link |
|----------|------|
| LangGraph Docs | https://langchain-ai.github.io/langgraph/ |
| LangChain Docs | https://python.langchain.com/ |
| Ollama | https://ollama.ai/ |
| Python Docs | https://docs.python.org/3/ |

---

## 👨‍🏫 Teaching Style

Each Python file uses:

- **Detailed comments** - Explaining every line of code
- **Print statements** - Showing execution step-by-step
- **Simple patterns** - No advanced Python tricks
- **Real examples** - Based on QA workflows
- **Learning objectives** - Clear goals at the top

We avoid:
- ❌ Jargon without explanation
- ❌ Advanced Python features
- ❌ Cryptic one-liners
- ❌ Implicit magic

---

## 📞 Support

If you get stuck:

1. **Read the comments** in the Python file
2. **Check the terminal output** carefully
3. **Review commands.md** troubleshooting section
4. **Look at summary.md** for detailed descriptions
5. **Re-read the slide deck** for conceptual help

---

## ✨ What Makes This Workshop Special

✓ **No magic** - You build everything from scratch, understanding each piece  
✓ **Hands-on** - 6 runnable demos, not slides  
✓ **Progressive** - Builds from simple to complex  
✓ **Practical** - QA use cases you can relate to  
✓ **Well-documented** - Comments explain WHY, not just WHAT  
✓ **Free LLM** - Uses Ollama (no API keys needed)  
✓ **Production-ready** - Patterns you can use in real projects  

---

## 🎉 You're Ready!

```bash
# Activate your environment
source venv/bin/activate  # macOS/Linux

# Run the first demo
python 01_basic_linear_chain.py

# Then follow the progression...
```

**Happy learning! 🚀**

---

**Workshop Version:** Day 1 Fundamentals  
**Last Updated:** November 21, 2024  
**Status:** ✅ Ready for participants  

For questions or updates, refer to `commands.md` and `summary.md`.
