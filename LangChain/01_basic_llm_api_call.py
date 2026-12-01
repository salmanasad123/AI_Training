# ============================================================================
# 01_basic_llm_api_call.py
# Topic: Direct LLM API Integration (Why we need frameworks)
# OLLAMA EDITION - FREE, LOCAL, NO SUBSCRIPTION NEEDED
# 
# This program demonstrates the BASIC and RAW approach of calling an LLM API
# directly WITHOUT using LangChain. This shows the pain points that LangChain
# solves.
#
# IMPORTANT: Before running this, make sure Ollama is running:
#   1. Download Ollama: https://ollama.ai
#   2. Run: ollama pull gemma4
#   3. Keep Ollama running in background (it listens on localhost:11434)
# ============================================================================

import requests
import json

print("=" * 70)
print("DEMO: Direct LLM API Call (Without LangChain)")
print("USING OLLAMA - Free, Local, No Subscription Needed!")
print("=" * 70)
print()

# ============================================================================
# Check if Ollama is running
# ============================================================================
try:
    # Try to reach Ollama API endpoint
    response = requests.get("http://localhost:11434/api/tags")
    if response.status_code == 200:
        print("✅ Ollama is running!")
        available_models = response.json()
        print(f"   Available models: {[m['name'].split(':')[0] for m in available_models.get('models', [])]}")
    else:
        print("❌ Ollama is not responding. Make sure Ollama is running.")
        print("   Start Ollama and try again.")
        exit(1)
except requests.exceptions.ConnectionError:
    print("❌ Cannot connect to Ollama at http://localhost:11434")
    print()
    print("SETUP INSTRUCTIONS:")
    print("1. Download Ollama from: https://ollama.ai")
    print("2. Install and start Ollama application")
    print("3. Open terminal and run: ollama pull gemma4")
    print("4. Keep Ollama running (listens on localhost:11434)")
    print("5. Then run this program again")
    exit(1)

print()

# ============================================================================
# DIRECT API CALL TO OLLAMA (Without LangChain)
# This demonstrates the low-level, repetitive nature of direct API calls
# ============================================================================

print("=" * 70)
print("Making Direct API Call to Ollama...")
print("=" * 70)
print()

# This is the PAIN POINT: Direct API calls are verbose and repetitive
# Every time you want to call an LLM, you need to write this:

# 1. Build the request manually with proper structure
prompt = "What is API testing? Keep it to 2 sentences."

# 2. Create the request payload
payload = {
    # 3. Specify the model name (in Ollama format)
    "model": "gemma4:latest",
    
    # 4. Set the prompt/input
    "prompt": prompt,
    
    # 5. Set parameters individually for each call
    "temperature": 0.7,  # Controls randomness
    "stream": False      # Don't stream, wait for full response
}

print("Making request to Ollama...")
print(f"Model: gemma4:latest")
print(f"Prompt: {prompt}")
print()

try:
    # 6. Make HTTP POST request to Ollama API endpoint
    response = requests.post(
        "http://localhost:11434/api/generate",  # Ollama endpoint
        json=payload,
        timeout=30  # 30 second timeout
    )
    
    # 7. Check if request was successful
    if response.status_code == 200:
        # 8. Extract the response text from complex response object
        result = response.json()
        answer = result.get("response", "No response received")
        
        print("=" * 70)
        print("RESPONSE:")
        print("=" * 70)
        print(answer)
        print()
    else:
        print(f"❌ Error: {response.status_code}")
        print(response.text)
except requests.exceptions.Timeout:
    print("❌ Request timed out. Ollama may be overloaded.")
except requests.exceptions.ConnectionError:
    print("❌ Cannot connect to Ollama. Make sure it's running.")

print()

# ============================================================================
# PAIN POINTS of Direct API Integration:
# ============================================================================
print("=" * 70)
print("PAIN POINTS of Direct API Integration:")
print("=" * 70)
print()
print("❌ 1. VERBOSE REQUEST STRUCTURE")
print("   Need to manually build JSON payload")
print("   Different structure for each provider")
print()
print("❌ 2. RESPONSE HANDLING IS COMPLEX")
print("   Need to parse JSON manually")
print("   Need to know exact response structure")
print()
print("❌ 3. ERROR HANDLING IS REPETITIVE")
print("   Try-except blocks needed in every call")
print("   No standard way to handle errors")
print()
print("❌ 4. CONFIGURATION SCATTERED")
print("   Temperature, timeouts set in each call")
print("   No reusable component structure")
print()
print("❌ 5. URL/ENDPOINT HARDCODED")
print("   Would need to change in many places")
print("   Easy to make mistakes")
print()

print("=" * 70)
print("✅ SOLUTION: Use LangChain!")
print("   See 02_langchain_basic_call.py for how LangChain solves this")
print("=" * 70)

