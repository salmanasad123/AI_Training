# ============================================================================
# 07_conversation_with_history.py
# Topic: Managing Conversation History for Multi-Turn Interactions
# OLLAMA EDITION - FREE, LOCAL, NO SUBSCRIPTION NEEDED
#
# This program demonstrates how to maintain conversation history
# so the model remembers previous messages in a conversation.
# This enables more natural, context-aware interactions.
#
# IMPORTANT: Before running, ensure Ollama is running:
#   1. ollama pull gemma4:latest
#   2. Keep Ollama running in background
# ============================================================================

from langchain_ollama import OllamaLLM
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langchain_core.prompts.chat import ChatPromptTemplate

print("=" * 70)
print("DEMO: Managing Conversation History")
print("USING OLLAMA - Free, Local, No Subscription Needed!")
print("=" * 70)
print()

# ============================================================================
# Step 1: Create Ollama model
# ============================================================================
try:
    model = OllamaLLM(
        model="gemma4:latest",
        base_url="http://localhost:11434",
        temperature=0.7
    )
    print("✅ Ollama model created successfully")
    print("   (Ready for multi-turn conversation!)")
except Exception as e:
    print(f"❌ Error connecting to Ollama: {str(e)}")
    print("Make sure Ollama is running!")
    exit(1)

print()

# ============================================================================
# Example 1: Conversation WITHOUT History
# ============================================================================

print("=" * 70)
print("EXAMPLE 1: Conversation WITHOUT History (Stateless)")
print("=" * 70)
print()
print("Problem: Model doesn't remember previous messages")
print()

# First turn
message1 = HumanMessage("My name is Alice. What is my name?")
print("User: My name is Alice. What is my name?")
try:
    response1 = model.invoke([message1])
    print(f"Assistant: {response1}")
except Exception as e:
    print(f"Error: {str(e)}")

print()

# Second turn (model doesn't have context from first turn!)
message2 = HumanMessage("What did I just tell you?")
print("User: What did I just tell you?")
try:
    response2 = model.invoke([message2])
    print(f"Assistant: {response2}")
except Exception as e:
    print(f"Error: {str(e)}")

print()
print("❌ Notice: Model couldn't answer because it has no history!")
print()

# ============================================================================
# Example 2: Conversation WITH History
# ============================================================================

print("=" * 70)
print("EXAMPLE 2: Conversation WITH History (Stateful)")
print("=" * 70)
print()
print("Solution: Keep conversation history and include in every call")
print()

# Initialize conversation history
conversation_history = [
    SystemMessage("You are a helpful assistant. Remember what the user tells you.")
]

print("Initial System Message:")
print(f"  {conversation_history[0].content}")
print()

# First turn
user_input1 = "My name is Bob."
print(f"User: {user_input1}")

# Add user message to history
conversation_history.append(HumanMessage(user_input1))

# Get response
try:
    response1 = model.invoke(conversation_history)
    print(f"Assistant: {response1}")
    
    # Add assistant response to history
    conversation_history.append(AIMessage(response1))
except Exception as e:
    print(f"Error: {str(e)}")

print()

# Second turn (model HAS context now!)
user_input2 = "What is my name?"
print(f"User: {user_input2}")

# Add user message to history
conversation_history.append(HumanMessage(user_input2))

# Get response (includes full history!)
try:
    response2 = model.invoke(conversation_history)
    print(f"Assistant: {response2}")
    
    # Add assistant response to history
    conversation_history.append(AIMessage(response2))
except Exception as e:
    print(f"Error: {str(e)}")

print()

# Third turn - build on context
user_input3 = "My favorite color is blue. Tell me a joke about it."
print(f"User: {user_input3}")

# Add user message to history
conversation_history.append(HumanMessage(user_input3))

# Get response
try:
    response3 = model.invoke(conversation_history)
    print(f"Assistant: {response3}")
    
    # Add assistant response to history
    conversation_history.append(AIMessage(response3))
except Exception as e:
    print(f"Error: {str(e)}")

print()
print("✅ Success! Model maintains context across turns!")
print()

# ============================================================================
# Example 3: Viewing Conversation History
# ============================================================================

print("=" * 70)
print("EXAMPLE 3: Complete Conversation History")
print("=" * 70)
print()

print("Full conversation exchange:")
print("-" * 70)
for i, message in enumerate(conversation_history):
    msg_type = message.__class__.__name__
    if msg_type == "SystemMessage":
        print(f"[SYSTEM] {message.content}")
    elif msg_type == "HumanMessage":
        print(f"[USER] {message.content}")
    elif msg_type == "AIMessage":
        print(f"[ASSISTANT] {message.content}")
    print()

print("-" * 70)
print(f"Total messages in history: {len(conversation_history)}")
print()

# ============================================================================
# Example 4: Conversation with Context Limit
# ============================================================================

print("=" * 70)
print("EXAMPLE 4: Managing History Size (Token Limits)")
print("=" * 70)
print()
print("In production, conversations can get very long")
print("Solution: Keep only recent N messages")
print()

# Simulate a long conversation by keeping last N messages
def keep_recent_messages(history, system_message, keep_last_n=4):
    """
    Keep system message + last N user/assistant pairs
    This prevents sending too much context to the model
    """
    # Always keep system message
    result = [system_message]
    
    # Find where actual conversation starts (after system message)
    # and keep only the most recent messages
    conversation_part = history[1:] if len(history) > 1 else []
    
    if len(conversation_part) > keep_last_n:
        result.extend(conversation_part[-keep_last_n:])
    else:
        result.extend(conversation_part)
    
    return result

print("Full history size:", len(conversation_history), "messages")
trimmed_history = keep_recent_messages(
    conversation_history,
    conversation_history[0],
    keep_last_n=4
)
print("Trimmed to last 4 messages:", len(trimmed_history), "messages")
print()

print("Trimmed conversation:")
for msg in trimmed_history:
    msg_type = msg.__class__.__name__
    if msg_type == "SystemMessage":
        print(f"[SYSTEM] {msg.content[:50]}...")
    elif msg_type == "HumanMessage":
        print(f"[USER] {msg.content}")
    elif msg_type == "AIMessage":
        print(f"[ASSISTANT] {msg.content[:50]}...")

print()

# ============================================================================
# Example 5: Creating a Simple Chatbot
# ============================================================================

print("=" * 70)
print("EXAMPLE 5: Simple Chatbot with Persistent History")
print("=" * 70)
print()

class SimpleChatbot:
    """A simple chatbot that maintains conversation history"""
    
    def __init__(self, model, system_prompt="You are a helpful assistant."):
        # Initialize with system message
        self.history = [SystemMessage(system_prompt)]
        self.model = model
    
    def chat(self, user_message):
        """Add user message and get response"""
        # Add user message to history
        self.history.append(HumanMessage(user_message))
        
        # Get response from model
        try:
            response = self.model.invoke(self.history)
            # Add assistant response to history
            self.history.append(AIMessage(response))
            return response
        except Exception as e:
            return f"Error: {str(e)}"
    
    def get_history(self):
        """Return conversation history"""
        return self.history
    
    def clear_history(self):
        """Clear conversation history (but keep system message)"""
        self.history = [self.history[0]]

# Create a chatbot instance
print("Creating a chatbot...")
chatbot = SimpleChatbot(
    model=model,
    system_prompt="You are a friendly QA testing expert."
)
print("✅ Chatbot created!")
print()

# Have a conversation
messages = [
    "What is API testing?",
    "Can you give me an example?",
    "What's the most important thing to test?"
]

for user_msg in messages:
    print(f"You: {user_msg}")
    response = chatbot.chat(user_msg)
    print(f"Bot: {response}")
    print()

# Show history size
print(f"Total messages in chatbot history: {len(chatbot.get_history())}")
print()

# ============================================================================
# Key Insights
# ============================================================================

print("=" * 70)
print("KEY INSIGHTS:")
print("=" * 70)
print()
print("✅ 1. HISTORY IS ESSENTIAL FOR MULTI-TURN CONVERSATIONS")
print("   Include all previous messages to maintain context")
print()
print("✅ 2. ALWAYS START WITH SYSTEM MESSAGE")
print("   Sets the assistant's role and behavior")
print()
print("✅ 3. MANAGE HISTORY SIZE")
print("   Long histories = slower + more tokens")
print("   Keep only recent messages when needed")
print()
print("✅ 4. STRUCTURE MATTERS")
print("   SystemMessage → HumanMessage → AIMessage pattern")
print()
print("✅ 5. ALL FREE AND LOCAL!")
print("   No API costs, no cloud dependency")
print()

# ============================================================================
# Real-World Applications
# ============================================================================

print("=" * 70)
print("REAL-WORLD APPLICATIONS:")
print("=" * 70)
print()
print("💬 CHATBOTS & CONVERSATIONAL AI")
print("   - Customer support bots")
print("   - Virtual assistants")
print("   - Personal tutors")
print()
print("🏥 HEALTHCARE CONSULTANTS")
print("   - Symptom checkers")
print("   - Medical advisors")
print()
print("🎓 EDUCATIONAL SYSTEMS")
print("   - Personalized tutoring")
print("   - Homework helpers")
print()
print("🛍️  E-COMMERCE ASSISTANCE")
print("   - Product recommendation")
print("   - Shopping assistants")
print()
print("🔧 TECHNICAL SUPPORT")
print("   - Troubleshooting assistants")
print("   - Debugging helpers")
print()
