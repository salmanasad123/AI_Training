# ============================================================================
# 02_langchain_basic_call.py
# Topic: LangChain Basics - Simple Model Invocation
# OLLAMA EDITION - FREE, LOCAL, NO SUBSCRIPTION NEEDED
# 
# This program demonstrates LangChain's simplified approach to calling LLMs.
# Compare this with 01_basic_llm_api_call.py to see how much cleaner
# and more maintainable LangChain makes the code.
#
# IMPORTANT: Before running this, make sure Ollama is running:
#   1. Download Ollama: https://ollama.ai
#   2. Run: ollama pull mistral
#   3. Keep Ollama running in background
# ============================================================================

from langchain_ollama import OllamaLLM

print("=" * 70)
print("DEMO: LangChain Basic Model Invocation")
print("USING OLLAMA - Free, Local, No Subscription Needed!")
print("=" * 70)
print()

# ============================================================================
# Step 1: Create an Ollama model instance
# This creates a connection to Ollama running locally on your machine
# No API keys needed! No subscription required!
# ============================================================================
print("✅ Step 1: Ollama Model Created")
print("   Model: gemma4:latest (free, runs locally)")
print("   Location: http://localhost:11434")
print()

try:
    # Initialize the Ollama model from LangChain
    # Parameters:
    #   - model: Which model to use from your Ollama installation
    #   - base_url: Where Ollama is running (default: http://localhost:11434)
    #   - temperature: Randomness/creativity (0=deterministic, 1=creative)
    model = OllamaLLM(
        model="gemma4:latest",           # Free model that works well
        base_url="http://localhost:11434",  # Local Ollama server
        temperature=0.7,           # Slightly creative responses
    )
    print("✅ Successfully connected to Ollama!")
except Exception as e:
    print("❌ Error connecting to Ollama!")
    print(f"   Error: {str(e)}")
    print()
    print("TROUBLESHOOTING:")
    print("1. Make sure Ollama is installed: https://ollama.ai")
    print("2. Download model: ollama pull gemma4")
    print("3. Keep Ollama running (listen for it on port 11434)")
    print("4. Try running this program again")
    exit(1)

print()

# ============================================================================
# Step 2: Create a question/prompt
# This is the user input that will be sent to the model
# ============================================================================
question = "What is API testing and why is it important?"

print("✅ Step 2: Question Created")
print(f"   Question: {question}")
print()

# ============================================================================
# Step 3: Invoke the model
# The invoke() method sends the input to the model and returns a response
# 
# LangChain handles:
#   - Formatting input for the model
#   - Making the request
#   - Parsing the response
#   - Returning clean text
# ============================================================================
print("✅ Step 3: Invoking Model...")
print("   (Sending request to local Ollama)")
print()

try:
    # Call the model with the question
    response = model.invoke(question)
    
    print("✅ Step 4: Response Received")
    print()
except Exception as e:
    print(f"❌ Error calling Ollama: {str(e)}")
    print()
    print("Make sure Ollama is running and you have the gemma4 model installed.")
    exit(1)

# ============================================================================
# Step 5: Display the response
# response is now clean text (no complex parsing needed!)
# ============================================================================
print("=" * 70)
print("RESPONSE:")
print("=" * 70)
print(response)
print()

# ============================================================================
# Understanding the Response
# ============================================================================
print("=" * 70)
print("Understanding the Response:")
print("=" * 70)
print()
print(f"Response Type: {type(response)}")
print("Response is: Clean, plain text string")
print()

# ============================================================================
# BENEFITS of Using LangChain
# ============================================================================
print("=" * 70)
print("✅ BENEFITS of LangChain Approach:")
print("=" * 70)
print()
print("✅ 1. CLEAN AND READABLE")
print("   Just 5 lines to invoke a model")
print("   vs 10+ lines with raw HTTP requests")
print()
print("✅ 2. CONSISTENT INTERFACE")
print("   Same .invoke() method works for all LangChain models")
print("   Easy to swap Ollama for other providers")
print()
print("✅ 3. AUTOMATIC RESPONSE PARSING")
print("   LangChain extracts the text for you")
print("   No need to parse JSON manually")
print()
print("✅ 4. UNIFIED CONFIGURATION")
print("   Parameters set once when creating the model")
print("   No need to repeat in every call")
print()
print("✅ 5. COMPOSABLE")
print("   Model can be combined with Prompts, Chains, and other components")
print()
print("✅ 6. FREE AND LOCAL!")
print("   No API key needed")
print("   No subscription costs")
print("   Runs entirely on your machine")
print("   Complete privacy - nothing sent to external servers")
print()

