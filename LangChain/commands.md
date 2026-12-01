# LangChain Fundamentals - Training Programs
# Commands to Setup and Run Demos
# 🎉 COMPLETELY FREE VERSION - Using Ollama (No API Keys Needed!)

## Table of Contents
1. [Quick Start](#quick-start)
2. [Install Ollama](#install-ollama)
3. [Environment Setup](#environment-setup)
4. [Installation](#installation)
5. [Running Individual Programs](#running-individual-programs)
6. [Troubleshooting](#troubleshooting)

---

## 🚀 Quick Start

If you just want to get started quickly:

```bash
# 1. Install Ollama (once, see section below)
# 2. Download model once
ollama pull gemma4:latest

# 3. Keep Ollama running (opens in background after installation)

# 4. Create and activate Python environment
python3 -m venv venv
source venv/bin/activate  # macOS/Linux
# OR
venv\Scripts\activate  # Windows

# 5. Install requirements
pip install -r requirements.txt

# 6. Run any program!
python 01_basic_llm_api_call.py
```

---

## 🤖 Install Ollama

### Why Ollama?
- ✅ **COMPLETELY FREE** - No API keys, no subscriptions
- ✅ **LOCAL** - Runs entirely on your machine
- ✅ **PRIVATE** - No data sent to external servers
- ✅ **OFFLINE** - Works without internet
- ✅ **FAST** - No network latency

### Installation Steps

#### On macOS:
```bash
# Download and install Ollama
# Visit: https://ollama.ai

# Or use Homebrew if you have it
brew install ollama

# Start Ollama
ollama serve
```

#### On Linux (Ubuntu/Debian):
```bash
# Download and install
curl https://ollama.ai/install.sh | sh

# Start Ollama
ollama serve
```

#### On Windows:
```bash
# Download installer from: https://ollama.ai
# Run the installer
# Ollama will auto-start and run in background

# Or in PowerShell:
# (Installer will handle everything)
```

### Download Required Models

**Purpose:** Download the AI models that Ollama will use. This is a one-time download.

```bash
# Download Mistral (Recommended - 7B model, ~5GB)
ollama pull mistral

# Optional: Download other models for comparison
ollama pull neural-chat  # Good for chat tasks
ollama pull phi          # Smaller, very fast
```

**What this does:**
- Downloads the model file (~5GB for mistral)
- Stores it locally in your Ollama directory
- Keeps it available for all programs

### Verify Ollama Installation

**Purpose:** Confirm Ollama is running and models are available

```bash
# Test that Ollama is running
# (If this works, Ollama is running)
curl http://localhost:11434/api/tags

# Or ask a question directly
ollama run mistral "What is 2+2?"
```

**Expected Output:**
```json
{
  "models": [
    {
      "name": "mistral:latest",
      "modified_at": "2024-01-15T10:30:00.123456Z",
      "size": 5368709120,
      "digest": "..."
    }
  ]
}
```

---

## Environment Setup

### Create Python Virtual Environment

**Purpose:** Isolate project dependencies from your system Python installation.

#### On macOS / Linux:
```bash
python3 -m venv venv
```

#### On Windows (Command Prompt):
```bash
python -m venv venv
```

**What this does:**
- Creates a `venv/` directory
- Sets up an isolated Python environment
- Prevents conflicts with other Python projects

---

### Activate Virtual Environment

**Purpose:** Use the isolated Python environment for this project.

#### On macOS / Linux:
```bash
source venv/bin/activate
```

#### On Windows (Command Prompt):
```bash
venv\Scripts\activate
```

#### On Windows (PowerShell):
```bash
venv\Scripts\Activate.ps1
```

**Verification:** 
Your terminal prompt should show `(venv)` prefix:
```
(venv) $ python --version
Python 3.10.0
```

---

## Installation

### Install All Required Packages

**Purpose:** Install LangChain and all dependencies.

```bash
pip install -r requirements.txt
```

**Expected Output:**
```
Successfully installed langchain-0.1.17 langchain-core-0.1.48 ... ollama-0.1.47
```

**What gets installed:**
- `langchain` - LLM framework
- `langchain-community` - Community integrations
- `ollama` - Ollama Python client
- `python-dotenv` - Environment variable management

### Verify Installation

**Purpose:** Confirm that all packages installed correctly.

```bash
pip list | grep -E "langchain|ollama"
```

**Expected Output:**
```
langchain              0.1.17
langchain-community   0.0.38
langchain-core        0.1.48
ollama                0.1.47
```

---

## Running Individual Programs

### ⚠️ IMPORTANT: Keep Ollama Running!

**Before running any program, make sure Ollama is running in background:**

```bash
# macOS/Linux: Run in a separate terminal
ollama serve

# Windows: Ollama auto-starts (look for tray icon)
```

If you see this error when running programs:
```
❌ Error connecting to Ollama: Connection refused
```

It means Ollama is NOT running. Keep it running in a separate terminal!

---

### Program 01: Basic LLM API Call

**Topic:** Direct API calls to Ollama (without LangChain wrapper)

**Run:**
```bash
python 01_basic_llm_api_call.py
```

**Expected Output:**
```
======================================================================
DEMO: Basic LLM API Call - Direct HTTP Requests to Ollama
Using Ollama - Free, Local, No Subscription!
======================================================================

✅ Step 1: Ollama Connection Verified
   Location: http://localhost:11434
   Status: Running

✅ Step 2: Payload Created
   Model: mistral
   Temperature: 0.7

✅ Step 3: Sending Request to Ollama...

(Response from model...)
```

**What you'll learn:**
- How to make direct HTTP requests to Ollama
- Understanding the API request/response format
- Low-level API communication

---

### Program 02: LangChain Basic Call

**Topic:** Using LangChain to simplify Ollama API calls

**Run:**
```bash
python 02_langchain_basic_call.py
```

**Expected Output:**
```
======================================================================
DEMO: LangChain Basic Model Invocation
USING OLLAMA - Free, Local, No Subscription Needed!
======================================================================

✅ Step 1: Ollama Model Created
   Model: mistral
   Location: http://localhost:11434

✅ Step 2: Question Created
   Question: What is API testing and why is it important?

✅ Step 3: Invoking Model...
   (Sending request to local Ollama)

✅ Step 4: Response Received

(Model's response...)
```

**What you'll learn:**
- How LangChain simplifies model interaction
- Creating Ollama instances in LangChain
- .invoke() method for model calls

---

### Program 03: Model Parameters Demo

**Topic:** Controlling model behavior with temperature, max tokens, etc.

**Run:**
```bash
python 03_model_parameters_demo.py
```

**Expected Output:**
```
======================================================================
DEMO: Model Parameters - Controlling Model Behavior
USING OLLAMA - Free, Local, No Subscription Needed!
======================================================================

Understanding Model Parameters:

1. TEMPERATURE (0 to 1)
   - 0.0 = Deterministic (always same response)
   - 0.5 = Balanced
   - 1.0 = Maximum creativity/randomness

...

EXAMPLE 1: LOW TEMPERATURE (temperature=0.1)
Expected: Same answer every time (very predictable)

(Responses with different temperatures...)
```

**What you'll learn:**
- How temperature affects model output
- Using num_predict to limit token count
- Real-world parameter selection

---

### Program 04: Messages and Roles Demo

**Topic:** Using system, user, and assistant messages for structured conversations

**Run:**
```bash
python 04_messages_and_roles_demo.py
```

**Expected Output:**
```
======================================================================
DEMO: Messages and Roles (System, User, Assistant)
USING OLLAMA - Free, Local, No Subscription Needed!
======================================================================

UNDERSTANDING MESSAGE TYPES:

1. SystemMessage:
   - Sets the role/persona of the assistant
   - Provides instructions for behavior
   - Example: 'You are a QA expert'

...

EXAMPLE 1: Simple User Message (No System Role)
...
(Model's response...)

EXAMPLE 2: System Message + User Message (With Persona)
...
(Different response reflecting the persona...)
```

**What you'll learn:**
- Role-based message structure
- System messages for behavior control
- Building multi-turn conversations

---

### Program 05: Prompt Templates Demo

**Topic:** Creating reusable prompt templates with variables

**Run:**
```bash
python 05_prompt_templates_demo.py
```

**Expected Output:**
```
======================================================================
DEMO: Prompt Templates - Creating Reusable Prompts
USING OLLAMA - Free, Local, No Subscription Needed!
======================================================================

EXAMPLE 1: Simple Prompt Template
...

Template:
  'Tell me a fun fact about {topic}'

Input variables: ['topic']

🤖 Topic: Python programming
   Formatted prompt: 'Tell me a fun fact about Python programming'
   Response: ...
```

**What you'll learn:**
- Creating prompt templates with variables
- Reusing templates with different inputs
- Building chains with templates

---

### Program 06: Q&A Application

**Topic:** Building a simple question-answering application

**Run:**
```bash
python 06_qa_application_simple.py
```

**Expected Output:**
```
======================================================================
DEMO: Building a Simple Q&A Application
USING OLLAMA - Free, Local, No Subscription Needed!
======================================================================

✅ Ollama model created successfully
   (Ready to answer questions!)

======================================================================
SAMPLE DOCUMENT (Knowledge Base):
======================================================================

LangChain is a framework for developing applications powered by language models.
...

======================================================================
Q&A CHAIN CREATED: Template → Ollama → Parser
======================================================================

Question 1: What is LangChain?
------
Answer: ...

Question 2: What are the main components of LangChain?
...
```

**What you'll learn:**
- Building RAG-like Q&A systems
- Using prompt templates for QA
- Creating context-aware responses

---

### Program 07: Conversation with History

**Topic:** Managing multi-turn conversations with history

**Run:**
```bash
python 07_conversation_with_history.py
```

**Expected Output:**
```
======================================================================
DEMO: Managing Conversation History
USING OLLAMA - Free, Local, No Subscription Needed!
======================================================================

✅ Ollama model created successfully
   (Ready for multi-turn conversation!)

EXAMPLE 1: Conversation WITHOUT History (Stateless)
...

User: My name is Alice. What is my name?
Assistant: ...

User: What did I just tell you?
Assistant: ...

❌ Notice: Model couldn't answer because it has no history!

...

EXAMPLE 2: Conversation WITH History (Stateful)
...

User: My name is Bob.
Assistant: ...

User: What is my name?
Assistant: ...

✅ Success! Model maintains context across turns!
```

**What you'll learn:**
- Maintaining conversation history
- Multi-turn conversations
- Context preservation in chats

---

### Program 08: Comparing Model Providers

**Topic:** Comparing different Ollama models

**Run:**
```bash
python 08_comparing_model_providers.py
```

**Note:** This program works best if you have multiple models installed:
```bash
ollama pull mistral        # 7B - balanced
ollama pull neural-chat    # 7B - chat optimized
ollama pull phi            # 2.7B - very fast
ollama pull llama2         # 7B/13B - high quality
```

**Expected Output:**
```
======================================================================
DEMO: Comparing Local Models via Ollama
COMPLETELY FREE - No API Keys, No Subscriptions!
======================================================================

AVAILABLE MODELS (via Ollama)
...

CREATING MODELS FOR COMPARISON
Attempting to connect to available models...

✅ Connected to: mistral
✅ Connected to: neural-chat

Available for comparison: mistral, neural-chat

COMPARING MODELS
Question: 'What is machine learning? Keep it to 2-3 sentences.'

🤖 Calling mistral...
   Time taken: 3.45 seconds
   Response: Machine learning is a subset of artificial intelligence...

🤖 Calling neural-chat...
   Time taken: 4.12 seconds
   Response: Machine learning is an approach to AI that enables systems...

...

COMPARISON SUMMARY
Response Times (Speed Comparison):
mistral         3.45s ████████
neural-chat     4.12s █████████
...
```

**What you'll learn:**
- Comparing model performance
- Response quality differences
- Speed/quality tradeoffs

---

## Troubleshooting

### Error: "Connection refused" or "Cannot connect to localhost:11434"

**Cause:** Ollama is not running.

**Solution:**
```bash
# Keep Ollama running in a separate terminal
ollama serve

# Or on Windows: Look for Ollama in system tray and click to run
```

---

### Error: "model 'mistral' not found"

**Cause:** You haven't downloaded the model yet.

**Solution:**
```bash
# Download the model (one-time, ~5GB)
ollama pull mistral

# Wait for download to complete, then run your program
```

---

### Error: "ModuleNotFoundError: No module named 'langchain'"

**Cause:** Packages not installed or venv not activated.

**Solution:**
```bash
# Check if venv is activated (should show (venv) in prompt)
# If not:
source venv/bin/activate    # macOS/Linux
# OR
venv\Scripts\activate       # Windows

# Install requirements
pip install -r requirements.txt
```

---

### Program runs slowly or times out

**Cause:** Model is too large for your machine's RAM.

**Solution:**
```bash
# Use a smaller model
ollama pull phi  # Much smaller and faster

# Update program to use phi:
# Change: model="mistral"
# To: model="phi"
```

---

### High RAM or CPU usage

**Cause:** Ollama uses significant resources. This is normal.

**Solutions:**
1. Close other applications
2. Use a smaller model (phi instead of mistral)
3. Increase your machine's available RAM
4. Run on a machine with more resources

---

### Errors about Python version

**Cause:** Python version mismatch.

**Solution:**
```bash
# Check your Python version
python --version  # Should be 3.8+

# If wrong version:
# Use python3 instead of python
python3 -m venv venv
python3 -m pip install -r requirements.txt
python3 program_name.py
```

---

## Additional Notes

### File Structure
```
.
├── 01_basic_llm_api_call.py          # Direct API calls
├── 02_langchain_basic_call.py         # LangChain wrapper
├── 03_model_parameters_demo.py        # Parameter tuning
├── 04_messages_and_roles_demo.py      # Message types
├── 05_prompt_templates_demo.py        # Template creation
├── 06_qa_application_simple.py        # QA system
├── 07_conversation_with_history.py    # Multi-turn chat
├── 08_comparing_model_providers.py    # Model comparison
├── requirements.txt                   # Python dependencies
├── .env.example                       # (No API keys needed!)
├── commands.md                        # This file
└── README.md                          # Project overview
```

### Environment Variables

**Note:** Unlike the OpenAI version, NO API KEYS NEEDED!

If you want to configure Ollama settings:
```bash
# Create .env file (optional)
# Example content:
OLLAMA_MODEL=mistral
OLLAMA_BASE_URL=http://localhost:11434
```

---

## Resources

- **Ollama Home:** https://ollama.ai
- **LangChain Docs:** https://python.langchain.com
- **Ollama Models:** https://ollama.ai/library
- **LangChain Community:** https://github.com/langchain-ai/langchain

---

## Key Takeaways

✅ **COMPLETELY FREE** - All tools and models are free  
✅ **NO SETUP FEES** - No API keys, no account creation needed  
✅ **RUNS LOCALLY** - Everything stays on your machine  
✅ **PRODUCTION READY** - Use same code in production  
✅ **SCALABLE** - Easy to migrate to other models or providers  

Happy Learning! 🚀
