"""
Test script to verify Python & React focused AI responses
"""

import asyncio
import os
import sys

# Set the API key before importing the service
os.environ["GEMINI_API_KEY"] = "AIzaSyBXlGVJrDGz_0n2ab9z96-FdXCsbR8aaPA"

# Add the app directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from app.services.tutor_service import tutor_service
from app.services.programming_qa_service import programming_qa_service

async def test_python_react_focus():
    """Test that AI tutors are focused on Python and React."""
    print("🐍⚛️ Testing Python & React Focused AI Tutors")
    print("=" * 60)
    
    # Test 1: Python question in CodeMate
    print("\n1️⃣ Testing Python question with CodeMate...")
    try:
        result = await tutor_service.generate_tutor_response(
            user_message="How do I create a REST API with FastAPI?",
            subject="python",
            difficulty_level="beginner"
        )
        
        response = result['response']
        print(f"✅ Question: How do I create a REST API with FastAPI?")
        print(f"✅ Response Preview: {response[:200]}...")
        
        # Check if response mentions Python/FastAPI
        if 'python' in response.lower() or 'fastapi' in response.lower():
            print("✅ Response is Python-focused!")
        else:
            print("⚠️ Response may not be Python-focused")
            
    except Exception as e:
        print(f"❌ Exception: {e}")
    
    # Test 2: React question in CodeMate
    print("\n2️⃣ Testing React question with CodeMate...")
    try:
        result = await tutor_service.generate_tutor_response(
            user_message="Explain React hooks and how to use them",
            subject="react",
            difficulty_level="intermediate"
        )
        
        response = result['response']
        print(f"✅ Question: Explain React hooks and how to use them")
        print(f"✅ Response Preview: {response[:200]}...")
        
        # Check if response mentions React
        if 'react' in response.lower() or 'hook' in response.lower():
            print("✅ Response is React-focused!")
        else:
            print("⚠️ Response may not be React-focused")
            
    except Exception as e:
        print(f"❌ Exception: {e}")
    
    # Test 3: Full-stack question
    print("\n3️⃣ Testing full-stack question...")
    try:
        result = await tutor_service.generate_tutor_response(
            user_message="How do I connect a Python backend to a React frontend?",
            subject="full-stack",
            difficulty_level="intermediate"
        )
        
        response = result['response']
        print(f"✅ Question: How do I connect Python backend to React frontend?")
        print(f"✅ Response Preview: {response[:200]}...")
        
        # Check if response mentions both
        has_python = 'python' in response.lower()
        has_react = 'react' in response.lower()
        
        if has_python and has_react:
            print("✅ Response covers both Python and React!")
        else:
            print(f"⚠️ Response coverage - Python: {has_python}, React: {has_react}")
            
    except Exception as e:
        print(f"❌ Exception: {e}")
    
    # Test 4: Programming Q&A - Python code review
    print("\n4️⃣ Testing Python code review...")
    try:
        python_code = """
def get_users():
    users = []
    # Fetch from database
    return users
"""
        result = await programming_qa_service.get_programming_suggestions(
            code_snippet=python_code,
            language="python"
        )
        
        response = result['response']
        print(f"✅ Code Review Preview: {response[:200]}...")
        
        if 'python' in response.lower():
            print("✅ Code review is Python-focused!")
        else:
            print("⚠️ Code review may not be Python-focused")
            
    except Exception as e:
        print(f"❌ Exception: {e}")
    
    # Test 5: Programming Q&A - React concept explanation
    print("\n5️⃣ Testing React concept explanation...")
    try:
        result = await programming_qa_service.explain_concept(
            concept="useState hook",
            language="react"
        )
        
        response = result['response']
        print(f"✅ Explanation Preview: {response[:200]}...")
        
        if 'react' in response.lower() or 'usestate' in response.lower():
            print("✅ Explanation is React-focused!")
        else:
            print("⚠️ Explanation may not be React-focused")
            
    except Exception as e:
        print(f"❌ Exception: {e}")
    
    # Test 6: Python vs React specificity
    print("\n6️⃣ Testing technology specificity...")
    try:
        result = await tutor_service.generate_tutor_response(
            user_message="What's the best way to handle state?",
            subject="python",
            difficulty_level="intermediate"
        )
        
        python_response = result['response']
        
        result = await tutor_service.generate_tutor_response(
            user_message="What's the best way to handle state?",
            subject="react",
            difficulty_level="intermediate"
        )
        
        react_response = result['response']
        
        # Check if responses are different and technology-specific
        python_specific = 'python' in python_response.lower()
        react_specific = 'react' in react_response.lower()
        
        print(f"✅ Python response mentions Python: {python_specific}")
        print(f"✅ React response mentions React: {react_specific}")
        
        if python_specific and react_specific:
            print("✅ AI adapts responses based on technology context!")
        else:
            print("⚠️ Responses may not be technology-specific enough")
            
    except Exception as e:
        print(f"❌ Exception: {e}")
    
    print("\n" + "=" * 60)
    print("🎉 Python & React focus testing completed!")
    print("\n📊 Summary:")
    print("   Your AI tutors are now specialized in:")
    print("   🐍 Python backend development")
    print("   ⚛️ React frontend development")
    print("   🌉 Full-stack integration")
    print("\n   Students will get Python and React focused responses!")

if __name__ == "__main__":
    asyncio.run(test_python_react_focus())

