# LangGraph Day 1 - Setup and Execution Commands

This document contains all commands needed to set up the environment and run each demo.

## Prerequisites

Before starting, make sure you have:
- **Python 3.9+** installed (check with `python --version`)
- **Ollama** installed and running (we use `gemma4:latest` model)

### Installing Ollama

1. Download from: https://ollama.ai
2. Install for your operating system
3. Pull the gemma4 model:
   ```bash
   ollama pull gemma4:latest
   ```
4. Verify installation:
   ```bash
   ollama list
   ```

You should see `gemma4:latest` in the output.

---

## Step 1: Create Virtual Environment

A virtual environment isolates Python packages for this project.

### macOS / Linux

```bash
# Navigate to the LangGraph directory
cd /Users/mparekh/Documents/workspace/2026-AI-Accelerator-B2/LangGraph

# Create a virtual environment named 'venv'
python3 -m venv venv

# Activate the virtual environment
source venv/bin/activate

# You should see (venv) at the beginning of your terminal prompt
# Example: (venv) user@machine LangGraph %
```

### Windows (PowerShell)

```powershell
# Navigate to the LangGraph directory
cd C:\path\to\LangGraph

# Create a virtual environment
python -m venv venv

# Activate the virtual environment
.\venv\Scripts\Activate.ps1

# If you get an execution policy error:
# Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Windows (Command Prompt)

```cmd
# Navigate to the LangGraph directory
cd C:\path\to\LangGraph

# Create a virtual environment
python -m venv venv

# Activate the virtual environment
venv\Scripts\activate.bat

# You should see (venv) at the beginning of your command prompt
```

---

## Step 2: Install Requirements

With the virtual environment activated, install all dependencies.

```bash
# Upgrade pip to latest version (recommended)
pip install --upgrade pip

# Install all packages from requirements.txt
pip install -r requirements.txt

# Verify installation
python -c "import langgraph; print(f'LangGraph version: {langgraph.__version__}')"
python -c "import langchain; print(f'LangChain version: {langchain.__version__}')"
```

Expected output:
```
LangGraph version: 0.1.x
LangChain version: 0.2.x
```

---

## Step 3: Verify Ollama is Running

Before running demos that use the LLM, verify Ollama is running:

```bash
# Test connection to Ollama
curl http://localhost:11434/api/tags

# Should return JSON with available models including gemma4:latest
# If this fails, run: ollama serve (in a separate terminal)
```

---

## Step 4: Run Each Demo

**Important:** Always ensure your virtual environment is activated first.
You should see `(venv)` at the start of your terminal prompt.

### Demo 1: Why LangGraph? (Linear Chains vs Loops)

```bash
python 01_basic_linear_chain.py
```

**What to expect:**
- Explanation of LCEL limitations
- Example of manual retry loops
- Why LangGraph solves these problems
- **Duration:** ~2 minutes
- **No LLM calls required**

---

### Demo 2: State and Primitives

```bash
python 02_state_and_primitives.py
```

**What to expect:**
- Understanding TypedDict and State
- How nodes work and return partial updates
- Explanation of reducers (operator.add, add_messages)
- State flow demonstration
- **Duration:** ~2 minutes
- **No LLM calls required**

---

### Demo 3: Building Your First LangGraph

```bash
python 03_first_langgraph_simple.py
```

**What to expect:**
- Complete linear graph (START → draft → validate → END)
- Building a StateGraph step-by-step
- Invoking the graph with .invoke()
- Graph visualization with Mermaid
- **Duration:** ~1 minute
- **No LLM calls (uses mock data)**

---

### Demo 4: Conditional Edges and Self-Correcting Loops

```bash
python 04_conditional_edges_and_loops.py
```

**What to expect:**
- Router function that makes dynamic decisions
- Conditional edges (branching flow)
- Self-correcting loops (retry mechanism)
- Safety mechanisms (retry_count + recursion_limit)
- Tracing through multiple iterations
- **Duration:** ~2 minutes
- **No LLM calls (uses mock data)**

---

### Demo 5: Building a ReAct Agent (Tool-Using Agent)

```bash
python 05_react_agent_simple.py
```

**What to expect:**
- Defining tools with @tool decorator
- Understanding ReAct (Reasoning + Acting) loop
- Building agent + tools nodes
- Using MessagesState for chat history
- Understanding tools_condition router
- **Duration:** ~2 minutes (longer if Ollama processes)
- **May call Ollama LLM (uses mock fallback if unavailable)**

---

### Demo 6: Streaming and Observability

```bash
python 06_streaming_and_observability.py
```

**What to expect:**
- Difference between .invoke() and .stream()
- stream_mode="updates" vs stream_mode="values"
- Visualizing graph structure with Mermaid
- Real-time execution monitoring
- Saving graphs as PNG
- **Duration:** ~2 minutes
- **No LLM calls (uses mock data)**

---

## Running All Demos in Sequence

```bash
# Run all 6 demos in order
python 01_basic_linear_chain.py && echo "✓ Demo 1 complete" && sleep 1
python 02_state_and_primitives.py && echo "✓ Demo 2 complete" && sleep 1
python 03_first_langgraph_simple.py && echo "✓ Demo 3 complete" && sleep 1
python 04_conditional_edges_and_loops.py && echo "✓ Demo 4 complete" && sleep 1
python 05_react_agent_simple.py && echo "✓ Demo 5 complete" && sleep 1
python 06_streaming_and_observability.py && echo "✓ Demo 6 complete"
```

---

## Troubleshooting

### Issue: `ModuleNotFoundError: No module named 'langgraph'`

**Solution:** Make sure virtual environment is activated and requirements are installed:

```bash
# Check if venv is activated (should see (venv) in prompt)
source venv/bin/activate  # macOS/Linux
# or
.\venv\Scripts\activate  # Windows

# Reinstall requirements
pip install -r requirements.txt
```

---

### Issue: `ConnectionError` when running Demo 5 (Agent)

**Solution:** Ollama is not running. Start it in a separate terminal:

```bash
# Terminal 1: Start Ollama service
ollama serve

# Terminal 2: Run your demo
python 05_react_agent_simple.py
```

The demo will fall back to mock data if Ollama is unavailable, so this error is not critical.

---

### Issue: `ModuleNotFoundError: No module named 'graphviz'`

**Solution:** This is optional. If you want PNG visualization support:

```bash
# Install graphviz system package
# macOS
brew install graphviz

# Ubuntu/Debian
sudo apt-get install graphviz

# Windows (with Chocolatey)
choco install graphviz

# Then install Python wrapper
pip install graphviz
```

---

### Issue: Demos are very slow

**Solution 1:** Ollama is processing. This is normal for large models.

**Solution 2:** Use a faster model:

```bash
ollama pull phi  # Smaller, faster model
```

Then modify the Python files to use `model="phi"` instead of `model="gemma4:latest"`.

---

## Deactivating Virtual Environment

When you're done, deactivate the virtual environment:

```bash
deactivate
```

You should no longer see `(venv)` in your prompt.

---

## Next Steps

After completing all 6 demos:

1. **Review the summary.md file** - Details what each file contains
2. **Experiment** - Modify the demos to understand concepts better
3. **Day 2** - Persistence, Memory, and Human-in-the-Loop
4. **Day 3** - Multi-Agent Architectures and Advanced Patterns

---

## Quick Reference - Commands Cheat Sheet

```bash
# Activate virtual environment (macOS/Linux)
source venv/bin/activate

# Activate virtual environment (Windows)
.\venv\Scripts\activate

# Install requirements
pip install -r requirements.txt

# Check installations
python -c "import langgraph; print(langgraph.__version__)"

# Run a demo
python 01_basic_linear_chain.py

# Start Ollama (if needed)
ollama serve

# Deactivate virtual environment
deactivate
```

---

## Support

If you encounter issues:

1. Check the **Troubleshooting** section above
2. Verify Python 3.9+ is installed: `python --version`
3. Verify virtual environment is activated: `echo $VIRTUAL_ENV` (macOS/Linux)
4. Check LangGraph documentation: https://langchain-ai.github.io/langgraph/
5. Check LangChain documentation: https://python.langchain.com/

Good luck! 🚀
