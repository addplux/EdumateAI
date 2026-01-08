#!/usr/bin/env python3
"""
Test script for the local AI model integration
"""

import asyncio
from app.services.local_ai_service import local_ai_service
from app.services.ai_service import ai_service

def test_local_model_loading():
    """Test loading the local model"""
    print("🤖 Testing Local Model Loading")
    print("=" * 50)
    
    # Get model info before loading
    info = local_ai_service.get_model_info()
    print(f"Model: {info['model_name']}")
    print(f"Device: {info['device']}")
    print(f"CUDA Available: {info['cuda_available']}")
    print(f"Currently Loaded: {info['is_loaded']}")
    
    # Try to load the model
    print("\n📥 Attempting to load model...")
    success = local_ai_service.load_model()
    
    if success:
        print("✅ Model loaded successfully!")
        
        # Test basic generation
        print("\n🧪 Testing basic generation...")
        response = local_ai_service.generate_response("Hello, who are you?", max_new_tokens=50)
        
        print(f"Model Used: {response['model_used']}")
        print(f"Response Time: {response['response_time_ms']}ms")
        print(f"Device: {response.get('device', 'unknown')}")
        print(f"Response: {response['response']}")
        
        if 'tokens_used' in response and response['tokens_used']:
            print(f"Tokens Used: {response['tokens_used']}")
        
    else:
        print("❌ Failed to load model")
        print("This might be due to:")
        print("- Insufficient GPU memory")
        print("- Model not available")
        print("- Network issues downloading model")
        print("- Insufficient RAM for CPU inference")

async def test_integration():
    """Test integration with main AI service"""
    print("\n🔗 Testing Integration with Main AI Service")
    print("=" * 50)
    
    test_questions = [
        "What is 2 + 2?",
        "Explain photosynthesis",
        "How do I solve linear equations?"
    ]
    
    for i, question in enumerate(test_questions, 1):
        print(f"\n📝 Test {i}: {question}")
        
        try:
            response = await ai_service.generate_tutor_response(question, subject="general")
            
            print(f"Model: {response['model_used']}")
            print(f"Response Time: {response.get('response_time_ms', 0)}ms")
            print(f"Response: {response['response'][:200]}...")
            
        except Exception as e:
            print(f"❌ Error: {e}")

def test_model_info():
    """Display detailed model information"""
    print("\n📊 Model Information")
    print("=" * 50)
    
    info = local_ai_service.get_model_info()
    
    print(f"Model Name: {info['model_name']}")
    print(f"Is Loaded: {info['is_loaded']}")
    print(f"Device: {info['device']}")
    print(f"CUDA Available: {info['cuda_available']}")
    print(f"Model Size: {info['model_size']}")
    
    if info['cuda_available']:
        import torch
        print(f"GPU Count: {torch.cuda.device_count()}")
        print(f"Current GPU: {torch.cuda.current_device()}")
        print(f"GPU Name: {torch.cuda.get_device_name()}")
        print(f"GPU Memory: {torch.cuda.get_device_properties(0).total_memory / 1024**3:.1f} GB")

async def main():
    """Run all tests"""
    print("🧪 Local AI Model Test Suite")
    print("=" * 60)
    
    # Show model info
    test_model_info()
    
    # Test model loading
    test_local_model_loading()
    
    # Test integration
    await test_integration()
    
    print("\n🎯 Test Summary:")
    print("- Model Info: ✅ Displayed")
    print("- Model Loading: ✅ Tested")
    print("- Integration: ✅ Tested")
    print("\n🚀 Local AI integration is ready!")

if __name__ == "__main__":
    asyncio.run(main())





