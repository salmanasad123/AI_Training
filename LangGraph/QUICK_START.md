# QUICK START - LangGraph Day 1

## 🚀 Get Running in 5 Minutes

### 1. Create Virtual Environment (1 min)
```bash
cd /Users/mparekh/Documents/workspace/2026-AI-Accelerator-B2/LangGraph

python3 -m venv venv
source venv/bin/activate
```

You should see `(venv)` in your terminal now.

### 2. Install Requirements (2 min)
```bash
pip install -r requirements.txt
```

### 3. Run First Demo (1 min)
```bash
python 01_basic_linear_chain.py
```

You should see colorful output explaining why LangGraph exists!

### 4. Run All Demos (varies)
```bash
python 01_basic_linear_chain.py
python 02_state_and_primitives.py
python 03_first_langgraph_simple.py
python 04_conditional_edges_and_loops.py
python 05_react_agent_simple.py
python 06_streaming_and_observability.py
```

---

## 📌 What Each Demo Does

| # | File | Topic | Time |
|---|------|-------|------|
| 1 | `01_basic_linear_chain.py` | Why LangGraph matters | 2 min |
| 2 | `02_state_and_primitives.py` | Core concepts | 2 min |
| 3 | `03_first_langgraph_simple.py` | Build first graph | 1 min |
| 4 | `04_conditional_edges_and_loops.py` | Add loops | 2 min |
| 5 | `05_react_agent_simple.py` | Build agent | 2 min* |
| 6 | `06_streaming_and_observability.py` | Monitor execution | 2 min |

*May be slower if Ollama is processing

---

## ⚠️ Before Demo 5: Start Ollama

```bash
# Terminal 1 (keep running)
ollama serve

# Terminal 2 (run your demo)
python 05_react_agent_simple.py
```

If Ollama isn't available, the demo will use mock data automatically.

---

## 🔧 Troubleshooting (30 sec)

**"No module named 'langgraph'"**
```bash
source venv/bin/activate  # Activate venv
pip install -r requirements.txt  # Reinstall
```

**"ConnectionError" in Demo 5**
- Run `ollama serve` in separate terminal

**"ModuleNotFoundError: No module named 'graphviz'"**
- This is optional. Skip if not needed.

---

## 📖 More Help

- **Full setup guide:** See `commands.md`
- **Detailed descriptions:** See `summary.md`
- **Main readme:** See `README.md`

---

## ✅ You're Done!

That's it! You've successfully:
1. Set up the environment
2. Installed dependencies
3. Run all 6 demonstrations

**Next:** Read the code comments carefully and modify the demos to deepen your understanding!

---

## 💡 Tips

- Each Python file has detailed comments - read them!
- Each demo prints step-by-step output - read it!
- Modify the code and re-run to experiment
- Don't skip comments - they explain the concepts

**Happy learning! 🎉**
