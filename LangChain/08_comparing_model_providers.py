# ============================================================================
# 08_comparing_model_providers.py
# Topic: Comparing Different Local Models via Ollama
# OLLAMA EDITION - COMPLETELY FREE, LOCAL, NO SUBSCRIPTION NEEDED
#
# This program demonstrates how to use different models available through
# Ollama without needing any API keys or cloud subscriptions.
# Compare response quality, speed, and style from different models.
#
# IMPORTANT: Before running:
#   1. Download Ollama: https://ollama.ai
#   2. Pull models: ollama pull gemma4:latest (required)
#   3. Optionally: ollama pull neural-chat, ollama pull phi
#   4. Keep Ollama running in background
# ============================================================================

from langchain_ollama import OllamaLLM
import time

print("=" * 70)
print("DEMO: Comparing Local Models via Ollama")
print("COMPLETELY FREE - No API Keys, No Subscriptions!")
print("=" * 70)
print()

# ============================================================================
# Step 1: Explain Available Models
# ============================================================================

print("=" * 70)
print("AVAILABLE MODELS (via Ollama)")
print("=" * 70)
print()
print("Ollama provides access to many free, open-source models:")
print()
print("🤖 gemma4:latest (Recommended for this training)")
print("   - Fast and reliable")
print("   - Good balance of speed and quality")
print("   - Command: ollama pull gemma4:latest")
print()
print("🤖 NEURAL-CHAT")
print("   - Optimized for chat and conversation")
print("   - Command: ollama pull neural-chat")
print()
print("🤖 PHI")
print("   - Lightweight model (excellent for laptops)")
print("   - Very fast")
print("   - Command: ollama pull phi")
print()
print("🤖 LLAMA2")
print("   - Larger, more capable model")
print("   - Slower but higher quality")
print("   - Command: ollama pull llama2")
print()
print("All models are:")
print("  ✅ FREE")
print("  ✅ LOCAL (run on your machine)")
print("  ✅ PRIVATE (no data sent anywhere)")
print("  ✅ NO API KEY NEEDED")
print()

# ============================================================================
# Step 2: Create models for comparison
# ============================================================================

print("=" * 70)
print("CREATING MODELS FOR COMPARISON")
print("=" * 70)
print()

# Dictionary to store models
models_to_test = {}

# List of models to try
model_names = ["gemma4:latest", "neural-chat", "phi", "llama2"]

# Try to create instances for each model
# Note: Models need to be pulled first with "ollama pull <model>"
print("Attempting to connect to available models...")
print()

for model_name in model_names:
    try:
        model = OllamaLLM(
            model=model_name,
            base_url="http://localhost:11434",
            temperature=0.7
        )
        models_to_test[model_name] = model
        print(f"✅ Connected to: {model_name}")
    except Exception as e:
        print(f"❌ Could not connect to {model_name}: {str(e)}")

print()

if not models_to_test:
    print("❌ No models found!")
    print()
    print("Please pull at least one model:")
    print("  ollama pull gemma4:latest")
    print()
    exit(1)

available_models = list(models_to_test.keys())
print(f"✅ Available for comparison: {', '.join(available_models)}")
print()

# ============================================================================
# Step 3: Compare Models with Same Question
# ============================================================================

print("=" * 70)
print("COMPARING MODELS")
print("=" * 70)
print()

# Question to ask all models
test_question = "What is machine learning? Keep it to 2-3 sentences."

print(f"Question: '{test_question}'")
print()

results = {}

for model_name, model in models_to_test.items():
    print(f"🤖 Calling {model_name}...")
    
    try:
        start_time = time.time()
        response = model.invoke(test_question)
        end_time = time.time()
        
        response_time = end_time - start_time
        
        results[model_name] = {
            "response": response,
            "time": response_time
        }
        
        print(f"   Time taken: {response_time:.2f} seconds")
        print(f"   Response: {response[:200]}...")
        print()
    except Exception as e:
        print(f"   Error: {str(e)}")
        print()

# ============================================================================
# Step 4: Compare Results
# ============================================================================

print("=" * 70)
print("COMPARISON SUMMARY")
print("=" * 70)
print()

print("Response Times (Speed Comparison):")
print("-" * 70)
if results:
    # Find fastest and slowest
    fastest_model = min(results.items(), key=lambda x: x[1]["time"])
    slowest_model = max(results.items(), key=lambda x: x[1]["time"])
    
    for model_name, data in results.items():
        time_taken = data["time"]
        bar_length = int(time_taken * 10)  # Rough visualization
        print(f"{model_name:15} {time_taken:6.2f}s {'█' * bar_length}")
    
    print()
    print(f"⚡ Fastest: {fastest_model[0]} ({fastest_model[1]['time']:.2f}s)")
    print(f"🐢 Slowest: {slowest_model[0]} ({slowest_model[1]['time']:.2f}s)")

print()

# ============================================================================
# Step 5: Quality Comparison
# ============================================================================

print("=" * 70)
print("FULL RESPONSES (Quality Comparison):")
print("=" * 70)
print()

for model_name, data in results.items():
    print(f"--- {model_name.upper()} ---")
    print(data["response"])
    print()

# ============================================================================
# Step 6: Characteristics of Each Model
# ============================================================================

print("=" * 70)
print("MODEL CHARACTERISTICS")
print("=" * 70)
print()

characteristics = {
    "gemma4:latest": {
        "size": "7B parameters",
        "speed": "Fast",
        "quality": "High",
        "best_for": "General purpose, balanced performance",
        "memory": "~5GB"
    },
    "neural-chat": {
        "size": "7B parameters",
        "speed": "Medium",
        "quality": "High",
        "best_for": "Conversation and chat tasks",
        "memory": "~5GB"
    },
    "phi": {
        "size": "2.7B parameters",
        "speed": "Very Fast",
        "quality": "Good",
        "best_for": "Low-resource devices, real-time responses",
        "memory": "~2GB"
    },
    "llama2": {
        "size": "7B or 13B parameters",
        "speed": "Medium",
        "quality": "Very High",
        "best_for": "Complex reasoning, detailed responses",
        "memory": "~8-16GB"
    }
}

for model_name in available_models:
    if model_name in characteristics:
        props = characteristics[model_name]
        print(f"📊 {model_name.upper()}:")
        for key, value in props.items():
            print(f"   {key.capitalize():12} {value}")
        print()

# ============================================================================
# Step 7: How to Choose
# ============================================================================

print("=" * 70)
print("HOW TO CHOOSE A MODEL:")
print("=" * 70)
print()
print("🎯 For Quick Demos & Prototyping:")
print("   → Use PHI (fastest, smallest)")
print()
print("🎯 For Training & Learning:")
print("   → Use gemma4:latest (best balance)")
print()
print("🎯 For Chat Applications:")
print("   → Use NEURAL-CHAT")
print()
print("🎯 For Best Quality:")
print("   → Use LLAMA2 (if you have enough RAM)")
print()

# ============================================================================
# Step 8: Switching Models is Easy!
# ============================================================================

print("=" * 70)
print("KEY ADVANTAGE: EASY MODEL SWITCHING")
print("=" * 70)
print()
print("With Ollama and LangChain, switching models is simple!")
print()
print("Code to create gemma4:latest:")
print("  model = OllamaLLM(model='gemma4:latest', ...)")
print()
print("Code to create Neural-Chat:")
print("  model = OllamaLLM(model='neural-chat', ...)")
print()
print("⚠️ THAT'S IT! No other code changes needed!")
print()
print("All Ollama models use the same interface,")
print("so you can swap them out without rewriting your application!")
print()

# ============================================================================
# Step 9: Cost Comparison
# ============================================================================

print("=" * 70)
print("💰 COST COMPARISON")
print("=" * 70)
print()

print("CLOUD API PRICING (per 1M tokens):")
print("-" * 70)
print("OpenAI GPT-3.5    → $0.50 - $1.50")
print("OpenAI GPT-4      → $3.00 - $6.00")
print("Claude 3 Sonnet   → $0.50")
print("Claude 3 Opus     → $3.00")
print()

print("OLLAMA LOCAL MODELS:")
print("-" * 70)
print("All models → 💰 $0.00 (completely free!)")
print()
print("Additional Benefits:")
print("  ✅ No API key needed")
print("  ✅ No subscription")
print("  ✅ No network costs")
print("  ✅ No data privacy concerns")
print("  ✅ Works offline")
print("  ✅ Instant responses (no network latency)")
print()

# ============================================================================
# Summary
# ============================================================================

print("=" * 70)
print("SUMMARY: Why Use Ollama?")
print("=" * 70)
print()
print("🎯 NO COST")
print("   - All models are free")
print("   - No API fees")
print("   - No subscription required")
print()
print("🎯 NO DEPENDENCY")
print("   - Runs locally")
print("   - Works offline")
print("   - No external services")
print()
print("🎯 FULL CONTROL")
print("   - Choose any model")
print("   - Customize parameters")
print("   - No usage limits")
print()
print("🎯 PRIVACY")
print("   - No data sent anywhere")
print("   - Everything stays on your machine")
print("   - Perfect for sensitive data")
print()
print("🎯 PRODUCTION READY")
print("   - Multiple model options")
print("   - Consistent interface")
print("   - Reliable performance")
print()

print("=" * 70)
print("NEXT STEPS:")
print("=" * 70)
print()
print("1. Try different models with your own questions")
print("2. Find the best model for YOUR use case")
print("3. Build applications with confidence")
print("4. Share with colleagues (completely free!)")
print()
