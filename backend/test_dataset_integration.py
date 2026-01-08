"""
Test script to verify the verifiable coding dataset integration
"""

import sys
import os

# Add the backend directory to the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.services.dataset_service import DatasetService

def test_dataset_integration():
    """Test the dataset service with verifiable coding problems"""
    
    print("🧪 Testing Verifiable Coding Dataset Integration")
    print("=" * 50)
    
    # Initialize dataset service
    ds = DatasetService()
    
    # Test questions
    test_questions = [
        "How do I declare a variable in JavaScript?",
        "What is the difference between == and === in JavaScript?",
        "How do I create a function in Python?",
        "How do I loop through an array?",
        "What is a recursive function?",
        "How do I debug my code?"
    ]
    
    print(f"📊 Dataset Status:")
    print(f"   - Coding problems loaded: {len(ds.coding_problems)}")
    print(f"   - Topics available: {list(ds.coding_problems.keys())}")
    print(f"   - Concepts available: {list(ds.coding_concepts.keys())}")
    
    print(f"\n🔍 Testing Question Matching:")
    
    for i, question in enumerate(test_questions, 1):
        print(f"\n{i}. Question: {question}")
        
        # Test dataset response
        response = ds.generate_ai_response(question, "coding")
        
        print(f"   Response Type: {response['type']}")
        print(f"   Source: {response['source']}")
        
        if response['type'] == 'dataset_response':
            print(f"   ✅ Found in dataset!")
            # Show first 100 chars of response
            content = response['content']
            print(f"   Preview: {content[:100]}...")
        else:
            print(f"   ⚠️  Using AI fallback")
    
    print(f"\n📚 Testing Study Tips:")
    tips = ds.get_study_tips("coding")
    print(f"   Available tips: {len(tips)}")
    print(f"   First tip: {tips[0] if tips else 'None'}")
    
    print(f"\n✅ Dataset Integration Test Complete!")

if __name__ == "__main__":
    test_dataset_integration()




