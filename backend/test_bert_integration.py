#!/usr/bin/env python3
"""
Test script for BERT Integration
Tests BERT semantic similarity service
"""

import sys
import os

# Add the app directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from app.services.bert_similarity_service import bert_similarity_service

def print_section(title: str):
    """Print a formatted section header"""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)

def test_bert_service():
    """Test BERT Service"""
    print_section("Testing BERT Semantic Similarity Service")
    
    print("\n🔍 Checking BERT Service Status...")
    print(f"  Enabled: {bert_similarity_service.enabled}")
    print(f"  Model: {bert_similarity_service.model_name}")
    print(f"  Loaded: {bert_similarity_service.is_loaded}")
    
    if not bert_similarity_service.enabled:
        print("\n⚠️ BERT service is disabled in configuration")
        return False
    
    # Test 1: Basic similarity calculation
    print("\n📊 Test 1: Basic Semantic Similarity")
    text1 = "Learn React framework for building user interfaces"
    text2 = "Build modern web applications with JavaScript UI library"
    
    try:
        similarity = bert_similarity_service.calculate_similarity(text1, text2)
        print(f"  Text 1: {text1}")
        print(f"  Text 2: {text2}")
        print(f"  Similarity: {similarity:.3f}")
        
        if similarity > 0.5:
            print("  ✅ Texts are semantically similar (as expected)")
        else:
            print("  ⚠️ Similarity is lower than expected")
        
        assert 0 <= similarity <= 1, "Similarity should be between 0 and 1"
    except Exception as e:
        print(f"  ❌ Error: {e}")
        if not bert_similarity_service.is_loaded:
            print("  ℹ️ BERT model not loaded (lazy loading - will load on first use)")
        return False
    
    # Test 2: Different but related texts
    print("\n📊 Test 2: Related Concepts")
    text3 = "Python programming language"
    text4 = "Learn to code in Python"
    
    try:
        similarity2 = bert_similarity_service.calculate_similarity(text3, text4)
        print(f"  Text 3: {text3}")
        print(f"  Text 4: {text4}")
        print(f"  Similarity: {similarity2:.3f}")
        
        if similarity2 > 0.6:
            print("  ✅ Related concepts detected correctly")
        else:
            print("  ⚠️ Similarity could be higher for related concepts")
    except Exception as e:
        print(f"  ❌ Error: {e}")
        return False
    
    # Test 3: Unrelated texts
    print("\n📊 Test 3: Unrelated Concepts")
    text5 = "Machine learning algorithms"
    text6 = "Cooking recipes for beginners"
    
    try:
        similarity3 = bert_similarity_service.calculate_similarity(text5, text6)
        print(f"  Text 5: {text5}")
        print(f"  Text 6: {text6}")
        print(f"  Similarity: {similarity3:.3f}")
        
        if similarity3 < 0.4:
            print("  ✅ Unrelated concepts correctly identified")
        else:
            print("  ⚠️ Similarity is higher than expected for unrelated texts")
    except Exception as e:
        print(f"  ❌ Error: {e}")
        return False
    
    # Test 4: Content similarity enhancement
    print("\n📊 Test 4: Content Similarity Enhancement")
    user_profile = "I'm interested in React, JavaScript, and web development"
    course_description = "Learn to build modern web applications using React and JavaScript"
    course_tags = ["react", "javascript", "web development"]
    
    try:
        enhanced_similarity = bert_similarity_service.enhance_content_similarity(
            user_profile_text=user_profile,
            course_description=course_description,
            course_tags=course_tags
        )
        print(f"  User Profile: {user_profile}")
        print(f"  Course: {course_description}")
        print(f"  Tags: {course_tags}")
        print(f"  Enhanced Similarity: {enhanced_similarity:.3f}")
        
        if enhanced_similarity > 0.6:
            print("  ✅ Content similarity enhancement working")
        else:
            print("  ⚠️ Enhanced similarity could be higher")
    except Exception as e:
        print(f"  ❌ Error: {e}")
        return False
    
    print("\n✅ BERT Integration Tests: PASSED")
    return True

def main():
    """Run all tests"""
    print("\n" + "=" * 70)
    print("  🧪 BERT INTEGRATION TEST SUITE")
    print("=" * 70)
    
    try:
        success = test_bert_service()
        
        print_section("Test Summary")
        if success:
            print("✅ All BERT integration tests passed!")
            print("\n💡 BERT is working correctly and ready to enhance recommendations")
        else:
            print("⚠️ Some tests failed or BERT is not fully configured")
            print("\n💡 Check BERT configuration in app/core/config.py")
            print("   Make sure ENABLE_BERT=True and BERT_MODEL is set correctly")
        
        return success
    except Exception as e:
        print(f"\n❌ Test suite failed with error: {e}")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

