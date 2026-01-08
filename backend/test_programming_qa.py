"""
Test script for the Programming Q&A service with Gemini.
This script tests the Gemini integration and API endpoints.
"""

import asyncio
import sys
import os

# Set the API key before importing the service
os.environ["GEMINI_API_KEY"] = "AIzaSyBXlGVJrDGz_0n2ab9z96-FdXCsbR8aaPA"

# Add the app directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from app.services.programming_qa_service import programming_qa_service

async def test_programming_qa():
    """Test the programming Q&A service functionality with Gemini."""
    print("🧪 Testing Programming Q&A Service with Gemini")
    print("=" * 50)
    
    # Test 1: Basic programming question
    print("\n1. Testing basic programming question...")
    question = "What is the difference between let, const, and var in JavaScript?"
    result = await programming_qa_service.ask_programming_question(question)
    
    if "error" in result:
        print(f"❌ Error: {result['error']}")
    else:
        print(f"✅ Question: {result['question']}")
        print(f"✅ Response: {result['response'][:200]}...")
        print(f"✅ Model: {result['model']}")
    
    # Test 2: Code review
    print("\n2. Testing code review...")
    code_snippet = """
    function calculateSum(arr) {
        let sum = 0;
        for (let i = 0; i < arr.length; i++) {
            sum += arr[i];
        }
        return sum;
    }
    """
    result = await programming_qa_service.get_programming_suggestions(code_snippet, "javascript")
    
    if "error" in result:
        print(f"❌ Error: {result['error']}")
    else:
        print(f"✅ Code review completed")
        print(f"✅ Response: {result['response'][:200]}...")
    
    # Test 3: Concept explanation
    print("\n3. Testing concept explanation...")
    concept = "recursion"
    result = await programming_qa_service.explain_concept(concept, "javascript")
    
    if "error" in result:
        print(f"❌ Error: {result['error']}")
    else:
        print(f"✅ Concept explanation completed")
        print(f"✅ Response: {result['response'][:200]}...")
    
    print("\n" + "=" * 50)
    print("🎉 Programming Q&A Service test completed!")

if __name__ == "__main__":
    asyncio.run(test_programming_qa())
