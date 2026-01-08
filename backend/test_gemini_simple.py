"""
Simple test to verify Gemini API integration works.
"""

import os
import google.generativeai as genai

# Set the API key
os.environ["GEMINI_API_KEY"] = "AIzaSyBXlGVJrDGz_0n2ab9z96-FdXCsbR8aaPA"

def test_gemini():
    try:
        print("🧪 Testing Gemini API...")
        
        # Configure Gemini
        genai.configure(api_key=os.environ["GEMINI_API_KEY"])
        
        # List available models
        print("Available models:")
        for model in genai.list_models():
            if 'generateContent' in model.supported_generation_methods:
                print(f"- {model.name}")
        
        # Initialize model
        model = genai.GenerativeModel('gemini-2.5-flash')
        
        # Test basic generation
        response = model.generate_content("Explain how AI works in a few words")
        
        print("✅ Gemini API test successful!")
        print(f"Response: {response.text}")
        return True
        
    except Exception as e:
        print(f"❌ Gemini API test failed: {e}")
        return False

if __name__ == "__main__":
    test_gemini()
