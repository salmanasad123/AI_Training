# ============================================================================
# 05_prompt_templates_demo.py
# Topic: Prompt Templates - Templating and Reusable Prompts
# OLLAMA EDITION - FREE, LOCAL, NO SUBSCRIPTION NEEDED
#
# This program shows how to create reusable prompt templates
# with variables that can be filled in dynamically.
#
# IMPORTANT: Before running, ensure Ollama is running:
#   1. ollama pull gemma4:latest
#   2. Keep Ollama running in background
# ============================================================================

from langchain_ollama import OllamaLLM
from langchain_core.prompts import PromptTemplate, ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

print("=" * 70)
print("DEMO: Prompt Templates - Creating Reusable Prompts")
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
except Exception as e:
    print(f"❌ Error connecting to Ollama: {str(e)}")
    exit(1)

print()

# ============================================================================
# Example 1: Simple Prompt Template
# ============================================================================

print("=" * 70)
print("EXAMPLE 1: Simple Prompt Template")
print("=" * 70)
print()
print("Problem: We want to ask about multiple topics without rewriting prompt")
print()

# Create a simple prompt template with one variable
simple_template = "Tell me a fun fact about {topic}"

# Create PromptTemplate object
simple_prompt = PromptTemplate(
    input_variables=["topic"],  # Variables that will be replaced
    template=simple_template     # The template string
)

print("Template:")
print(f"  '{simple_template}'")
print()
print("Input variables: ['topic']")
print()

# Use the template with different topics
topics = ["Python programming", "Machine Learning", "Space exploration"]

for topic in topics:
    print(f"🤖 Topic: {topic}")
    
    # Format the template with the topic
    formatted_prompt = simple_prompt.format(topic=topic)
    print(f"   Formatted prompt: '{formatted_prompt}'")
    
    try:
        # Send to model
        response = model.invoke(formatted_prompt)
        print(f"   Response: {response[:150]}...")
        print()
    except Exception as e:
        print(f"   Error: {str(e)}")

print()

# ============================================================================
# Example 2: Multiple Variables in Template
# ============================================================================

print("=" * 70)
print("EXAMPLE 2: Template With Multiple Variables")
print("=" * 70)
print()

# Template with multiple variables
multi_template = """Generate a {adjective} description of {object} suitable for {audience}.
Make it exactly {length} words."""

multi_prompt = PromptTemplate(
    input_variables=["adjective", "object", "audience", "length"],
    template=multi_template
)

print("Template:")
print(multi_template)
print()
print("Variables: ['adjective', 'object', 'audience', 'length']")
print()

# Use with different values
examples = [
    {"adjective": "technical", "object": "API testing", "audience": "beginners", "length": "50"},
    {"adjective": "humorous", "object": "debugging", "audience": "experienced developers", "length": "100"},
]

for i, example in enumerate(examples, 1):
    print(f"Example {i}:")
    formatted = multi_prompt.format(**example)
    print(f"Formatted prompt:\n{formatted}")
    print()
    
    try:
        response = model.invoke(formatted)
        print(f"Response: {response[:200]}...")
        print()
    except Exception as e:
        print(f"Error: {str(e)}")

print()

# ============================================================================
# Example 3: Chat Prompt Template (Multi-turn)
# ============================================================================

print("=" * 70)
print("EXAMPLE 3: Chat Prompt Template")
print("=" * 70)
print()

# Create a chat template with system and user messages
chat_template = ChatPromptTemplate.from_messages([
    ("system", "You are a helpful {role} assistant."),
    ("user", "{user_question}"),
])

print("Chat Template:")
print("  System: 'You are a helpful {role} assistant.'")
print("  User: '{user_question}'")
print()
print("Variables: ['role', 'user_question']")
print()

roles_and_questions = [
    {"role": "Python programming", "user_question": "How do I read a file?"},
    {"role": "QA testing", "user_question": "What is API testing?"},
    {"role": "DevOps", "user_question": "How do I deploy to cloud?"},
]

for example in roles_and_questions:
    print(f"Role: {example['role']}")
    print(f"Question: {example['user_question']}")
    
    messages = chat_template.format_messages(**example)
    print(f"Formatted messages:")
    for msg in messages:
        print(f"  [{msg.__class__.__name__}] {msg.content}")
    
    try:
        response = model.invoke(messages)
        print(f"Response: {response[:150]}...")
        print()
    except Exception as e:
        print(f"Error: {str(e)}")

print()

# ============================================================================
# Example 4: Chaining Templates with Models
# ============================================================================

print("=" * 70)
print("EXAMPLE 4: Building Chains (Template → Model → Parser)")
print("=" * 70)
print()

# Create a template
review_template = PromptTemplate(
    input_variables=["product"],
    template="Write a 2-sentence product review for: {product}"
)

# Create an output parser (extracts clean text)
output_parser = StrOutputParser()

# Create a chain: template → model → parser
chain = review_template | model | output_parser

print("Chain: Template → Ollama → OutputParser")
print()

products = ["Laptop computer", "Coffee maker", "Running shoes"]

for product in products:
    print(f"🤖 Generating review for: {product}")
    try:
        result = chain.invoke({"product": product})
        print(f"Review: {result}")
        print()
    except Exception as e:
        print(f"Error: {str(e)}")

print()

# ============================================================================
# Example 5: Real-World Use Cases
# ============================================================================

print("=" * 70)
print("EXAMPLE 5: Real-World Template Use Cases")
print("=" * 70)
print()

# Use Case 1: Email Generator
email_template = PromptTemplate(
    input_variables=["recipient_name", "purpose", "tone"],
    template="""Write a {tone} email to {recipient_name} about {purpose}.
Keep it professional and concise."""
)

print("USE CASE 1: Email Generator")
print("-" * 70)
email = email_template.format(
    recipient_name="John",
    purpose="project deadline extension",
    tone="polite"
)
print(f"Prompt: {email}")
try:
    response = model.invoke(email)
    print(f"Generated email: {response[:200]}...\n")
except:
    pass

# Use Case 2: Code Explainer
code_template = PromptTemplate(
    input_variables=["code", "language"],
    template="""Explain this {language} code in simple terms:
{code}

Explanation should be suitable for beginners."""
)

print("USE CASE 2: Code Explainer")
print("-" * 70)
code_prompt = code_template.format(
    language="Python",
    code="result = [x**2 for x in range(10)]"
)
print(f"Prompt: {code_prompt}")
try:
    response = model.invoke(code_prompt)
    print(f"Explanation: {response[:200]}...\n")
except:
    pass

# Use Case 3: QA Test Case Generator
test_template = PromptTemplate(
    input_variables=["feature", "user_type"],
    template="""Generate 3 test cases for testing the following feature:
Feature: {feature}
User Type: {user_type}

Format as a numbered list."""
)

print("USE CASE 3: Test Case Generator")
print("-" * 70)
test_prompt = test_template.format(
    feature="User login",
    user_type="new user"
)
print(f"Prompt: {test_prompt}")
try:
    response = model.invoke(test_prompt)
    print(f"Test cases: {response[:200]}...\n")
except:
    pass

print()

# ============================================================================
# Key Insights
# ============================================================================

print("=" * 70)
print("KEY INSIGHTS:")
print("=" * 70)
print()
print("✅ 1. REUSABILITY")
print("   Write template once, use with many different inputs")
print()
print("✅ 2. MAINTAINABILITY")
print("   Change template in one place affects all uses")
print()
print("✅ 3. CONSISTENCY")
print("   Same template ensures consistent prompt structure")
print()
print("✅ 4. COMPOSITION")
print("   Combine templates → model → parsers into chains")
print()
print("✅ 5. SCALABILITY")
print("   Process multiple inputs without duplicating code")
print()
print("✅ 6. FREE AND LOCAL!")
print("   Build powerful applications without cloud costs")
print()

# ============================================================================
# Best Practices
# ============================================================================

print("=" * 70)
print("BEST PRACTICES FOR PROMPT TEMPLATES:")
print("=" * 70)
print()
print("1️⃣ USE DESCRIPTIVE VARIABLE NAMES")
print("   Good: {product_name}, {user_role}")
print("   Bad: {x}, {var1}")
print()
print("2️⃣ PROVIDE CLEAR INSTRUCTIONS IN TEMPLATE")
print("   Include context, format requirements, tone")
print()
print("3️⃣ USE TEMPLATES FOR REPETITIVE PROMPTS")
print("   Don't hardcode prompts if you use them multiple times")
print()
print("4️⃣ CHAIN TEMPLATES WITH OTHER COMPONENTS")
print("   template → model → parser for clean pipelines")
print()
print("5️⃣ TEST WITH DIFFERENT VARIABLE VALUES")
print("   Ensure template works for various inputs")
print()
