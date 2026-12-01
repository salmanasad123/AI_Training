# LangChain Fundamentals - Training Programs
## 🎉 Day 1: Building Structured LLM Applications with Ollama (FREE & LOCAL!)

A complete set of practical Python programs demonstrating LangChain concepts with detailed inline comments and explanations.

**🚀 NOW 100% FREE - USING OLLAMA (No API Keys, No Subscriptions!)**

---

## 🎯 Key Highlights

✅ **COMPLETELY FREE** - Ollama is open-source and costs nothing  
✅ **NO SUBSCRIPTIONS** - No API keys or account management needed  
✅ **LOCAL EXECUTION** - Everything runs on your machine  
✅ **PRIVATE** - Your data never leaves your computer  
✅ **OFFLINE CAPABLE** - Works without internet connection  
✅ **PRODUCTION READY** - Same code patterns as cloud APIs  

---

## 📚 What's Included

### Training Programs (8 Files)

| Program | Topic | Key Concepts |
|---------|-------|--------------|
| **01_basic_llm_api_call.py** | Direct API Calls | HTTP requests, Ollama API format, response parsing |
| **02_langchain_basic_call.py** | LangChain Basics | Model instantiation, .invoke() method, response handling |
| **03_model_parameters_demo.py** | Model Parameters | Temperature, num_predict, parameter effects |
| **04_messages_and_roles_demo.py** | Messages & Roles | System/User/Assistant messages, multi-turn conversations |
| **05_prompt_templates_demo.py** | Prompt Templates | Reusable prompts, variables, template patterns |
| **06_qa_application_simple.py** | Simple Q&A App | End-to-end application, context-aware responses |
| **07_conversation_with_history.py** | Conversation Memory | Multi-turn chats, message history, context |
| **08_comparing_model_providers.py** | Model Selection | Comparing local models, speed/quality tradeoffs |

### Configuration & Documentation

- **commands.md** - Complete setup and execution guide (Ollama version)
- **requirements.txt** - All Python dependencies (Ollama edition)
- **.env.example** - Configuration template (no API keys needed!)
- **README.md** - This file
- **OLLAMA_MIGRATION_SUMMARY.md** - Detailed migration documentation

---

## 🚀 Quick Start (5 Minutes)

### Step 1: Install Ollama (One-Time)
```bash
# Download from https://ollama.ai
# Or on macOS with Homebrew:
brew install ollama

# Start Ollama in a terminal (keep it running!)
ollama serve
```

### Step 2: Download a Model
```bash
# In another terminal:
ollama pull mistral  # ~5GB download (one-time)
```

### Step 3: Set Up Python Environment
```bash
# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate    # macOS/Linux
# OR
venv\Scripts\activate       # Windows
```

### Step 4: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 5: Run a Program!
```bash
# Make sure Ollama is still running from Step 1
python 02_langchain_basic_call.py
```

**That's it! No API keys, no account setup, no costs! 🎉**

---

## 📖 Learning Path

### Recommended Order

**Foundation (Programs 1-2)**
Learn why frameworks are needed and LangChain basics:
- Program 01: Understanding raw API calls
- Program 02: Simplifying with LangChain

**Core Concepts (Programs 3-5)**
Master the building blocks:
- Program 03: Tuning model behavior
- Program 04: Structuring conversations
- Program 05: Creating reusable prompts

**Applied Learning (Programs 6-8)**
Build real applications:
- Program 06: Question-answering system
- Program 07: Multi-turn chatbot
- Program 08: Choosing the right model

---

## 💡 Key Concepts Covered

### 1. **Model Abstraction**
```python
# Before: Provider-specific code
response = openai.ChatCompletion.create(...)

# After: Provider-agnostic
model = Ollama(model="mistral")
response = model.invoke(prompt)

# Same code works with any provider!
```

### 2. **Core Components**

**Models**
```python
model = Ollama(
    model="mistral",           # Which model to use
    base_url="http://localhost:11434",  # Where Ollama runs
    temperature=0.7            # Randomness/creativity
)
response = model.invoke("Your question")
```

**Messages** (For conversations)
```python
messages = [
    SystemMessage("You are a helpful assistant"),
    HumanMessage("What is AI?"),
]
response = model.invoke(messages)
```

**Prompt Templates** (For reusability)
```python
template = "Tell me a fun fact about {topic}"
prompt = PromptTemplate(input_variables=["topic"], template=template)
formatted = prompt.format(topic="Python")
```

### 3. **Chains** (Composing components)
```python
# template → model → parser (for clean output)
chain = prompt | model | output_parser
result = chain.invoke({"topic": "AI"})
```

---

## 🤖 Available Models

### Mistral (Recommended)
- **Size:** 7B parameters
- **Speed:** Fast
- **Quality:** High
- **Memory:** ~5GB
- **Best for:** General purpose, training
- **Command:** `ollama pull mistral`

### Neural-Chat
- **Size:** 7B parameters
- **Speed:** Medium
- **Quality:** High
- **Memory:** ~5GB
- **Best for:** Conversation and chat tasks
- **Command:** `ollama pull neural-chat`

### Phi
- **Size:** 2.7B parameters
- **Speed:** Very Fast ⚡
- **Quality:** Good
- **Memory:** ~2GB
- **Best for:** Laptops, low-resource devices
- **Command:** `ollama pull phi`

### Llama2
- **Size:** 7B/13B parameters
- **Speed:** Medium
- **Quality:** Very High
- **Memory:** ~8-16GB
- **Best for:** Complex reasoning, high quality
- **Command:** `ollama pull llama2`

**All are FREE and run locally!**

---

## 📊 Cost Comparison

### Cloud APIs (per 1M tokens)
- OpenAI GPT-3.5: $0.50-$1.50
- OpenAI GPT-4: $3.00-$6.00
- Claude 3: $0.50-$3.00
- Google Gemini: $0.075-$0.30

### Ollama (Local Models)
- **ALL MODELS: $0.00** ✅

**Additional Benefits:**
- No API key management
- No monthly billing concerns
- No data privacy issues
- No network latency
- Works offline

---

## 🔧 Troubleshooting

### "Connection refused" Error
**Problem:** Can't connect to Ollama  
**Solution:** Make sure Ollama is running (`ollama serve`) in another terminal

### "model not found" Error
**Problem:** Model hasn't been downloaded  
**Solution:** Run `ollama pull mistral` to download

### "ModuleNotFoundError: No module named 'langchain'"
**Problem:** Packages not installed  
**Solution:** Activate venv and run `pip install -r requirements.txt`

### Slow responses or high RAM usage
**Problem:** Model requires significant resources  
**Solution:** Use smaller model (phi) or close other applications

### Still having issues?
See **commands.md** troubleshooting section for more help

---

## 📋 Each Program Includes

✅ **Detailed Comments** - Explaining every line  
✅ **Error Handling** - Graceful failure messages  
✅ **Connection Checks** - Verifies Ollama is running  
✅ **Multiple Examples** - Shows different use cases  
✅ **Real-World Applications** - Practical examples  
✅ **Key Insights** - What to remember  

---

## 🎓 What You'll Learn

### By the End of Day 1

**Technical Skills:**
- How LLMs and APIs work
- Building with LangChain
- Composing reusable components
- Managing conversation context
- Creating production-ready code

**Practical Skills:**
- Prompt engineering
- Parameter tuning
- Debugging LLM applications
- Comparing model performance
- Building multi-turn applications

**Best Practices:**
- Error handling
- Configuration management
- Code organization
- Testing strategies
- Scalable architectures

---

## 🚀 Before You Start

### Prerequisites
- Python 3.8+ (`python --version`)
- 10GB free disk space (for model)
- 4GB+ RAM (8GB+ recommended)
- Active internet (for setup only)

### Setup Steps
1. ✅ Install Ollama
2. ✅ Download a model
3. ✅ Create Python venv
4. ✅ Install requirements
5. ✅ Run first program

---

## 📚 File Structure

```
.
├── 01_basic_llm_api_call.py          # Direct API calls
├── 02_langchain_basic_call.py        # LangChain wrapper
├── 03_model_parameters_demo.py       # Parameter tuning
├── 04_messages_and_roles_demo.py     # Message types
├── 05_prompt_templates_demo.py       # Prompt templates
├── 06_qa_application_simple.py       # Q&A system
├── 07_conversation_with_history.py   # Chatbot with memory
├── 08_comparing_model_providers.py   # Model comparison
├── requirements.txt                  # Dependencies
├── commands.md                       # Setup commands
├── .env.example                      # Config template
├── README.md                         # This file
├── OLLAMA_MIGRATION_SUMMARY.md       # Migration details
└── .gitignore                        # Git ignore rules
```

---

## 🎯 Key Takeaways

✅ **LangChain simplifies** working with language models  
✅ **Provider abstraction** lets you switch models easily  
✅ **Prompt templates** make code reusable and maintainable  
✅ **Message types** structure conversations effectively  
✅ **Chains compose** components into powerful applications  
✅ **Ollama enables** local, free, production-grade LLM applications  

---

## 🔗 Resources

- **Ollama Official:** https://ollama.ai
- **LangChain Docs:** https://python.langchain.com
- **Ollama Models Library:** https://ollama.ai/library
- **LangChain Community:** https://github.com/langchain-ai/langchain

---

## 💬 Tips for Trainers

### Recommended Demo Flow
1. Show program 01 (raw API, messy)
2. Show program 02 (LangChain, clean)
3. Demonstrate how easy it is to swap models in program 08
4. Have participants run all programs on their machines
5. Discuss real-world applications

### Customization Ideas
- Add your company's context to system messages
- Create Q&A systems with your documentation
- Build chatbots for internal use
- Compare model performance on your use cases

### Cost Transparency
Emphasize to participants:
- **No API costs** - Run forever for free
- **No subscription** - No monthly billing
- **No lock-in** - Use different models anytime
- **Production ready** - Deploy to servers freely

---

## 🎉 Summary

This training package provides:
- **8 hands-on programs** covering LangChain fundamentals
- **Detailed comments** explaining every concept
- **100% free setup** using Ollama
- **Production-ready patterns** you can use immediately
- **Clear learning progression** from basics to applications

All code is **tested, documented, and ready to teach!**

---

## ❓ Questions?

Refer to:
1. **commands.md** - Setup and troubleshooting
2. **OLLAMA_MIGRATION_SUMMARY.md** - Technical details
3. **Code comments** - In each Python file
4. **Official docs** - Ollama and LangChain

---

**Ready? Let's start building! 🚀**

```bash
# One more time - super simple:
ollama serve                           # Terminal 1: Start Ollama
ollama pull mistral                    # Terminal 1: Download model
python3 -m venv venv && source venv/bin/activate  # Terminal 2: Setup Python
pip install -r requirements.txt        # Terminal 2: Install deps
python 02_langchain_basic_call.py      # Terminal 2: Run!
```

**That's it! Enjoy learning LangChain! 🎓**
