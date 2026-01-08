#!/usr/bin/env python3
"""
Load real math datasets from Hugging Face
"""

from datasets import load_dataset
import json

def load_gsm8k_dataset():
    """Load GSM8K grade school math dataset"""
    
    print("🧮 Loading GSM8K Dataset")
    print("=" * 50)
    
    try:
        # Load a small sample first
        dataset = load_dataset("openai/gsm8k", split="train[:10]")
        
        print(f"✅ Successfully loaded GSM8K")
        print(f"   Type: {type(dataset)}")
        print(f"   Length: {len(dataset)}")
        
        # Show sample
        if len(dataset) > 0:
            sample = dataset[0]
            print(f"   Sample keys: {list(sample.keys())}")
            print(f"   Question: {sample['question']}")
            print(f"   Answer: {sample['answer']}")
        
        return dataset
        
    except Exception as e:
        print(f"❌ Could not load GSM8K: {e}")
        return None

def load_math_dataset():
    """Load MATH competition dataset"""
    
    print("\n🧮 Loading MATH Dataset")
    print("=" * 50)
    
    try:
        # Load a small sample first
        dataset = load_dataset("hendrycks/competition_math", split="train[:10]")
        
        print(f"✅ Successfully loaded MATH dataset")
        print(f"   Type: {type(dataset)}")
        print(f"   Length: {len(dataset)}")
        
        # Show sample
        if len(dataset) > 0:
            sample = dataset[0]
            print(f"   Sample keys: {list(sample.keys())}")
            print(f"   Problem: {sample['problem']}")
            print(f"   Solution: {sample['solution'][:200]}...")
            print(f"   Level: {sample['level']}")
            print(f"   Type: {sample['type']}")
        
        return dataset
        
    except Exception as e:
        print(f"❌ Could not load MATH dataset: {e}")
        return None

def convert_gsm8k_to_our_format(dataset):
    """Convert GSM8K dataset to our format"""
    
    print("\n🔄 Converting GSM8K to Our Format")
    print("=" * 50)
    
    converted_problems = []
    
    for i, item in enumerate(dataset):
        try:
            problem = {
                "id": f"gsm8k_{i}",
                "question": item['question'],
                "difficulty": "beginner",
                "topic": "word_problems",
                "solution": {
                    "steps": item['answer'].split('\n'),
                    "answer": extract_final_answer(item['answer']),
                    "explanation": item['answer']
                }
            }
            converted_problems.append(problem)
            
            print(f"✅ Converted problem {i+1}")
            print(f"   Question: {problem['question'][:80]}...")
            print(f"   Answer: {problem['solution']['answer']}")
            
        except Exception as e:
            print(f"❌ Error converting problem {i}: {e}")
    
    return converted_problems

def convert_math_to_our_format(dataset):
    """Convert MATH dataset to our format"""
    
    print("\n🔄 Converting MATH Dataset to Our Format")
    print("=" * 50)
    
    converted_problems = []
    
    for i, item in enumerate(dataset):
        try:
            problem = {
                "id": f"math_{i}",
                "question": item['problem'],
                "difficulty": item['level'],
                "topic": item['type'],
                "solution": {
                    "steps": item['solution'].split('\n'),
                    "answer": extract_final_answer(item['solution']),
                    "explanation": item['solution']
                }
            }
            converted_problems.append(problem)
            
            print(f"✅ Converted problem {i+1}")
            print(f"   Question: {problem['question'][:80]}...")
            print(f"   Topic: {problem['topic']}")
            print(f"   Difficulty: {problem['difficulty']}")
            
        except Exception as e:
            print(f"❌ Error converting problem {i}: {e}")
    
    return converted_problems

def extract_final_answer(solution_text):
    """Extract the final answer from solution text"""
    
    # Look for common answer patterns
    lines = solution_text.split('\n')
    
    for line in reversed(lines):
        line = line.strip()
        if line and ('=' in line or 'answer' in line.lower()):
            return line
    
    # If no clear answer found, return the last non-empty line
    for line in reversed(lines):
        if line.strip():
            return line.strip()
    
    return "See solution"

def save_converted_datasets(gsm8k_problems, math_problems):
    """Save converted datasets to files"""
    
    print("\n💾 Saving Converted Datasets")
    print("=" * 50)
    
    # Save GSM8K problems
    if gsm8k_problems:
        with open("gsm8k_converted.json", "w", encoding="utf-8") as f:
            json.dump(gsm8k_problems, f, indent=2, ensure_ascii=False)
        print(f"✅ Saved {len(gsm8k_problems)} GSM8K problems to gsm8k_converted.json")
    
    # Save MATH problems
    if math_problems:
        with open("math_converted.json", "w", encoding="utf-8") as f:
            json.dump(math_problems, f, indent=2, ensure_ascii=False)
        print(f"✅ Saved {len(math_problems)} MATH problems to math_converted.json")
    
    # Create combined dataset
    all_problems = (gsm8k_problems or []) + (math_problems or [])
    if all_problems:
        with open("combined_math_problems.json", "w", encoding="utf-8") as f:
            json.dump(all_problems, f, indent=2, ensure_ascii=False)
        print(f"✅ Saved {len(all_problems)} combined problems to combined_math_problems.json")

def show_integration_steps():
    """Show how to integrate the converted datasets"""
    
    print("\n🔗 Integration Steps")
    print("=" * 50)
    
    print("1. Add to your math_dataset.py:")
    print("""
# In backend/app/data/math_dataset.py
import json

# Load converted datasets
with open("gsm8k_converted.json", "r") as f:
    GSM8K_PROBLEMS = json.load(f)

with open("math_converted.json", "r") as f:
    MATH_COMPETITION_PROBLEMS = json.load(f)

MATH_PROBLEMS = {
    "algebra_basic": [
        # Your existing problems
    ],
    "word_problems": GSM8K_PROBLEMS,
    "competition_math": MATH_COMPETITION_PROBLEMS
}
    """)
    
    print("\n2. Test the integration:")
    print("""
from app.services.dataset_service import DatasetService
ds = DatasetService()

# Test with a real problem
response = ds.generate_ai_response("A word problem from GSM8K", "math")
print(response)
    """)

def main():
    """Run the complete dataset loading and conversion"""
    
    print("🧮 Real Math Dataset Integration")
    print("=" * 60)
    
    # Load datasets
    gsm8k_dataset = load_gsm8k_dataset()
    math_dataset = load_math_dataset()
    
    # Convert datasets
    gsm8k_problems = None
    math_problems = None
    
    if gsm8k_dataset:
        gsm8k_problems = convert_gsm8k_to_our_format(gsm8k_dataset)
    
    if math_dataset:
        math_problems = convert_math_to_our_format(math_dataset)
    
    # Save converted datasets
    save_converted_datasets(gsm8k_problems, math_problems)
    
    # Show integration steps
    show_integration_steps()
    
    print("\n🎯 Summary:")
    if gsm8k_problems:
        print(f"✅ Loaded and converted {len(gsm8k_problems)} GSM8K problems")
    if math_problems:
        print(f"✅ Loaded and converted {len(math_problems)} MATH problems")
    
    print("\n📋 Next Steps:")
    print("1. Review the converted JSON files")
    print("2. Add them to your math_dataset.py")
    print("3. Test with your AI system")
    print("4. Load larger samples if needed")

if __name__ == "__main__":
    main()





