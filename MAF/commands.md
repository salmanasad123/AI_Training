# Microsoft Agent Framework – 2-Day Workshop: Commands & Setup

All demos run **100% locally** with **Ollama** and the **`gemma4:latest`** model. No API keys and no cloud costs.

> **This copy uses OpenRouter by default.** Put `OPENROUTER_API_KEY` in `.env` (see `.env.example`); the model is
> `OPENROUTER_MODEL` (default `openai/gpt-4o-mini`). Set `LLM_PROVIDER=ollama` to go back to local Ollama.
> The switch lives in `common/demo_utils.py -> get_chat_client()`; demo code is unchanged.
> Jupyter versions of every demo are in `notebooks/day1` and `notebooks/day2` (kernel: `.venv`).

```
Microsoft_Agent_Framework/
├── commands.md                  <- you are here
├── requirements.txt
├── .env.example                 <- optional settings (copy to .env)
├── 00_check_setup.py            <- RUN THIS FIRST
├── common/                      <- shared helpers (Ollama client, pretty printing, pauses, tracing)
├── day1/                        <- Foundations: agents, tools, structured output, sessions, context
└── day2/                        <- Production: middleware, skills, workflows, HITL, observability
    └── skills/                  <- file-based Agent Skills used by demo 10
```

Every program pauses after each step and waits for **Enter**, so you can follow along one concept at a time.

---

## 1. Prerequisites (install once)

| Tool | Version | Check |
|---|---|---|
| Python | **3.11 or newer** (tested on 3.13) | `python3 --version` |
| Ollama | latest | `ollama --version` |
| RAM | ~12 GB free for gemma4 (9.6 GB model) | |

Install Ollama from <https://ollama.com/download>, then pull the model (one-time ~9.6 GB download):

```bash
ollama pull gemma4:latest
ollama list                      # gemma4:latest should be listed
```

Make sure the Ollama server is running (the desktop app starts it automatically; otherwise run):

```bash
ollama serve
```

---

## 2. `requirements.txt`

Latest versions at the time of writing (Nov 2026). Pinned exactly so every participant runs the same code.

```text
# Microsoft Agent Framework - core runtime (Agent, tools, sessions, context providers,
# middleware, skills, workflows, checkpointing, observability hooks)
agent-framework-core==1.26.0
# Ollama connector for MAF (pre-release package - exact pin is required)
agent-framework-ollama==1.0.0b261112
# High-level multi-agent orchestration builders (SequentialBuilder, ConcurrentBuilder, ...)
agent-framework-orchestrations==1.4.2
# Official Ollama Python client (used by the MAF connector and by 00_check_setup.py)
ollama==0.6.3
# Data validation / structured outputs
pydantic==2.14.4
# Explicit .env loading (MAF does NOT auto-load .env files)
python-dotenv==1.2.4
# OpenTelemetry SDK + OTLP/HTTP exporter (Day 2 observability demo)
opentelemetry-sdk==1.45.2
opentelemetry-exporter-otlp-proto-http==1.45.2
```

> **Why not `pip install agent-framework`?** That meta-package installs *every* connector (Azure, OpenAI,
> Anthropic, Bedrock, Redis, Copilot Studio, …). It is very large and slow to install. We install only the
> modular pieces we need. The code is identical either way.

---

## 3. Set up the virtual environment

### macOS / Linux (bash / zsh)

```bash
# 1. Go to the workshop folder
cd Microsoft_Agent_Framework

# 2. Create a Python virtual environment in .venv
python3 -m venv .venv

# 3. Activate it (your prompt should now start with "(.venv)")
source .venv/bin/activate

# 4. Upgrade pip
python -m pip install --upgrade pip

# 5. Install the workshop requirements
pip install -r requirements.txt

# 6. (Optional) create your own settings file
cp .env.example .env

# 7. Verify everything - Python, packages, Ollama, model, one real MAF call
python 00_check_setup.py
```

### Windows (PowerShell)

```powershell
cd Microsoft_Agent_Framework
py -3.11 -m venv .venv            # or: python -m venv .venv
.\.venv\Scripts\Activate.ps1      # if blocked: Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
python -m pip install --upgrade pip
pip install -r requirements.txt
copy .env.example .env            # optional
python 00_check_setup.py
```

### Windows (cmd.exe)

```bat
cd Microsoft_Agent_Framework
python -m venv .venv
.venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt
python 00_check_setup.py
```

Deactivate the environment any time with `deactivate`. Re-activate it (step 3) in every new terminal.

---

## 4. Run the programs

Run all commands **from the `Microsoft_Agent_Framework` folder** with the virtual environment **activated**.

### Pre-flight

| # | Command | What you learn |
|---|---|---|
| 00 | `python 00_check_setup.py` | Python, packages, Ollama and gemma4 are ready; first MAF call |

### Day 1: Foundations

| # | Command | Slide | What you learn |
|---|---|---|---|
| 01 | `python day1/01_where_maf_fits.py` | 2 | Plain code vs. Agent vs. Workflow on the same problem |
| 02 | `python day1/02_model_clients.py` | 3 | Chat-client abstraction, raw LLM call, options, **mock client for unit tests** |
| 03 | `python day1/03_basic_agent.py` | 4 | Agent anatomy, non-streaming vs. streaming, time-to-first-token |
| 04 | `python day1/04_structured_output.py` | 5 | Pydantic `response_format` gives typed objects, routing in plain code |
| 05 | `python day1/05_function_tools.py` | 6 | `@tool`, generated JSON schema, the ReAct loop message-by-message |
| 06 | `python day1/06_sessions.py` | 7 | `AgentSession`, multi-turn memory, save to disk, restart & restore |
| 07 | `python day1/07_context_providers.py` | 8 | `ContextProvider`: user profile, RAG, long-term memory across sessions |
| 08 | `python day1/08_day1_capstone_support_assistant.py` | 9 | **Capstone**: everything from Day 1 plus an interactive chat |

### Day 2: Control & Scale

| # | Command | Slide | What you learn |
|---|---|---|---|
| 09 | `python day2/09_middleware.py` | 11 | Onion model, guardrails, PII redaction, tool authorization, LLM call counting |
| 10 | `python day2/10_agent_skills.py` | 12 | `SkillsProvider`: progressive disclosure, resources, scripts |
| 11 | `python day2/11_workflow_basics.py` | 13 | Executors, edges, fan-out/fan-in, events, type validation, Mermaid (no LLM) |
| 12 | `python day2/12_orchestration_patterns.py` | 14 | Sequential, Concurrent, conditional routing, workflow-as-agent/tool |
| 13 | `python day2/13_checkpoint_hitl.py` | 15 | Human approval (you decide!), checkpoints on disk, resume after "restart" |
| 14 | `python day2/14_observability.py` | 16 | OpenTelemetry trace trees, GenAI attributes, token & latency report |
| 15 | `python day2/15_day2_capstone.py` | 17 | **Capstone**: guardrails + routing + HITL + checkpoints + tracing, interactive |

### Useful run options

```bash
# Run straight through without "Press Enter" pauses (instructor rehearsal)
MAF_NO_PAUSE=1 python day1/03_basic_agent.py            # macOS / Linux
$env:MAF_NO_PAUSE=1; python day1/03_basic_agent.py      # Windows PowerShell

# Use a different local model (any Ollama model that supports tools)
OLLAMA_MODEL=llama3.1:8b python day1/05_function_tools.py

# Point to a remote / non-default Ollama server
OLLAMA_HOST=http://192.168.1.50:11434 python 00_check_setup.py

# Disable colours (e.g. when projecting on a light background)
NO_COLOR=1 python day1/01_where_maf_fits.py
```

---

## 5. Optional: view traces in a real tracing UI (Demo 14 / 15)

The demos already print trace trees in the terminal. To view the same traces in a web UI, start a collector
(requires Docker) and set the OTLP environment variables before running the demo.

**Jaeger** (UI at <http://localhost:16686>):

```bash
docker run --rm -p 16686:16686 -p 4318:4318 jaegertracing/jaeger:latest

# in the workshop terminal (venv active)
export OTEL_EXPORTER_OTLP_ENDPOINT=http://localhost:4318
export OTEL_EXPORTER_OTLP_PROTOCOL=http/protobuf
python day2/14_observability.py
```

**.NET Aspire Dashboard** (UI at <http://localhost:18888>; the login token is printed in the container logs):

```bash
docker run --rm -it -p 18888:18888 -p 4318:18890 mcr.microsoft.com/dotnet/aspire-dashboard:latest
```

Unset the variables afterwards (`unset OTEL_EXPORTER_OTLP_ENDPOINT OTEL_EXPORTER_OTLP_PROTOCOL`). If nothing is
listening, the demo still works but prints export retry warnings.

---

## 6. Housekeeping

```bash
# Demos 06 and 13 write state to disk. Delete it any time:
rm -rf .sessions .checkpoints                 # macOS / Linux
Remove-Item -Recurse -Force .sessions, .checkpoints   # Windows PowerShell

# Show installed versions
pip list | grep -Ei "agent-framework|ollama|pydantic|opentelemetry"
```

---

## 7. Troubleshooting

| Symptom | Fix |
|---|---|
| `ModuleNotFoundError: agent_framework` | The venv is not active. Run `source .venv/bin/activate` (or the Windows equivalent). |
| `Connection refused` / Ollama not reachable | Start Ollama (`ollama serve` or open the app). Check `OLLAMA_HOST`. |
| `model "gemma4:latest" not found` | `ollama pull gemma4:latest` |
| First call is very slow (30–60 s) | Normal: Ollama loads the model into memory. Later calls are faster. |
| Structured output `ValidationError` / invalid JSON | LLMs are probabilistic. Re-run. The demos pass `"think": False` to keep gemma4's JSON clean. |
| Laptop is slow / runs out of memory | Close other apps, or try a smaller tool-capable model: `OLLAMA_MODEL=qwen3:4b` |
| `python3 -m venv` fails on Ubuntu/Debian | `sudo apt install python3-venv` |
| PowerShell won't activate the venv | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` |
| Answers differ from the instructor's | Expected: LLM output is non-deterministic. The *mechanics* (tool calls, routing, traces) are what matter. |
