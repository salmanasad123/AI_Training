# ============================================================================
# 06_qa_application_simple.py
# Topic: Building a Q&A Application
# OLLAMA EDITION - FREE, LOCAL, NO SUBSCRIPTION NEEDED
#
# This program demonstrates how to build a simple Q&A application
# using LangChain and Ollama. The application answers questions
# about a provided document/context.
#
# IMPORTANT: Before running, ensure Ollama is running:
#   1. ollama pull gemma4:latest
#   2. Keep Ollama running in background
# ============================================================================

from langchain_ollama import OllamaLLM
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser

print("=" * 70)
print("DEMO: Building a Simple Q&A Application")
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
        temperature=0.3  # Lower temperature for consistent QA
    )
    print("✅ Ollama model created successfully")
    print("   (Ready to answer questions!)")
except Exception as e:
    print(f"❌ Error connecting to Ollama: {str(e)}")
    print("Make sure Ollama is running!")
    exit(1)

print()

# ============================================================================
# Step 2: Create Sample Context/Document
# ============================================================================
# In a real app, this would be loaded from a file or database
sample_document = """
LangChain is a framework for developing applications powered by language models.
It enables applications that are:
1. Data-aware: connect a language model to other sources of data
2. Agentic: allow a language model to interact with its environment

LangChain provides tools and abstractions to improve:
- Model integrations
- Chains: sequences of calls to language models
- Agents: allowing models to interact with tools

The core value proposition of LangChain is:
1. Components: abstractions for language model components
2. Chains: assembled components into LLM applications
"""

print("=" * 70)
print("SAMPLE DOCUMENT (Knowledge Base):")
print("=" * 70)
print(sample_document)
print()

# ============================================================================
# Step 3: Create a Q&A Prompt Template
# ============================================================================
# This template structures how we want the model to answer questions

qa_template = """Based on the following context, answer the question.
If you cannot answer from the context, say "I don't know."

Context:
{context}

Question: {question}

Answer: Be concise and factual."""

# Create the prompt template
qa_prompt = PromptTemplate(
    input_variables=["context", "question"],
    template=qa_template
)

print("=" * 70)
print("Q&A PROMPT TEMPLATE CREATED")
print("=" * 70)
print()

# ============================================================================
# Step 4: Create the Q&A chain
# ============================================================================
# Chain: Prompt Template → Model → Output Parser

output_parser = StrOutputParser()
qa_chain = qa_prompt | model | output_parser

print("=" * 70)
print("Q&A CHAIN CREATED: Template → Ollama → Parser")
print("=" * 70)
print()

# ============================================================================
# Step 5: Ask questions about the document
# ============================================================================

questions = [
    "What is LangChain?",
    "What are the main components of LangChain?",
    "How does LangChain improve model integrations?",
    "What is the difference between chains and agents?",
    "Who is the CEO of LangChain?",  # Question not in document
]

print("=" * 70)
print("ASKING QUESTIONS TO THE Q&A APPLICATION:")
print("=" * 70)
print()

for i, question in enumerate(questions, 1):
    print(f"Question {i}: {question}")
    print("-" * 70)
    
    try:
        # Invoke the chain with context and question
        answer = qa_chain.invoke({
            "context": sample_document,
            "question": question
        })
        print(f"Answer: {answer}")
    except Exception as e:
        print(f"❌ Error: {str(e)}")
    
    print()

# ============================================================================
# Step 6: Interactive Q&A Mode (Optional - Commented Out)
# ============================================================================

print("=" * 70)
print("INTERACTIVE Q&A MODE")
print("=" * 70)
print()
print("Would you like to try asking your own questions?")
print("(This would run interactively if uncommented)")
print()

#Uncomment this section to enable interactive mode:
while True:
    user_question = input("Ask a question (or type 'quit' to exit): ").strip()

    if user_question.lower() == 'quit':
          print("Goodbye!")
          break

    if not user_question:
          print("Please enter a question.")
          continue

    print("🤖 Thinking...")
    try:
          answer = qa_chain.invoke({
            "context": sample_document,
            "question": user_question
        })
          print(f"\nAnswer: {answer}\n")
    except Exception as e:
        print(f"Error: {str(e)}\n")

# ============================================================================
# Key Components Explained
# ============================================================================

print("=" * 70)
print("KEY COMPONENTS:")
print("=" * 70)
print()
print("1️⃣ CONTEXT (Knowledge Base)")
print("   - The document/data we want to answer questions about")
print("   - In production: loaded from database, file, or API")
print("   - In this demo: sample_document string")
print()
print("2️⃣ QUESTION (User Input)")
print("   - What the user wants to know")
print("   - In production: from user interface")
print("   - In this demo: predefined list")
print()
print("3️⃣ PROMPT TEMPLATE")
print("   - Structures how to ask the question")
print("   - Includes context, question, and instructions")
print("   - Ensures consistent output format")
print()
print("4️⃣ LANGUAGE MODEL (Ollama)")
print("   - Processes the prompt and generates answer")
print("   - Runs locally - no cloud dependency!")
print("   - Temperature=0.3 for factual, consistent answers")
print()
print("5️⃣ OUTPUT PARSER")
print("   - Cleans up the response")
print("   - Extracts just the text")
print("   - Ready for display or further processing")
print()

# ============================================================================
# Real-World Applications
# ============================================================================

print("=" * 70)
print("REAL-WORLD APPLICATIONS:")
print("=" * 70)
print()
print("🏢 COMPANY DOCUMENTATION Q&A")
print("   - Employees ask questions about policies")
print("   - System answers from documentation base")
print()
print("📚 EDUCATIONAL PLATFORM")
print("   - Students ask about course material")
print("   - System explains concepts from textbooks")
print()
print("💼 CUSTOMER SUPPORT")
print("   - Customers ask about products")
print("   - System answers from FAQ and docs")
print()
print("🏥 MEDICAL INFORMATION SYSTEM")
print("   - Patients ask about conditions")
print("   - System provides information from medical databases")
print()
print("🔧 TECHNICAL DOCUMENTATION")
print("   - Developers ask about APIs")
print("   - System answers from documentation")
print()

# ============================================================================
# Advantages of This Approach
# ============================================================================

print("=" * 70)
print("ADVANTAGES:")
print("=" * 70)
print()
print("✅ FREE - No API subscription needed")
print("✅ LOCAL - Runs entirely on your machine")
print("✅ PRIVATE - No data sent to external servers")
print("✅ FAST - No network latency")
print("✅ CUSTOMIZABLE - Full control over model and parameters")
print("✅ SCALABLE - Add more context, improve prompts")
print()

# ============================================================================
# Potential Enhancements
# ============================================================================

print("=" * 70)
print("POTENTIAL ENHANCEMENTS:")
print("=" * 70)
print()
print("🚀 Load context from files (PDF, TXT, etc.)")
print("🚀 Add RAG (Retrieval-Augmented Generation)")
print("🚀 Support multiple documents")
print("🚀 Add conversation history")
print("🚀 Implement web interface with Flask/FastAPI")
print("🚀 Add document embedding and semantic search")
print("🚀 Implement source citation (which part of doc was used)")
print()
