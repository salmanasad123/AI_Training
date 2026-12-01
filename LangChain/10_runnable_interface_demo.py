"""
========================================================================
PROGRAM 10: Runnable Interface - Custom Components and Composition
========================================================================

CONCEPT: Everything in LCEL implements the Runnable protocol, which 
provides a unified API: invoke(), stream(), batch(), and async versions.

RUNNABLE PRIMITIVES:
1. RunnablePassthrough: Passes input unchanged (preserves context)
2. RunnableLambda: Converts any Python function into a chain component
3. RunnableParallel: Runs independent components concurrently

THE RUNNABLE INTERFACE:
Every Runnable has these methods:
- invoke(input): Run synchronously on single input
- stream(input): Stream response token-by-token
- batch(inputs): Run on multiple inputs efficiently
- ainvoke(), astream(), abatch(): Async versions

This demo shows how to build custom components and compose them into 
powerful pipelines using the Runnable interface.
========================================================================
"""

from langchain_core.runnables import (
    RunnablePassthrough, 
    RunnableLambda,
    RunnableParallel,
)
from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import OllamaLLM
from langchain_core.output_parsers import StrOutputParser

print("\n" + "="*70)
print("DEMO 10: Runnable Interface - Custom Components")
print("="*70)

# ========================================================================
# PART 1: RunnablePassthrough
# ========================================================================
print("\n📌 PART 1: RunnablePassthrough")
print("-" * 70)

print("""
RunnablePassthrough does one thing: passes its input through unchanged.
This is useful for:
1. Passing data unchanged through a chain
2. Preserving context that multiple components need
3. Creating "split" branches in a pipeline

Example: If you need both the original input AND processed output
""")

# Simple demo
print("\nDemo: Passing data through unchanged")
passthrough = RunnablePassthrough()
test_input = {"name": "Alice", "age": 30}
print(f"Input: {test_input}")
result = passthrough.invoke(test_input)
print(f"Output: {result}")
print("✅ Notice: Input and output are identical!")

# ========================================================================
# PART 2: RunnableLambda - Converting Functions to Runnables
# ========================================================================
print("\n📌 PART 2: RunnableLambda - Custom Functions as Components")
print("-" * 70)

print("""
RunnableLambda wraps a Python function so it works in LCEL pipelines.
This lets you:
1. Add custom processing logic to your chain
2. Use any Python function in a pipeline
3. Transform data between pipeline stages

Key: Type hints and docstrings are IMPORTANT for LCEL!
""")

# Example 1: Simple formatter
def format_topic_uppercase(text: str) -> str:
    """Convert topic to uppercase for emphasis in prompts."""
    return text.strip().upper()

print("\n✓ Creating formatter function...")
formatter = RunnableLambda(format_topic_uppercase)

test_topic = "  machine learning  "
print(f"Input: '{test_topic}'")
formatted = formatter.invoke(test_topic)
print(f"Output: '{formatted}'")
print("✅ Function converted to Runnable!")

# Example 2: Data transformer
def add_context(topic: str) -> dict:
    """Add educational context to the topic."""
    return {
        "topic": topic,
        "level": "intermediate",
        "include_examples": True
    }

print("\n✓ Creating data transformer...")
transformer = RunnableLambda(add_context)
context = transformer.invoke("Neural Networks")
print(f"Output: {context}")
print("✅ Transformed input into structured data!")

# ========================================================================
# PART 3: Combining Components into a Pipeline
# ========================================================================
print("\n📌 PART 3: Combining Runnables into Pipelines")
print("-" * 70)

print("""
You can chain multiple Runnables together:
1. Transform input with RunnableLambda
2. Pass through unchanged with RunnablePassthrough
3. Send to model and parse output

The | operator composes these into a single pipeline.
""")

# Create model and parser
model = OllamaLLM(
    model="neural-chat",
    base_url="http://localhost:11434",
    temperature=0.7,
)
parser = StrOutputParser()

# Create prompt
prompt = ChatPromptTemplate.from_template("""
You are an expert at explaining concepts.
Topic: {topic}
Level: {level}

Explain this concept in a {level} way. Include a practical example.""")

# ADVANCED PATTERN: Passthrough with dictionary unpacking
# This preserves the original input while also processing it
print("\n✓ Creating pipeline with RunnablePassthrough...")

# Method 1: Using dict unpacking with RunnablePassthrough
# This passes through the original topic, then adds context
pipeline = (
    {"topic": RunnablePassthrough()}
    | RunnableLambda(add_context)  # Adds level and examples flag
    | prompt  # Uses topic and level from the dict
    | model
    | parser
)

print("✅ Pipeline created!")
print("\nExecuting pipeline with topic 'Transformers'...")
result = pipeline.invoke("Transformers")
print("-" * 70)
print(result)
print("-" * 70)

# ========================================================================
# PART 4: RunnableParallel - Concurrent Component Execution
# ========================================================================
print("\n📌 PART 4: RunnableParallel - Running Components Concurrently")
print("-" * 70)

print("""
RunnableParallel runs multiple independent components at the same time.
This is powerful for:
1. Generating multiple perspectives on input
2. Computing different features simultaneously
3. Building multi-output systems

Benefit: Faster execution (parallel > sequential)
""")

# Create multiple processors
def analyze_complexity(text: str) -> str:
    """Analyze the complexity of a topic."""
    if len(text) > 20:
        return "Complex topic - requires background knowledge"
    return "Simple topic - beginner-friendly"

def suggest_audience(text: str) -> str:
    """Suggest who should learn this."""
    return f"Best for: AI enthusiasts interested in {text}"

# Create Runnable versions
complexity_analyzer = RunnableLambda(analyze_complexity)
audience_suggester = RunnableLambda(suggest_audience)

print("\n✓ Creating parallel pipeline...")
parallel_chain = RunnableParallel({
    "topic": RunnablePassthrough(),  # Pass original through
    "complexity": complexity_analyzer,  # Analyze complexity
    "audience": audience_suggester,  # Suggest audience
})

test_topic = "Attention Mechanisms in Transformers"
print(f"Input: '{test_topic}'")
print("\nRunning all analyses in parallel...")

result = parallel_chain.invoke(test_topic)
print("\n✅ Parallel results:")
for key, value in result.items():
    print(f"  {key}: {value}")

# ========================================================================
# PART 5: Combining Passthrough and Lambda in Complex Chains
# ========================================================================
print("\n📌 PART 5: Advanced Pattern - Preserving Context")
print("-" * 70)

print("""
Advanced Pattern: Use RunnablePassthrough to preserve the original input
while processing it. This is useful when you need:
1. Original input + processed output
2. Multiple transformations of the same data
3. Context needed in later pipeline stages

Pattern:
  {"key": RunnablePassthrough() | transformer | model}
""")

# Real-world example: QA with metadata
def extract_intent(question: str) -> str:
    """Extract the core intent from a question."""
    if "how" in question.lower():
        return "how-to"
    elif "what" in question.lower():
        return "definition"
    return "general"

intent_extractor = RunnableLambda(extract_intent)

# Combine into a structured output
print("\n✓ Creating question analysis pipeline...")
qa_pipeline = RunnableParallel({
    "original_question": RunnablePassthrough(),
    "intent": RunnablePassthrough() | intent_extractor,
})

question = "How do transformers work in deep learning?"
print(f"Input: '{question}'")

analysis = qa_pipeline.invoke(question)
print("\n✅ Analysis result:")
for key, value in analysis.items():
    print(f"  {key}: {value}")

# ========================================================================
# PART 6: Runnable Methods Summary
# ========================================================================
print("\n📌 PART 6: All Runnable Methods")
print("-" * 70)

print("""
Every component in LCEL is a Runnable. Here's the complete API:

SYNCHRONOUS METHODS:
1. invoke(input) → Run on single input, wait for result
   chain.invoke({"topic": "AI"})
   
2. stream(input) → Stream tokens as they arrive
   for chunk in chain.stream({"topic": "AI"}):
       print(chunk, end="", flush=True)
   
3. batch(inputs) → Run multiple inputs efficiently
   results = chain.batch([{"topic": t} for t in topics])

ASYNCHRONOUS METHODS (for async applications):
4. ainvoke(input) → Async version of invoke
   result = await chain.ainvoke({"topic": "AI"})
   
5. astream(input) → Async version of stream
   async for chunk in chain.astream({"topic": "AI"}):
       print(chunk, end="", flush=True)
   
6. abatch(inputs) → Async version of batch
   results = await chain.abatch(inputs)

THE KEY ADVANTAGE:
Every Runnable supports all 6 methods automatically!
No matter how complex your pipeline, the same simple API works.
""")

# ========================================================================
# PART 7: Why Runnables Matter
# ========================================================================
print("\n💡 PART 7: Why Runnables Are Powerful")
print("-" * 70)

explanation = """
RUNNABLE BENEFITS:

1. UNIFIED INTERFACE:
   - Every component (prompt, model, parser, custom function) is a Runnable
   - Same methods work on simple chains or complex pipelines
   - Consistency across your codebase

2. COMPOSABILITY:
   - Use | to combine Runnables into new Runnables
   - Create higher-level components from simpler ones
   - Easy to test and debug individual components

3. ASYNC SUPPORT:
   - ainvoke(), astream(), abatch() work automatically
   - No need to rewrite code for async
   - Build scalable, non-blocking applications

4. STREAMING:
   - stream() works on any Runnable
   - See responses in real-time
   - Better UX for user-facing applications

5. PERFORMANCE:
   - Automatic optimization and parallelization
   - Built-in retry logic
   - Fallback support

REAL-WORLD USE CASES:
- RunnableLambda: Custom validation, transformation, API calls
- RunnablePassthrough: Preserving context, multi-branch pipelines
- RunnableParallel: Multiple analyses, feature extraction, A/B testing
"""

print(explanation)

print("\n" + "="*70)
print("✅ DEMO COMPLETE: You've mastered the Runnable Interface!")
print("="*70)
print("""
KEY TAKEAWAYS:
1. RunnablePassthrough preserves input unchanged
2. RunnableLambda converts Python functions into chain components
3. RunnableParallel runs multiple components concurrently
4. All Runnables share the same interface: invoke, stream, batch + async
5. Runnables enable complex, composable pipelines with simple syntax

NEXT: Learn about structured outputs with Pydantic for guaranteed schemas!
""")
