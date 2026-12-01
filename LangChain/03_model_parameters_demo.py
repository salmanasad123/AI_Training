# ============================================================================
# 03_model_parameters_demo.py
# Topic: Model Parameters - Controlling Model Behavior
# OLLAMA EDITION - FREE, LOCAL, NO SUBSCRIPTION NEEDED
#
# This program shows how to control the model's behavior using parameters:
#   - temperature: Controls randomness/creativity
#   - max_tokens: Limits response length
#   - top_p: Controls diversity of token selection
#
# IMPORTANT: Before running, ensure Ollama is running:
#   1. ollama pull gemma4:latest
#   2. Keep Ollama running in background
# ============================================================================

from langchain_ollama import OllamaLLM

print("=" * 70)
print("DEMO: Model Parameters - Controlling Model Behavior")
print("USING OLLAMA - Free, Local, No Subscription Needed!")
print("=" * 70)
print()

# ============================================================================
# Understanding Model Parameters
# ============================================================================
print("Understanding Model Parameters:")
print()
print("1. TEMPERATURE (0 to 1)")
print("   - 0.0 = Deterministic (always same response)")
print("   - 0.5 = Balanced")
print("   - 1.0 = Maximum creativity/randomness")
print()
print("2. MAX_TOKENS (num_predict in Ollama)")
print("   - Limits the length of generated response")
print("   - Prevents unexpectedly long responses")
print()
print("3. TOP_P (0 to 1)")
print("   - Controls diversity of token selection")
print("   - Lower = More focused/consistent")
print("   - Higher = More diverse")
print()
print("=" * 70)
print()

# Question we'll ask the model multiple times with different parameters
question = "Write a short creative story about an AI learning to paint. Keep it to 2-3 sentences."

# ============================================================================
# Example 1: LOW TEMPERATURE (Deterministic)
# ============================================================================
print("=" * 70)
print("EXAMPLE 1: LOW TEMPERATURE (temperature=0.1)")
print("Expected: Same answer every time (very predictable)")
print("=" * 70)
print()

try:
    # Create model with low temperature (deterministic)
    model_deterministic = OllamaLLM(
        model="gemma4:latest",
        base_url="http://localhost:11434",
        temperature=0.1,  # Very low = very predictable
    )
    
    print("🤖 Calling model with temperature=0.1...")
    response1 = model_deterministic.invoke(question)
    
    print("Response 1:")
    print(response1)
    print()
    
except Exception as e:
    print(f"❌ Error: {str(e)}")
    print("Make sure Ollama is running!")
    exit(1)

# ============================================================================
# Example 2: MEDIUM TEMPERATURE (Balanced)
# ============================================================================
print()
print("=" * 70)
print("EXAMPLE 2: MEDIUM TEMPERATURE (temperature=0.7)")
print("Expected: More creative, but still coherent")
print("=" * 70)
print()

try:
    # Create model with medium temperature (balanced)
    model_balanced = OllamaLLM(
        model="gemma4:latest",
        base_url="http://localhost:11434",
        temperature=0.7,  # Medium = balanced creativity
    )
    
    print("🤖 Calling model with temperature=0.7...")
    response2 = model_balanced.invoke(question)
    
    print("Response 2:")
    print(response2)
    print()
    
except Exception as e:
    print(f"❌ Error: {str(e)}")
    exit(1)

# ============================================================================
# Example 3: HIGH TEMPERATURE (Creative)
# ============================================================================
print()
print("=" * 70)
print("EXAMPLE 3: HIGH TEMPERATURE (temperature=0.95)")
print("Expected: Very creative, potentially strange/surprising")
print("=" * 70)
print()

try:
    # Create model with high temperature (creative)
    model_creative = OllamaLLM(
        model="gemma4:latest",
        base_url="http://localhost:11434",
        temperature=0.95,  # High = very creative
    )
    
    print("🤖 Calling model with temperature=0.95...")
    response3 = model_creative.invoke(question)
    
    print("Response 3:")
    print(response3)
    print()
    
except Exception as e:
    print(f"❌ Error: {str(e)}")
    exit(1)

# ============================================================================
# Example 4: WITH MAX_TOKENS (Limit Response Length)
# ============================================================================
print()
print("=" * 70)
print("EXAMPLE 4: LIMITING RESPONSE LENGTH (num_predict=50)")
print("Expected: Short response due to token limit")
print("=" * 70)
print()

question_long = "Tell me everything you know about machine learning"

try:
    # Create model with max_tokens limit
    # In Ollama, use 'num_predict' parameter instead of 'max_tokens'
    model_limited = OllamaLLM(
        model="gemma4:latest",
        base_url="http://localhost:11434",
        temperature=0.7,
        num_predict=100,  # Ollama parameter for limiting tokens
    )
    
    print("🤖 Calling model with token limit (num_predict=50)...")
    response4 = model_limited.invoke(question_long)
    
    print("Response (should be short):")
    print(response4)
    print()
    
except Exception as e:
    print(f"❌ Error: {str(e)}")
    exit(1)

# ============================================================================
# Example 5: COMPARING PARAMETER EFFECTS
# ============================================================================
print()
print("=" * 70)
print("SUMMARY: Parameter Effects")
print("=" * 70)
print()

print("TEMPERATURE EFFECTS:")
print("  Low (0.1)   → Predictable, consistent, factual")
print("  Medium (0.7)→ Balanced, creative but coherent")
print("  High (0.95) → Creative, surprising, sometimes incoherent")
print()

print("NUM_PREDICT (Max Tokens) EFFECTS:")
print("  Prevents excessively long responses")
print("  Useful for keeping model output concise")
print("  Trade-off: May cut response short")
print()

print("TOP_P EFFECTS (Alternative to Temperature):")
print("  Low (0.1)   → Focused, repetitive")
print("  High (0.9)  → Diverse, varied")
print()

# ============================================================================
# Real-World Usage Tips
# ============================================================================
print("=" * 70)
print("REAL-WORLD USAGE TIPS:")
print("=" * 70)
print()

print("🎯 USE LOW TEMPERATURE (0.1-0.3) FOR:")
print("   - Question answering (consistency matters)")
print("   - Code generation (must be correct)")
print("   - Data extraction (factual accuracy needed)")
print()

print("🎯 USE MEDIUM TEMPERATURE (0.5-0.8) FOR:")
print("   - Creative writing")
print("   - Brainstorming")
print("   - General assistant tasks")
print()

print("🎯 USE HIGH TEMPERATURE (0.8-1.0) FOR:")
print("   - Story/poem generation")
print("   - Idea generation")
print("   - Entertainment")
print()

print("🎯 USE NUM_PREDICT FOR:")
print("   - Ensuring concise responses")
print("   - Preventing runaway generations")
print("   - Mobile/low-bandwidth environments")
print()

# ============================================================================
# Key Insight
# ============================================================================
print("=" * 70)
print("KEY INSIGHT:")
print("=" * 70)
print()
print("Different tasks need different parameters!")
print()
print("Example: Writing a legal contract")
print("  → Use LOW temperature (accuracy critical)")
print("  → Use HIGH num_predict (legal docs can be long)")
print()
print("Example: Brainstorming company names")
print("  → Use HIGH temperature (creative)")
print("  → Use LOW num_predict (names are short)")
print()
print("The key is matching parameters to your use case!")
print()

# ============================================================================
# Ollama-Specific Parameters
# ============================================================================
print("=" * 70)
print("OLLAMA-SPECIFIC PARAMETERS:")
print("=" * 70)
print()
print("Available parameters when using Ollama:")
print("  - model: Which model to use (e.g., 'gemma4:latest')")
print("  - base_url: Where Ollama is running (default: http://localhost:11434)")
print("  - temperature: Randomness (0-1)")
print("  - num_predict: Max tokens to generate")
print("  - top_k: Top K tokens for sampling")
print("  - top_p: Nucleus sampling parameter")
print()
print("All these work locally - no API key needed!")
print("All computations happen on your machine!")
print()
