# LangChain Quick Reference Guide
## Cheat Sheet for Day 1 Training

---

## 🚀 Setup Commands (Copy-Paste Ready)

### 1. Create Virtual Environment
```bash
python3 -m venv venv && source venv/bin/activate
```

### 2. Install Packages
```bash
pip install -r requirements.txt
```

### 3. Create Configuration
```bash
echo "OPENAI_API_KEY=sk-your-key-here" > .env
```

### 4. Run All Programs Sequentially
```bash
python 01_basic_llm_api_call.py && \
python 02_langchain_basic_call.py && \
python 03_model_parameters_demo.py && \
python 04_messages_and_roles_demo.py && \
python 05_prompt_templates_demo.py && \
python 06_qa_application_simple.py && \
python 07_conversation_with_history.py && \
python 08_comparing_model_providers.py
```

---

## 📚 Code Snippets (Copy-Paste Ready)

### Basic Model Call
```python
from langchain_openai import ChatOpenAI

# Create model
model = ChatOpenAI(model="gpt-4o-mini", temperature=0.0)

# Call it
response = model.invoke("Your question here")
print(response.content)
```

### With Messages
```python
from langchain_core.messages import SystemMessage, HumanMessage

messages = [
    SystemMessage("You are a helpful QA assistant."),
    HumanMessage("What is API testing?")
]

response = model.invoke(messages)
print(response.content)
```

### With Prompt Template
```python
from langchain_core.prompts import ChatPromptTemplate

prompt = ChatPromptTemplate.from_messages([
    ("system", "You are {tone} assistant."),
    ("user", "Explain {topic} to {audience}.")
])

messages = prompt.format_messages(
    tone="helpful",
    topic="API testing",
    audience="beginners"
)

response = model.invoke(messages)
```

### Multi-Turn Conversation
```python
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage

history = [SystemMessage("You are a QA expert.")]

# Turn 1
history.append(HumanMessage("What is testing?"))
response = model.invoke(history)
history.append(response)

# Turn 2 (remembers Turn 1)
history.append(HumanMessage("Why is it important?"))
response = model.invoke(history)
history.append(response)
```

---

## 🎯 Parameter Tuning Quick Guide

### For Factual Answers (Q&A, Help)
```python
model = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0.0,      # ← Deterministic
    max_tokens=300        # ← Concise
)
```

### For Creative Content (Blog, Marketing)
```python
model = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0.8,      # ← Creative
    max_tokens=1500       # ← Detailed
)
```

### For Code Generation
```python
model = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0.3,      # ← Mostly correct
    max_tokens=2000       # ← Complete code blocks
)
```

---

## 💬 Message Types Cheat Sheet

| Type | Purpose | Example |
|------|---------|---------|
| **SystemMessage** | Set behavior/persona | "You are a QA expert" |
| **HumanMessage** | User input | "What is testing?" |
| **AIMessage** | Model response | Used in history |

### Quick Construction
```python
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage

system = SystemMessage("You are helpful.")
user = HumanMessage("Your question?")
ai = AIMessage("Model response")
```

---

## 🔄 Provider Switching Cheat Sheet

### OpenAI
```python
from langchain_openai import ChatOpenAI
model = ChatOpenAI(model="gpt-4o-mini")
```

### Anthropic (requires: pip install langchain-anthropic)
```python
from langchain_anthropic import ChatAnthropic
model = ChatAnthropic(model="claude-3-5-sonnet-20241022")
```

### Google (requires: pip install langchain-google-genai)
```python
from langchain_google_genai import ChatGoogleGenerativeAI
model = ChatGoogleGenerativeAI(model="gemini-pro")
```

**Key Point:** Same code for all providers!

---

## 🛠️ Common Issues & Fixes

### "No module named 'langchain'"
```bash
source venv/bin/activate
pip install -r requirements.txt
```

### "OPENAI_API_KEY not found"
```bash
echo "OPENAI_API_KEY=sk-your-key" > .env
python your_program.py
```

### "Invalid API key"
1. Check: https://platform.openai.com/account/api-keys
2. Create new key if expired
3. Update .env file
4. Try again

### "Timeout" errors
- Usually temporary API slowness
- Try again after a few seconds
- Increase timeout: `timeout=60`

---

## 📊 Program Comparison Matrix

| Program | Difficulty | API Calls | Interactive | Main Concept |
|---------|-----------|-----------|-------------|--------------|
| 01 | Beginner | 1 | No | Why frameworks? |
| 02 | Beginner | 1 | No | LangChain basics |
| 03 | Beginner | 6 | No | Parameters matter |
| 04 | Beginner | 8 | No | Message types |
| 05 | Beginner | 5 | No | Reusable prompts |
| 06 | Intermediate | Variable | Yes | Real application |
| 07 | Intermediate | Variable | Yes | Conversation memory |
| 08 | Intermediate | 3 | No | Provider abstraction |

---

## 🎓 Concept Map

```
LangChain
├── Models
│   ├── ChatOpenAI
│   ├── ChatAnthropic
│   └── ChatGoogleGenerativeAI
├── Prompts
│   ├── PromptTemplate
│   └── ChatPromptTemplate
├── Messages
│   ├── SystemMessage
│   ├── HumanMessage
│   └── AIMessage
└── Chains (Day 2+)
    ├── Sequential
    ├── Parallel
    └── Conditional
```

---

## ✅ Day 1 Checklist

After completing all programs, check these:

- [ ] Python virtual environment created and activated
- [ ] All requirements installed (`pip list`)
- [ ] API key configured in .env
- [ ] Program 01 runs (shows API pain points)
- [ ] Program 02 runs (shows LangChain solution)
- [ ] Program 03 runs (parameter effects understood)
- [ ] Program 04 runs (message types understood)
- [ ] Program 05 runs (templates understood)
- [ ] Program 06 runs and accepts input
- [ ] Program 07 runs with conversation
- [ ] Program 08 runs (provider switching understood)
- [ ] All concepts from README understood
- [ ] No API keys in Git history

---

## 🔐 Security Checklist

- [ ] .env created (not committed)
- [ ] .gitignore contains .env
- [ ] API key never hardcoded in code
- [ ] API key never printed in logs
- [ ] API key never shared
- [ ] .env file has restricted permissions (chmod 600)

---

## 📞 Help & Resources

| Need | Resource |
|------|----------|
| **LangChain Docs** | https://python.langchain.com/ |
| **OpenAI Docs** | https://platform.openai.com/docs/ |
| **API Key Issues** | https://platform.openai.com/account/billing/overview |
| **Python Env Help** | https://docs.python.org/3/tutorial/venv.html |

---

## 🎯 Learning Tips

1. **Read the Comments:** Every program has detailed inline comments
2. **Run Programs Sequentially:** Each builds on previous concepts
3. **Experiment:** Modify prompts and parameters, see what changes
4. **Review Concepts:** Read README between programs
5. **Take Notes:** Write down key insights
6. **Ask Questions:** During training session, ask clarifying questions

---

## 🚀 Level Up After Day 1

- Build your own Q&A application
- Create a specialized prompt template
- Implement error handling
- Add logging
- Connect to database
- Build web UI with Flask/FastAPI

---

## ⏱️ Time Estimates

| Program | Time | API Calls |
|---------|------|-----------|
| 01 | 5-10s | 1 |
| 02 | 5-10s | 1 |
| 03 | 20-30s | 6 |
| 04 | 20-30s | 8 |
| 05 | 15-20s | 5 |
| 06 | Variable | Variable |
| 07 | Variable | Variable |
| 08 | 10-15s | 3 |
| **TOTAL** | ~2 hours | ~25+ |

---

**Remember:** Each API call costs money! Monitor your usage at: https://platform.openai.com/account/billing/usage

---

Good Luck! 🚀
