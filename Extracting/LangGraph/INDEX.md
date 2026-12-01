# 📚 LangGraph Day 1 - Complete Workshop Index

## 🎯 Workshop Overview

This is a **complete, hands-on workshop** teaching LangGraph fundamentals through **6 executable Python demonstrations**.

**What You Get:**
- ✅ 6 fully commented Python demo files
- ✅ Working code that runs immediately (uses Ollama - free, no API keys)
- ✅ Complete setup guide
- ✅ Comprehensive documentation
- ✅ Progressive learning from basic to advanced

**Total Learning Time:** ~70 minutes

---

## 📋 Files in This Workshop

### 🐍 Python Demo Files (Executable Code)

| # | File | Size | Topic | Duration |
|---|------|------|-------|----------|
| 1 | [`01_basic_linear_chain.py`](01_basic_linear_chain.py) | 8.1K | Why LangGraph? | 2 min |
| 2 | [`02_state_and_primitives.py`](02_state_and_primitives.py) | 14K | State, Nodes, Reducers | 2 min |
| 3 | [`03_first_langgraph_simple.py`](03_first_langgraph_simple.py) | 12K | Build First Graph | 1 min |
| 4 | [`04_conditional_edges_and_loops.py`](04_conditional_edges_and_loops.py) | 13K | Loops & Routing | 2 min |
| 5 | [`05_react_agent_simple.py`](05_react_agent_simple.py) | 16K | ReAct Agent | 2 min |
| 6 | [`06_streaming_and_observability.py`](06_streaming_and_observability.py) | 14K | Streaming & Monitoring | 2 min |

### 📘 Documentation Files

| File | Purpose | Size |
|------|---------|------|
| [`README.md`](README.md) | Main overview & guide | 12K |
| [`QUICK_START.md`](QUICK_START.md) | 5-minute setup | 2.4K |
| [`commands.md`](commands.md) | Detailed setup & commands | 8.0K |
| [`summary.md`](summary.md) | File descriptions & details | 15K |
| [`requirements.txt`](requirements.txt) | Python dependencies | 434B |

---

## 🚀 START HERE

### For Impatient People: 5-Minute Quick Start

```bash
cd /Users/mparekh/Documents/workspace/2026-AI-Accelerator-B2/LangGraph

# Setup
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Run first demo
python 01_basic_linear_chain.py
```

👉 See [`QUICK_START.md`](QUICK_START.md) for details

### For Thorough People: Complete Setup Guide

👉 See [`commands.md`](commands.md) for step-by-step instructions

### For Curious People: Learn About the Files

👉 See [`summary.md`](summary.md) for detailed descriptions of each file

---

## 📖 The 6 Demonstrations Explained

### Demo 1: Why LangGraph? 
**File:** `01_basic_linear_chain.py`

**Problem:** LCEL chains flow in one direction. What happens when validation fails?

**What You Learn:**
- Why LCEL is insufficient for complex workflows
- The manual retry loop problem
- How state gets scattered across code
- **Why LangGraph exists**

**Key Insight:** Linear pipelines can't loop. LangGraph adds cycles.

---

### Demo 2: State, Nodes, and Reducers
**File:** `02_state_and_primitives.py`

**Core Concept:** Every LangGraph has 3 things: State, Nodes, and Edges

**What You Learn:**
- **State:** Shared whiteboard (TypedDict)
- **Nodes:** Functions that do work `(state) → dict`
- **Reducers:** Control how data merges (operator.add, add_messages)
- The "overwrite trap" and how to avoid it

**Key Insight:** Reducers prevent data loss when appending to lists.

---

### Demo 3: Your First LangGraph
**File:** `03_first_langgraph_simple.py`

**Goal:** Build a complete working LangGraph

**What You Learn:**
- Create StateGraph with State schema
- Add nodes and edges
- Compile into a Runnable
- Invoke like LCEL chains
- Visualize with Mermaid diagrams

**Key Insight:** A LangGraph is a DAG with explicit state management.

---

### Demo 4: Self-Correcting Loops
**File:** `04_conditional_edges_and_loops.py`

**Goal:** Add dynamic routing and retry logic

**What You Learn:**
- Router functions decide next node
- Conditional edges for branching
- Self-correcting loops (refine until satisfied)
- Two-layer safety: retry_count + recursion_limit

**Key Insight:** Loops let workflows refine output until quality is met.

---

### Demo 5: Building a ReAct Agent
**File:** `05_react_agent_simple.py`

**Goal:** Replace AgentExecutor with transparent LangGraph

**What You Learn:**
- Defining tools with @tool
- Binding tools to LLM
- MessagesState for chat history
- Agent node (LLM with tools)
- ToolNode (auto tool execution)
- tools_condition router

**Key Insight:** An agent is just: LLM → tools → LLM loop

---

### Demo 6: Streaming and Observability
**File:** `06_streaming_and_observability.py`

**Goal:** Monitor execution in real-time

**What You Learn:**
- `.invoke()` vs `.stream()`
- stream_mode="updates" (what changed)
- stream_mode="values" (full state)
- Graph visualization (Mermaid)
- Real-time monitoring for production

**Key Insight:** Streaming lets you see what your graph does at each step.

---

## 🎓 Learning Outcomes by Demo

After each demo, you'll understand:

| Demo | What You'll Know |
|------|------------------|
| 1 | Why we need LangGraph |
| 2 | The three core primitives |
| 3 | How to build a simple graph |
| 4 | How to add loops and branching |
| 5 | How to build autonomous agents |
| 6 | How to monitor and debug |

---

## 💾 File Sizes & Line Counts

```
01_basic_linear_chain.py          8.1K  (280 lines)
02_state_and_primitives.py       14K    (450 lines)
03_first_langgraph_simple.py     12K    (400 lines)
04_conditional_edges_and_loops.py 13K    (430 lines)
05_react_agent_simple.py         16K    (550 lines)
06_streaming_and_observability.py 14K    (470 lines)
                                 ─────
TOTAL                            77K   (~2,580 lines of well-commented code)
```

**Documentation:**
```
README.md        12K  (Comprehensive overview)
commands.md      8.0K (Step-by-step setup)
summary.md       15K  (Detailed descriptions)
QUICK_START.md   2.4K (5-minute guide)
                 ────
TOTAL            37K  (Complete documentation)
```

---

## 🔄 Recommended Learning Path

```
1. Read QUICK_START.md (5 min)
   ↓
2. Set up environment (5 min)
   ↓
3. Run 01_basic_linear_chain.py (2 min)
   ↓
4. Run 02_state_and_primitives.py (2 min)
   ↓
5. Run 03_first_langgraph_simple.py (1 min)
   ↓
6. Run 04_conditional_edges_and_loops.py (2 min)
   ↓
7. Set up Ollama
   ↓
8. Run 05_react_agent_simple.py (2 min)
   ↓
9. Run 06_streaming_and_observability.py (2 min)
   ↓
10. Review all code comments (30 min)
   ↓
11. Modify and experiment (30 min)
```

**Total: ~90 minutes (including reflection time)**

---

## 🛠️ Technical Stack

| Component | Purpose | Why? |
|-----------|---------|------|
| Python 3.9+ | Programming language | Modern, widely used |
| LangChain | LLM framework | Industry standard |
| LangGraph | Graph orchestration | Main focus of workshop |
| Ollama | Local LLM | No API keys needed |
| gemma4:latest | LLM model | Fast, capable enough |

**No cloud services required** - Everything runs locally!

---

## ✅ Prerequisites

Before starting:

1. **Python 3.9+** installed
   ```bash
   python --version
   ```

2. **Ollama installed** (for Demo 5+)
   - Download: https://ollama.ai
   - Run: `ollama pull gemma4:latest`

3. **Basic Python knowledge**
   - Functions, dictionaries, lists
   - For loops and if statements

4. **LangChain familiarity** (helpful but not required)

---

## 🎯 Key Concepts Covered

| Concept | Demo | Explanation |
|---------|------|-------------|
| DAG (Directed Acyclic Graph) | 1 | LCEL is one-way |
| Cycle | 1 | LangGraph adds loops |
| State (TypedDict) | 2 | Shared data |
| Node | 2 | Worker function |
| Edge | 3 | Connection |
| Reducer | 2 | Merge control |
| START/END | 3 | Virtual nodes |
| add_node() | 3 | Register worker |
| add_edge() | 3 | Connect nodes |
| compile() | 3 | Create Runnable |
| Conditional Edge | 4 | Dynamic routing |
| Router Function | 4 | Decide next node |
| Retry Loop | 4 | Self-correction |
| retry_count | 4 | Soft limit |
| recursion_limit | 4 | Hard limit |
| @tool | 5 | Define tool |
| bind_tools() | 5 | Give LLM tools |
| MessagesState | 5 | Chat state |
| ToolNode | 5 | Auto tool exec |
| tools_condition | 5 | Tool router |
| .stream() | 6 | Real-time updates |
| stream_mode | 6 | Update type |
| Mermaid | 6 | Graph diagram |

---

## 🎁 What Makes This Workshop Special

✨ **Features:**

- ✅ **No Magic** - You build everything from scratch
- ✅ **Well-Commented** - Every line explained
- ✅ **Progressive** - Simple to complex
- ✅ **Hands-On** - 6 runnable demos
- ✅ **Practical** - QA use cases
- ✅ **Free** - Uses Ollama (no API keys)
- ✅ **Production-Ready** - Real patterns

---

## 🚀 Getting Started

### Quickest Way (Copy-Paste Ready)

**Terminal 1 - Setup:**
```bash
cd /Users/mparekh/Documents/workspace/2026-AI-Accelerator-B2/LangGraph
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

**Terminal 1 - Run Demo:**
```bash
python 01_basic_linear_chain.py
```

**If you need Ollama (for Demo 5):**
```bash
# Terminal 2
ollama serve
```

---

## 📞 Help & Support

| Question | Where to Find Answer |
|----------|---------------------|
| How do I set up? | [`QUICK_START.md`](QUICK_START.md) |
| What commands do I run? | [`commands.md`](commands.md) |
| What's in each file? | [`summary.md`](summary.md) |
| General overview? | [`README.md`](README.md) |
| Something's broken | [`commands.md`](commands.md) → Troubleshooting |

---

## 🎓 After You Finish

**Next Steps:**

1. ✅ Read all code comments thoroughly
2. ✅ Modify each demo (change variable names, logic, etc.)
3. ✅ Combine patterns (merge concepts from different demos)
4. ✅ Build your own graph (apply to your use case)
5. ✅ Day 2 preparation (Persistence, Memory, Human-in-the-Loop)

**Advanced:**
- Multi-agent architectures
- Streaming to web frontends
- Persistent memory
- Human approval loops
- Error recovery

---

## 📈 Progression

```
Easy
├─ Demo 1: Understand problem (conceptual)
├─ Demo 2: Learn primitives (conceptual)
├─ Demo 3: Build simple graph (hands-on)
├─ Demo 4: Add loops (hands-on)
├─ Demo 5: Build agent (integration)
└─ Demo 6: Monitor execution (integration)
Hard
```

---

## 💡 Tips for Success

| Tip | Why? |
|-----|------|
| Read comments first | They explain the "why" |
| Run demos in order | Each builds on previous |
| Read output carefully | Print statements show execution |
| Modify and experiment | Deepens understanding |
| Don't skip demos | Each teaches important concepts |
| Start without Ollama | Demos 1-4 work without it |

---

## 🏁 Final Checklist

Before claiming you've completed the workshop:

- [ ] All files downloaded/accessible
- [ ] Virtual environment created and activated
- [ ] Requirements installed (`pip install -r requirements.txt`)
- [ ] Demo 1 runs without errors
- [ ] Demo 2 runs without errors
- [ ] Demo 3 runs without errors
- [ ] Demo 4 runs without errors
- [ ] Ollama installed (`ollama pull gemma4:latest`)
- [ ] Demo 5 runs without errors
- [ ] Demo 6 runs without errors
- [ ] All code comments read
- [ ] One demo modified and re-run
- [ ] At least one Mermaid graph generated

---

## 🎉 You're Ready!

```bash
source venv/bin/activate
python 01_basic_linear_chain.py
```

**Welcome to the LangGraph Workshop!**

---

## 📊 Statistics

- **Total Files Created:** 11
- **Total Code:** 77 KB
- **Total Documentation:** 37 KB
- **Total Workshop:** 114 KB
- **Line of Code:** ~2,580
- **Line of Documentation:** ~3,000+
- **Learning Time:** 70-90 minutes
- **Demos:** 6
- **Concepts Covered:** 30+

---

**Version:** Day 1 Fundamentals (Complete)  
**Status:** ✅ Ready for participants  
**Last Updated:** November 21, 2024

---

**Happy Learning! 🚀 Let's build amazing AI applications with LangGraph!**
