"""
========================================================================
PROGRAM 09: LangChain Expression Language (LCEL) - Basic Pipeline
========================================================================

CONCEPT: LCEL provides a declarative way to build LLM pipelines using 
the Unix-style pipe operator |. It's the foundation for all modern 
LangChain applications.

WHY LCEL?
- First-class streaming: Get responses token-by-token automatically
- Async support: Run synchronously OR asynchronously without code changes
- Optimized parallel execution: Run independent steps concurrently
- Built-in retries and fallbacks: Handle API unreliability
- Composability: Chain simple components into complex systems

THE STANDARD LCEL PATTERN:
1. Create individual components (prompt, model, parser)
2. Compose them with the pipe operator |
3. Execute with .invoke(), .stream(), or .batch()

This demo shows how LCEL transforms isolated components into a 
powerful, streaming-ready pipeline.
========================================================================
"""

from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import OllamaLLM
from langchain_core.output_parsers import StrOutputParser

print("\n" + "="*70)
print("DEMO 09: LangChain Expression Language (LCEL) - Basic Pipeline")
print("="*70)

# ========================================================================
# STEP 1: Create Individual Components
# ========================================================================
print("\n📋 STEP 1: Creating LCEL Components")
print("-" * 70)

# Component 1: Prompt Template
# This defines the structure of our input to the model
# Variables like {topic} get filled in dynamically
print("✓ Creating ChatPromptTemplate...")
prompt = ChatPromptTemplate.from_template(
    """You are an expert educator explaining AI concepts.
    
Topic: {topic}

Explain this topic in 2-3 sentences. Keep it clear and educational.
Focus on practical understanding, not theoretical jargon."""
)

# Component 2: LLM Model
# This is the brain that generates text
print("✓ Creating OllamaLLM...")
model = OllamaLLM(
    model="gemma4:latest",
    base_url="http://localhost:11434",
    temperature=0.7,
)

# Component 3: Output Parser
# This extracts and formats the LLM's response
print("✓ Creating StrOutputParser...")
parser = StrOutputParser()

print("\n✅ All components created individually!")

# ========================================================================
# STEP 2: Compose with the Pipe Operator |
# ========================================================================
print("\n🔗 STEP 2: Composing Components into a Chain with Pipe |")
print("-" * 70)

print("Creating chain: prompt | model | parser")
print("""
This means:
1. Take input (topic) → pass to prompt template (PROMPT STAGE)
2. Format output from prompt → send to model (MODEL STAGE)
3. Get response from model → pass to parser (PARSING STAGE)
4. Return clean text output

This is the ENTIRE logic of your LLM app in a single line!
""")

# LCEL: The magic is here - simple, declarative composition
chain = prompt | model | parser

print("✅ Chain created! This is an LCEL pipeline.")

# ========================================================================
# STEP 3: Execute the Chain - Single Invocation
# ========================================================================
print("\n▶️ STEP 3: Executing Chain with .invoke()")
print("-" * 70)

topic = "Neural Networks"
print(f"Input topic: '{topic}'")
print("\nSending to chain...")

# .invoke() is the standard way to run a chain
# It takes a dictionary with the variables from your prompt
result = chain.invoke({"topic": topic})

print("\n✅ Response received from model:")
print("-" * 70)
print(result)
print("-" * 70)

# ========================================================================
# STEP 4: Understanding the Power of LCEL - Streaming
# ========================================================================
print("\n📡 STEP 4: Streaming Tokens (Getting Partial Responses)")
print("-" * 70)

print(f"Input topic: 'Machine Learning'")
print("\nStreaming response (tokens appear as they arrive):")
print("-" * 70)

# .stream() returns tokens as they're generated
# This is MUCH better UX - users see response appearing in real-time
count = 0
for chunk in chain.stream({"topic": "Machine Learning"}):
    # Print each chunk without newline to show streaming effect
    print(chunk, end="", flush=True)
    count += 1

print("\n" + "-" * 70)
print(f"✅ Streamed {count} chunks (tokens) in real-time!")

# ========================================================================
# STEP 5: Batch Processing - Multiple Inputs at Once
# ========================================================================
print("\n📦 STEP 5: Batch Processing with .batch()")
print("-" * 70)

topics = ["Transformers", "LLMs", "Reinforcement Learning"]
print(f"Processing {len(topics)} topics in parallel...")

# .batch() processes multiple inputs efficiently
# Useful for processing many items at once
results = chain.batch([{"topic": t} for t in topics])

for i, (topic, result) in enumerate(zip(topics, results), 1):
    print(f"\n{i}. Topic: {topic}")
    print(f"   Result: {result[:100]}...")  # First 100 chars

print("\n✅ Batch processing complete!")

# ========================================================================
# STEP 6: Why LCEL Matters
# ========================================================================
print("\n💡 STEP 6: Why LCEL Matters")
print("-" * 70)

explanation = """
BEFORE LCEL (The Old Way):
- You had to manually manage each component
- No streaming support (had to wait for entire response)
- Async code looked completely different from sync code
- Hard to handle retries and fallbacks
- Code was verbose and error-prone

AFTER LCEL (The New Way):
✅ Declarative: Components composed with simple |
✅ Automatic streaming: .stream() works out of the box
✅ Unified API: Same code for sync AND async (ainvoke, astream)
✅ Composable: Easy to add new components
✅ Production-ready: Handles retries, fallbacks, parallelization

THE CHAIN YOU JUST CREATED:
- Is automatically streaming-ready
- Can be run sync OR async
- Handles errors gracefully
- Scales to complex multi-step pipelines
- Uses the SAME syntax for simple or complex chains
"""

print(explanation)

# ========================================================================
# STEP 7: Demonstrating the Unified LCEL API
# ========================================================================
print("\n🎯 STEP 7: LCEL Methods Summary")
print("-" * 70)

print("""
Every LCEL chain supports these methods:

1. invoke(input) → Synchronous single input
   - Returns complete response
   - Wait for entire output
   - Use when: Need full response before proceeding

2. stream(input) → Synchronous token streaming
   - Yields tokens as they arrive
   - See response in real-time
   - Use when: Building user-facing UIs

3. batch(inputs) → Process multiple inputs
   - Sends multiple requests efficiently
   - Returns list of responses
   - Use when: Processing many items

4. ainvoke(input) → Asynchronous single input
   - Same as invoke but non-blocking
   - Use when: Building async applications

5. astream(input) → Asynchronous streaming
   - Same as stream but non-blocking
   - Use when: Building async UIs

6. abatch(inputs) → Asynchronous batch
   - Same as batch but non-blocking
   - Use when: Processing many items asynchronously

ALL OF THESE WORK ON ANY LCEL CHAIN, NO MATTER HOW COMPLEX!
"""
)

print("\n" + "="*70)
print("✅ DEMO COMPLETE: You've mastered LCEL fundamentals!")
print("="*70)
print("""
KEY TAKEAWAYS:
1. LCEL uses pipe | to compose components declaratively
2. prompt | model | parser = complete, production-ready pipeline
3. Same chain works with invoke(), stream(), batch(), and async versions
4. LCEL is the foundation for all advanced LangChain features
5. This pattern scales to multi-step agents and complex systems

NEXT: Learn about Runnables for more advanced composition patterns!
""")
