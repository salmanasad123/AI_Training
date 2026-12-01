"""
========================================================================
PROGRAM 12: Managing Conversation History and Memory
========================================================================

CONCEPT: LLMs are stateless - they have no memory of previous 
conversations. Each request starts fresh. To create a conversational
AI, we must explicitly manage and pass the full conversation history
to the model on every request.

THE CORE PROBLEM:
- LLMs are pure functions: f(prompt) → completion
- They don't store conversation history
- They don't learn from conversations
- Each request is independent

THE SOLUTION: Explicit History Management
1. Store all past messages (user and assistant)
2. Include full history in every prompt
3. Use MessagesPlaceholder to inject history at the right place
4. Use RunnableWithMessageHistory to automate this

HOW IT WORKS:
Turn 1: 
  User: "Hi, I'm Alice"
  History: []
  Prompt sent: [User message]
  Model: "Hello Alice"

Turn 2:
  User: "What's my name?"
  History: [User: "Hi, I'm Alice", Assistant: "Hello Alice"]
  Prompt sent: [System] + [History] + [User message]
  Model: "Your name is Alice"

THIS IS WHY CHAT APIs ALWAYS TAKE FULL HISTORY!
========================================================================
"""

from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage, AIMessage, BaseMessage
from langchain_ollama import OllamaLLM
from langchain_core.output_parsers import StrOutputParser
from typing import List

print("\n" + "="*70)
print("DEMO 12: Managing Conversation History and Memory")
print("="*70)

# ========================================================================
# PART 1: Understanding the Problem
# ========================================================================
print("\n📌 PART 1: The Statelessness Problem")
print("-" * 70)

print("""
DEMONSTRATION: LLM Without Memory
""")

model = OllamaLLM(
    model="gemma4:latest",
    base_url="http://localhost:11434",
    temperature=0.7,
)

# Request 1: Tell the model something
print("\nRequest 1: Introduce yourself to the model")
print("-" * 50)
message1 = "Hi! My name is Charlie and I love machine learning."
print(f"User: {message1}")
response1 = model.invoke(message1)
print(f"Model: {response1[:200]}...")

# Request 2: Ask if it remembers
print("\n\nRequest 2: Does the model remember?")
print("-" * 50)
message2 = "What is my name?"
print(f"User: {message2}")
response2 = model.invoke(message2)
print(f"Model: {response2[:300]}...")

print("""
⚠️ NOTICE: The model doesn't remember your name!
It has no context from the previous message.
Each request is completely independent.

This is WHY we need explicit memory management.
""")

# ========================================================================
# PART 2: Message Types in LangChain
# ========================================================================
print("\n📌 PART 2: Message Types and Message History")
print("-" * 70)

print("""
LangChain uses Message objects to represent conversation history:

1. HumanMessage: What the user says
2. AIMessage: What the assistant says
3. SystemMessage: Instructions for the model
4. ToolMessage: Response from tool calls
5. ChatMessage: Generic message with arbitrary role

Each message has:
- content: The actual text
- role: Who said it (user, assistant, system)
""")

# Create a conversation history
print("\n✓ Creating conversation history...")
history: List[BaseMessage] = []

# Turn 1
user_msg_1 = HumanMessage("Hi! I'm Diana and I work in QA.")
ai_msg_1 = AIMessage("Hello Diana! That's great. QA is crucial for software quality.")

history.append(user_msg_1)
history.append(ai_msg_1)
print("Turn 1 added to history")

# Turn 2
user_msg_2 = HumanMessage("What field do I work in?")
ai_msg_2 = AIMessage("You work in QA (Quality Assurance).")

history.append(user_msg_2)
history.append(ai_msg_2)
print("Turn 2 added to history")

print(f"\n✅ History contains {len(history)} messages:")
for i, msg in enumerate(history, 1):
    print(f"  {i}. {msg.__class__.__name__}: {msg.content[:50]}...")

# ========================================================================
# PART 3: MessagesPlaceholder - Injecting History into Prompts
# ========================================================================
print("\n📌 PART 3: MessagesPlaceholder - Where to Inject History")
print("-" * 70)

print("""
MessagesPlaceholder is a special prompt component that marks where 
the conversation history should be injected.

The pattern:
1. Add SystemMessage (always first)
2. Add MessagesPlaceholder (where history goes)
3. Add current UserMessage (always last)

This ensures the prompt structure:
[System Instructions] + [Conversation History] + [Current Question]
""")

# Create a prompt with history placeholder
print("\n✓ Creating prompt template with MessagesPlaceholder...")

prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a helpful QA engineering expert. Use your knowledge of the previous conversation to answer follow-up questions."),
    MessagesPlaceholder(variable_name="history"),
    ("user", "{question}"),
])

print("✅ Prompt structure:")
print("  1. System message: Sets the role and behavior")
print("  2. MessagesPlaceholder(history): Will be replaced with conversation history")
print("  3. User message: Current question")

# ========================================================================
# PART 4: Stateful Conversation - With Memory
# ========================================================================
print("\n📌 PART 4: Stateful Conversation With History")
print("-" * 70)

print("""
Now let's create a conversation that remembers context.
We'll:
1. Build conversation history step by step
2. Include full history in each request
3. See the model correctly reference previous context
""")

# Start fresh conversation with history tracking
conversation_history: List[BaseMessage] = []

print("\nStarting new conversation...")

# Helper function to get response with history
def chat_with_history(question: str):
    """Send a question with full conversation history."""
    # Create the prompt input
    prompt_input = {
        "history": conversation_history,  # Include all previous messages
        "question": question,
    }
    
    # Send to model
    response = (prompt | model | StrOutputParser()).invoke(prompt_input)
    
    # Store in history
    conversation_history.append(HumanMessage(question))
    conversation_history.append(AIMessage(response))
    
    return response

# Turn 1: Introduce yourself
print("\n🔄 Turn 1: Introduction")
print("-" * 50)
q1 = "Hi! I'm Eve and I specialize in automated testing."
print(f"You: {q1}")
a1 = chat_with_history(q1)
print(f"Assistant: {a1[:200]}...")

# Turn 2: Ask model to recall
print("\n🔄 Turn 2: Recall Test")
print("-" * 50)
q2 = "What's my name and what do I specialize in?"
print(f"You: {q2}")
a2 = chat_with_history(q2)
print(f"Assistant: {a2[:200]}...")

print("\n✅ SUCCESS! The model remembered your name and specialization!")
print(f"History length: {len(conversation_history)} messages")

# ========================================================================
# PART 5: Understanding Token Consumption
# ========================================================================
print("\n📌 PART 5: Token Efficiency and Context Window Limits")
print("-" * 70)

print(f"""
IMPORTANT: We're sending the ENTIRE history with every request!

Current conversation: {len(conversation_history)} messages
Total tokens being sent: ~{len(conversation_history) * 50} tokens (approximate)

PROBLEM: Long conversations exceed token limits!
- GPT-3.5: 4,096 token limit
- GPT-4: 8,192 token limit  
- GPT-4 Turbo: 128,000 token limit

SOLUTION OPTIONS:
1. Keep conversations short (not practical)
2. Trim old messages (keep only recent N messages)
3. Summarize old context (save space with summary)
4. Use specialized memory systems (vector stores)

REAL-WORLD: Implement trimming to keep memory bounded!
""")

# ========================================================================
# PART 6: Trimming Messages - Keeping Only Recent Context
# ========================================================================
print("\n📌 PART 6: Trimming Messages to Manage Tokens")
print("-" * 70)

print("""
Strategy: Keep only the most recent N messages
- Saves tokens (cost and speed)
- Prevents context window overflow
- Still maintains immediate context

Trade-off: Lose information from older messages
Solution: Summarize old messages before trimming
""")

def trim_messages_simple(messages: List[BaseMessage], max_messages: int = 10) -> List[BaseMessage]:
    """Keep only the most recent messages."""
    if len(messages) > max_messages:
        return messages[-max_messages:]
    return messages

# Demonstrate trimming
print("\n✓ Demonstrating message trimming...")
print(f"Original history: {len(conversation_history)} messages")

trimmed = trim_messages_simple(conversation_history, max_messages=4)
print(f"After trimming (max 4): {len(trimmed)} messages")

for i, msg in enumerate(trimmed, 1):
    msg_type = msg.__class__.__name__
    content = msg.content[:50]
    print(f"  {i}. {msg_type}: {content}...")

print("\n✅ Trimmed history is smaller but preserves recent context")

# ========================================================================
# PART 7: In-Memory Chat History Store
# ========================================================================
print("\n📌 PART 7: In-Memory Chat History Storage")
print("-" * 70)

print("""
To support multiple users/sessions, we need:
1. A way to store histories for different users
2. A way to retrieve the right history for each user
3. A way to persist across requests

Simple approach: In-memory dictionary
Real approach: Database (Redis, PostgreSQL, MongoDB)
""")

# Simulate a chat history store
chat_store = {}

def get_session_history(session_id: str) -> List[BaseMessage]:
    """Get conversation history for a session."""
    if session_id not in chat_store:
        chat_store[session_id] = []
    return chat_store[session_id]

def add_to_history(session_id: str, message: BaseMessage):
    """Add a message to session history."""
    get_session_history(session_id).append(message)

# Simulate multiple users
print("\n✓ Creating multiple chat sessions...")

# User 1
print("\nUser 1 (session_alice):")
add_to_history("session_alice", HumanMessage("My name is Alice"))
add_to_history("session_alice", AIMessage("Hello Alice!"))
print(f"  Session alice: {len(get_session_history('session_alice'))} messages")

# User 2
print("\nUser 2 (session_bob):")
add_to_history("session_bob", HumanMessage("My name is Bob"))
add_to_history("session_bob", AIMessage("Hello Bob!"))
print(f"  Session bob: {len(get_session_history('session_bob'))} messages")

# User 1 adds more
print("\nUser 1 adds more (session_alice):")
add_to_history("session_alice", HumanMessage("What's my name?"))
print(f"  Session alice: {len(get_session_history('session_alice'))} messages")

print("\n✅ Each user has separate conversation history!")

# ========================================================================
# PART 8: Why Memory Matters
# ========================================================================
print("\n💡 PART 8: Real-World Memory Patterns")
print("-" * 70)

patterns = """
CONVERSATION MEMORY PATTERNS:

1. SHORT-TERM MEMORY (Recent Messages)
   - Keep last N messages (usually 20-50)
   - For immediate context and follow-ups
   - Used in: Chat interfaces, customer support

2. LONG-TERM MEMORY (Summaries)
   - Summarize old conversations
   - Keep key facts (name, preferences, history)
   - Used in: Personal assistants, therapeutic bots

3. FACTS MEMORY (Extracted Information)
   - Extract and store key facts separately
   - Use vector embeddings for similarity search
   - Used in: RAG systems, knowledge graphs

4. TOOL MEMORY (External Systems)
   - Query databases for context
   - Look up user profiles
   - Used in: Customer service bots, enterprise systems

REAL-WORLD IMPLEMENTATION:
1. Keep last 20 messages in prompt (short-term)
2. Summarize older messages when history > 50 messages
3. Extract key facts to vector store for retrieval
4. Query external systems for user context

PRODUCTION CONSIDERATIONS:
- Storage: PostgreSQL, MongoDB, Redis for persistence
- Scaling: Pagination for large histories
- Privacy: Encryption at rest, access controls
- Cost: Trimming to manage token spending
"""

print(patterns)

# ========================================================================
# PART 9: Summary and Key Concepts
# ========================================================================
print("\n📚 PART 9: Key Concepts Summary")
print("-" * 70)

summary = """
HOW CONVERSATION MEMORY WORKS:

1. STATELESS LLMs:
   LLMs have zero built-in memory
   Each request starts fresh
   They need full context in every prompt

2. MESSAGE HISTORY:
   Store all past messages (HumanMessage, AIMessage)
   Include full history in every prompt
   Model can reference past context

3. MessagesPlaceholder:
   Special prompt component for history injection
   Structure: [System] + [History] + [Current]
   Ensures proper prompt formatting

4. TOKEN LIMITS:
   Conversations grow indefinitely
   Must trim or summarize to fit context window
   Trade-off between memory and efficiency

5. SESSION MANAGEMENT:
   Multiple users need separate histories
   Store histories by session ID
   Retrieve appropriate history per request

6. REAL-WORLD SYSTEMS:
   Combine short-term + long-term memory
   Use summarization for older context
   Extract facts to vector stores
   Query external systems for context
"""

print(summary)

print("\n" + "="*70)
print("✅ DEMO COMPLETE: Memory Management Mastered!")
print("="*70)
print("""
KEY TAKEAWAYS:
1. LLMs are stateless - no built-in memory
2. Explicit history management is essential
3. MessagesPlaceholder marks where history goes
4. Send full history with every request
5. Trim to manage token usage
6. Multiple sessions need separate histories
7. Real systems combine multiple memory strategies

NEXT: Learn about tools and agents!
""")
