"""
Direct test of the Programming Q&A service without API layer.
"""

import asyncio
import os
import sys

# Set the API key before importing the service
os.environ["GEMINI_API_KEY"] = "AIzaSyBXlGVJrDGz_0n2ab9z96-FdXCsbR8aaPA"

# Add the app directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from app.services.programming_qa_service import programming_qa_service

async def test_direct_service():
    """Test the Programming Q&A service directly."""
    print("🧪 Testing Programming Q&A Service Directly")
    print("=" * 50)
    
    # Test 1: Basic programming question
    print("\n1. Testing basic programming question...")
    try:
        result = await programming_qa_service.ask_programming_question(
            question="What is the difference between let and const in JavaScript?",
            context="I'm learning JavaScript basics"
        )
        
        if "error" in result:
            print(f"❌ Error: {result['error']}")
        else:
            print(f"✅ Question: {result['question']}")
            print(f"✅ Response: {result['response'][:200]}...")
            print(f"✅ Model: {result['model']}")
    except Exception as e:
        print(f"❌ Exception: {e}")
    
    # Test 2: Code review
    print("\n2. Testing code review...")
    try:
        result = await programming_qa_service.get_programming_suggestions(
            code_snippet="function add(a, b) { return a + b; }",
            language="javascript"
        )
        
        if "error" in result:
            print(f"❌ Error: {result['error']}")
        else:
            print(f"✅ Code review completed")
            print(f"✅ Response: {result['response'][:200]}...")
    except Exception as e:
        print(f"❌ Exception: {e}")
    
    # Test 3: Concept explanation
    print("\n3. Testing concept explanation...")
    try:
        result = await programming_qa_service.explain_concept(
            concept="recursion",
            language="javascript"
        )
        
        if "error" in result:
            print(f"❌ Error: {result['error']}")
        else:
            print(f"✅ Concept explanation completed")
            print(f"✅ Response: {result['response'][:200]}...")
    except Exception as e:
        print(f"❌ Exception: {e}")
    
    print("\n" + "=" * 50)
    print("🎉 Direct service testing completed!")

if __name__ == "__main__":
    asyncio.run(test_direct_service())
