"""
Test script for CodeMate AI Tutor powered by Gemini
"""

import asyncio
import os
import sys

# Set the API key before importing the service
os.environ["GEMINI_API_KEY"] = "AIzaSyBXlGVJrDGz_0n2ab9z96-FdXCsbR8aaPA"

# Add the app directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from app.services.tutor_service import tutor_service

async def test_codemate_tutor():
    """Test the CodeMate AI Tutor functionality."""
    print("🎓 Testing CodeMate AI Tutor with Gemini")
    print("=" * 60)
    
    # Test 1: Basic tutoring question
    print("\n1️⃣ Testing basic tutoring conversation...")
    try:
        result = await tutor_service.generate_tutor_response(
            user_message="Can you explain what variables are in JavaScript?",
            subject="javascript",
            difficulty_level="beginner"
        )
        
        if "error" in result:
            print(f"❌ Error: {result['error']}")
        else:
            print(f"✅ Question: Can you explain what variables are in JavaScript?")
            print(f"✅ CodeMate Response:")
            print(f"   {result['response'][:300]}...")
            print(f"✅ Model: {result['model_used']}")
            print(f"✅ Response Time: {result.get('response_time_ms')}ms")
    except Exception as e:
        print(f"❌ Exception: {e}")
    
    # Test 2: Coding challenge
    print("\n2️⃣ Testing coding challenge generation...")
    try:
        result = await tutor_service.get_coding_challenge(
            difficulty_level="beginner",
            topic="arrays",
            language="javascript"
        )
        
        if "error" in result:
            print(f"❌ Error: {result['error']}")
        else:
            print(f"✅ Challenge Generated:")
            print(f"   {result['challenge'][:300]}...")
            print(f"✅ Difficulty: {result['difficulty']}")
            print(f"✅ Language: {result['language']}")
    except Exception as e:
        print(f"❌ Exception: {e}")
    
    # Test 3: Code review
    print("\n3️⃣ Testing code review...")
    try:
        sample_code = """
function calculateSum(numbers) {
    var sum = 0;
    for (var i = 0; i < numbers.length; i++) {
        sum = sum + numbers[i];
    }
    return sum;
}
"""
        result = await tutor_service.review_code(
            code=sample_code,
            language="javascript",
            focus_areas=["best practices", "modern syntax"]
        )
        
        if "error" in result:
            print(f"❌ Error: {result['error']}")
        else:
            print(f"✅ Code Review Completed:")
            print(f"   {result['review'][:300]}...")
    except Exception as e:
        print(f"❌ Exception: {e}")
    
    # Test 4: Concept explanation
    print("\n4️⃣ Testing concept explanation...")
    try:
        result = await tutor_service.explain_concept(
            concept="arrow functions",
            language="javascript",
            difficulty_level="intermediate",
            with_examples=True
        )
        
        if "error" in result:
            print(f"❌ Error: {result['error']}")
        else:
            print(f"✅ Concept Explained:")
            print(f"   {result['explanation'][:300]}...")
    except Exception as e:
        print(f"❌ Exception: {e}")
    
    # Test 5: Debug help
    print("\n5️⃣ Testing debug help...")
    try:
        buggy_code = """
const numbers = [1, 2, 3];
for (let i = 0; i <= numbers.length; i++) {
    console.log(numbers[i].toFixed(2));
}
"""
        error_msg = "TypeError: Cannot read property 'toFixed' of undefined"
        
        result = await tutor_service.debug_help(
            code=buggy_code,
            error_message=error_msg,
            language="javascript"
        )
        
        if "error" in result:
            print(f"❌ Error: {result['error']}")
        else:
            print(f"✅ Debug Help Provided:")
            print(f"   {result['debug_help'][:300]}...")
    except Exception as e:
        print(f"❌ Exception: {e}")
    
    # Test 6: Conversational tutoring with context
    print("\n6️⃣ Testing conversational tutoring with learning context...")
    try:
        result = await tutor_service.generate_tutor_response(
            user_message="I'm stuck on implementing a function that reverses a string. Can you help?",
            subject="javascript",
            difficulty_level="beginner",
            context={
                "course_title": "JavaScript Fundamentals",
                "lesson_title": "String Manipulation",
                "learning_goals": ["master string methods", "understand loops"]
            }
        )
        
        if "error" in result:
            print(f"❌ Error: {result['error']}")
        else:
            print(f"✅ Contextual Response:")
            print(f"   {result['response'][:300]}...")
    except Exception as e:
        print(f"❌ Exception: {e}")
    
    print("\n" + "=" * 60)
    print("🎉 CodeMate AI Tutor testing completed!")
    print("\n💡 CodeMate is now powered by Google Gemini!")
    print("   - Personalized tutoring responses")
    print("   - Code review and debugging help")
    print("   - Concept explanations with examples")
    print("   - Coding challenges generation")
    print("   - Context-aware conversations")

if __name__ == "__main__":
    asyncio.run(test_codemate_tutor())

