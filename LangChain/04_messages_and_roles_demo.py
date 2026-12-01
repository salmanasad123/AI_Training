# ============================================================================
# 04_messages_and_roles_demo.py
# Topic: Chat Models, Messages, and Roles (System, User, Assistant)
# OLLAMA EDITION - FREE, LOCAL, NO SUBSCRIPTION NEEDED
#
# This program demonstrates how to structure conversations using
# role-based messages (System, User, Assistant) for better control
# over model behavior with Ollama.
#
# IMPORTANT: Before running, ensure Ollama is running:
#   1. ollama pull gemma4:latest
#   2. Keep Ollama running in background
# ============================================================================

from langchain_ollama import OllamaLLM
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from langchain_core.prompts.chat import ChatPromptTemplate

print("=" * 70)
print("DEMO: Messages and Roles (System, User, Assistant)")
print("USING OLLAMA - Free, Local, No Subscription Needed!")
print("=" * 70)
print()

# ============================================================================
# Step 1: Create a model
# ============================================================================
try:
    model = OllamaLLM(
        model="gemma4:latest",
        base_url="http://localhost:11434",
        temperature=0.0
    )
    print("✅ Ollama model created successfully")
except Exception as e:
    print(f"❌ Error connecting to Ollama: {str(e)}")
    print("Make sure Ollama is running!")
    exit(1)

print()

# ============================================================================
# Understanding Message Types
# ============================================================================
print("=" * 70)
print("UNDERSTANDING MESSAGE TYPES:")
print("=" * 70)
print()
print("1. SystemMessage:")
print("   - Sets the role/persona of the assistant")
print("   - Provides instructions for behavior")
print("   - Example: 'You are a QA expert'")
print()
print("2. HumanMessage:")
print("   - Represents user input")
print("   - The question or statement from the user")
print()
print("3. AIMessage:")
print("   - Represents assistant responses")
print("   - Used in conversation history")
print()

# ============================================================================
# Example 1: Simple Message (Just User Input)
# ============================================================================

print()
print("=" * 70)
print("EXAMPLE 1: Simple User Message (No System Role)")
print("=" * 70)
print()
print("Code:")
print("  messages = [")
print("      HumanMessage('What is API testing?')")
print("  ]")
print()

messages_simple = [
    HumanMessage("What is API testing?")
]

print("🤖 Sending to model...")
try:
    response = model.invoke(messages_simple)
    print()
    print("Response:")
    print("-" * 70)
    print(response)
    print("-" * 70)
    print()
    print("Note: Model responds naturally, but without defined role/persona")
except Exception as e:
    print(f"Error: {str(e)}")

print()

# ============================================================================
# Example 2: System + User Messages (Defined Role)
# ============================================================================

print()
print("=" * 70)
print("EXAMPLE 2: System Message + User Message (With Persona)")
print("=" * 70)
print()
print("Code:")
print("  messages = [")
print("      SystemMessage('You are a QA engineering expert.'),")
print("      HumanMessage('What is API testing?')")
print("  ]")
print()

messages_with_system = [
    SystemMessage("You are a QA engineering expert with 15 years of experience."),
    HumanMessage("What is API testing?")
]

print("🤖 Sending to model...")
try:
    response = model.invoke(messages_with_system)
    print()
    print("Response:")
    print("-" * 70)
    print(response)
    print("-" * 70)
    print()
    print("Note: Response reflects the QA expert persona set by System message")
except Exception as e:
    print(f"Error: {str(e)}")

print()

# ============================================================================
# Example 3: Multiple System Instructions
# ============================================================================

print()
print("=" * 70)
print("EXAMPLE 3: System Message With Multiple Constraints")
print("=" * 70)
print()

system_prompt = """You are a QA training instructor.
Your task is to:
1. Explain concepts clearly for beginners
2. Use real-world examples
3. Keep responses concise (2-3 sentences)
4. Use simple language, avoid jargon"""

print("System Prompt:")
print("-" * 70)
print(system_prompt)
print("-" * 70)
print()

messages_detailed_system = [
    SystemMessage(system_prompt),
    HumanMessage("What is API testing?")
]

print("🤖 Sending to model...")
try:
    response = model.invoke(messages_detailed_system)
    print()
    print("Response:")
    print("-" * 70)
    print(response)
    print("-" * 70)
    print()
    print("Note: Response follows ALL the constraints from System message")
except Exception as e:
    print(f"Error: {str(e)}")

print()

# ============================================================================
# Example 4: Simulating a Conversation (Multi-turn)
# ============================================================================

print()
print("=" * 70)
print("EXAMPLE 4: Multi-Turn Conversation (Conversation History)")
print("=" * 70)
print()

# This simulates a conversation history
conversation_history = [
    SystemMessage("You are a helpful QA assistant. Be concise."),
    HumanMessage("What is API testing?"),
    AIMessage("API testing is testing the application programming interface (API) directly, checking its functionality, reliability, performance, and security without using the GUI."),
    HumanMessage("Why is it important?"),
]

print("Conversation History:")
print("-" * 70)
for msg in conversation_history:
    if isinstance(msg, SystemMessage):
        print(f"[SYSTEM] {msg.content}")
    elif isinstance(msg, HumanMessage):
        print(f"[USER] {msg.content}")
    elif isinstance(msg, AIMessage):
        print(f"[ASSISTANT] {msg.content}")
print("-" * 70)
print()

print("🤖 Getting response for follow-up question...")
try:
    response = model.invoke(conversation_history)
    print()
    print("Response to 'Why is it important?':")
    print("-" * 70)
    print(response)
    print("-" * 70)
    print()
    print("Note: Model understands context from conversation history")
except Exception as e:
    print(f"Error: {str(e)}")

print()

# ============================================================================
# Example 5: Different System Personas
# ============================================================================

print()
print("=" * 70)
print("EXAMPLE 5: Same Question, Different System Personas")
print("=" * 70)
print()

question = "Explain machine learning"

personas = {
    "Beginner Instructor": "Explain like I'm a 10-year-old child. Use simple words and examples from everyday life.",
    "Technical Expert": "Explain with mathematical rigor and technical depth. Assume advanced knowledge.",
    "Business Consultant": "Explain how it benefits business. Focus on ROI and business applications.",
}

for persona_name, persona_instruction in personas.items():
    print()
    print(f"--- Persona: {persona_name} ---")
    print(f"Instruction: {persona_instruction}")
    print()
    
    messages = [
        SystemMessage(persona_instruction),
        HumanMessage(question),
    ]
    
    print("🤖 Calling model...")
    try:
        response = model.invoke(messages)
        print("Response:")
        print(response[:300] + "..." if len(response) > 300 else response)
        print()
    except Exception as e:
        print(f"Error: {str(e)}")

print()

# ============================================================================
# Key Insights
# ============================================================================

print("=" * 70)
print("KEY INSIGHTS:")
print("=" * 70)
print()
print("✅ 1. SYSTEM MESSAGES SHAPE BEHAVIOR")
print("   Change the system message to change how the model responds")
print()
print("✅ 2. CONVERSATION HISTORY MATTERS")
print("   Include previous messages so model understands context")
print()
print("✅ 3. MESSAGE STRUCTURE IS STANDARD")
print("   SystemMessage → HumanMessage → AIMessage pattern used everywhere")
print()
print("✅ 4. PRECISE PROMPTS = BETTER RESPONSES")
print("   Clear instructions in SystemMessage lead to better results")
print()
print("✅ 5. ALL FREE AND LOCAL!")
print("   No API costs, all running on your machine")
print()

# ============================================================================
# Real-World Applications
# ============================================================================

print("=" * 70)
print("REAL-WORLD APPLICATIONS:")
print("=" * 70)
print()
print("🎯 Customer Support Bot:")
print("   SystemMessage: 'You are a helpful customer service representative'")
print("   HumanMessage: User questions")
print()
print("🎯 Code Review Assistant:")
print("   SystemMessage: 'You are an expert code reviewer'")
print("   HumanMessage: Code snippets to review")
print()
print("🎯 Language Tutor:")
print("   SystemMessage: 'You are a language teacher'")
print("   HumanMessage: Student questions")
print()
print("🎯 Document Analyzer:")
print("   SystemMessage: 'Extract key information from documents'")
print("   HumanMessage: Document content")
print()
