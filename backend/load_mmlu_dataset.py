#!/usr/bin/env python3
"""
Load and integrate MMLU High School Mathematics dataset
"""

from datasets import load_dataset
import json

def load_mmlu_dataset():
    """Load MMLU High School Mathematics dataset"""
    
    print("🧮 Loading MMLU High School Mathematics Dataset")
    print("=" * 60)
    
    try:
        # Load the dataset (MMLU has 'test' and 'dev' splits, not 'train')
        dataset = load_dataset("joey234/mmlu-high_school_mathematics", split="test[:20]")  # Load first 20 samples
        
        print(f"✅ Successfully loaded MMLU dataset")
        print(f"   Type: {type(dataset)}")
        print(f"   Length: {len(dataset)}")
        
        # Show sample
        if len(dataset) > 0:
            sample = dataset[0]
            print(f"   Sample keys: {list(sample.keys())}")
            
            # Show the structure
            for key, value in sample.items():
                if isinstance(value, str) and len(value) > 100:
                    value = value[:100] + "..."
                print(f"   {key}: {value}")
        
        return dataset
        
    except Exception as e:
        print(f"❌ Could not load MMLU dataset: {e}")
        return None

def analyze_mmlu_structure(dataset):
    """Analyze the structure of MMLU dataset"""
    
    print("\n📊 MMLU Dataset Structure Analysis")
    print("=" * 60)
    
    if not dataset:
        print("No dataset to analyze")
        return
    
    print(f"Total samples: {len(dataset)}")
    
    # Analyze the structure
    sample = dataset[0]
    print(f"Keys: {list(sample.keys())}")
    
    # Check for common fields
    common_fields = ['question', 'choices', 'answer', 'subject']
    for field in common_fields:
        if field in sample:
            print(f"✅ Has {field} field")
        else:
            print(f"❌ Missing {field} field")
    
    # Show a few examples
    print("\n📝 Sample Problems:")
    for i, item in enumerate(dataset[:3]):
        print(f"\nProblem {i+1}:")
        if hasattr(item, 'items'):
            for key, value in item.items():
                if isinstance(value, str) and len(value) > 150:
                    value = value[:150] + "..."
                print(f"  {key}: {value}")
        else:
            print(f"  Item: {item}")

def convert_mmlu_to_our_format(dataset):
    """Convert MMLU dataset to our educational format"""
    
    print("\n🔄 Converting MMLU to Our Format")
    print("=" * 60)
    
    converted_problems = []
    
    for i, item in enumerate(dataset):
        try:
            # Extract question
            question = item.get('question', f'Problem {i+1}')
            
            # Extract choices if available
            choices = item.get('choices', [])
            choices_text = ""
            if choices:
                choices_text = "\n".join([f"{chr(65+j)}. {choice}" for j, choice in enumerate(choices)])
            
            # Extract answer
            answer = item.get('answer', 'No answer provided')
            
            # Create our format
            problem = {
                "id": f"mmlu_{i}",
                "question": question,
                "difficulty": "intermediate",  # MMLU is high school level
                "topic": "high_school_math",
                "solution": {
                    "steps": [
                        f"Question: {question}",
                        f"Options: {choices_text}" if choices_text else "Multiple choice question",
                        f"Correct Answer: {answer}"
                    ],
                    "answer": answer,
                    "explanation": f"This is a high school mathematics problem from the MMLU dataset. The correct answer is {answer}."
                }
            }
            
            converted_problems.append(problem)
            
            print(f"✅ Converted problem {i+1}")
            print(f"   Question: {question[:80]}...")
            print(f"   Answer: {answer}")
            
        except Exception as e:
            print(f"❌ Error converting problem {i}: {e}")
    
    return converted_problems

def save_mmlu_dataset(problems):
    """Save converted MMLU dataset"""
    
    print(f"\n💾 Saving MMLU Dataset")
    print("=" * 60)
    
    # Save to JSON file
    with open("mmlu_math_problems.json", "w", encoding="utf-8") as f:
        json.dump(problems, f, indent=2, ensure_ascii=False)
    
    print(f"✅ Saved {len(problems)} MMLU problems to mmlu_math_problems.json")
    
    # Show sample
    if problems:
        print("\n📝 Sample converted problem:")
        sample = problems[0]
        print(f"ID: {sample['id']}")
        print(f"Question: {sample['question']}")
        print(f"Answer: {sample['solution']['answer']}")

def integrate_with_existing_system():
    """Show how to integrate with existing system"""
    
    print("\n🔗 Integration with Existing System")
    print("=" * 60)
    
    print("1. Update math_dataset.py:")
    print("""
# In backend/app/data/math_dataset.py
import json
import os

def load_mmlu_problems():
    \"\"\"Load MMLU math problems from JSON file\"\"\"
    try:
        current_dir = os.path.dirname(os.path.abspath(__file__))
        json_path = os.path.join(current_dir, "..", "..", "mmlu_math_problems.json")
        
        with open(json_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"Could not load MMLU problems: {e}")
        return []

# Load MMLU problems
MMLU_PROBLEMS = load_mmlu_problems()

# Add to MATH_PROBLEMS
MATH_PROBLEMS = {
    "algebra_basic": [
        # Your existing problems
    ],
    "comprehensive_sample": COMPREHENSIVE_PROBLEMS,
    "mmlu_high_school": MMLU_PROBLEMS  # Add this
}
    """)
    
    print("\n2. Test the integration:")
    print("""
from app.services.dataset_service import DatasetService
ds = DatasetService()

# Test with MMLU problem
response = ds.generate_ai_response("MMLU question here", "math")
print(response)
    """)

def show_mmlu_benefits():
    """Show benefits of MMLU dataset"""
    
    print("\n🚀 Benefits of MMLU Dataset")
    print("=" * 60)
    
    benefits = [
        {
            "benefit": "📚 High Quality",
            "description": "Curated by researchers for language understanding",
            "example": "Benchmark-quality problems"
        },
        {
            "benefit": "🎯 High School Level",
            "description": "Appropriate difficulty for your target audience",
            "example": "Advanced but accessible"
        },
        {
            "benefit": "📊 Multiple Choice",
            "description": "Standardized format for testing",
            "example": "A, B, C, D options"
        },
        {
            "benefit": "🔬 Research-Based",
            "description": "Used in academic research",
            "example": "Proven educational value"
        },
        {
            "benefit": "📈 Comprehensive",
            "description": "Covers various math topics",
            "example": "Algebra, geometry, calculus"
        }
    ]
    
    for benefit in benefits:
        print(f"\n{benefit['benefit']}: {benefit['description']}")
        print(f"   Example: {benefit['example']}")

def main():
    """Run the complete MMLU integration"""
    
    print("🧮 MMLU High School Mathematics Dataset Integration")
    print("=" * 70)
    
    # Load dataset
    dataset = load_mmlu_dataset()
    
    if dataset:
        # Analyze structure
        analyze_mmlu_structure(dataset)
        
        # Convert to our format
        problems = convert_mmlu_to_our_format(dataset)
        
        if problems:
            # Save dataset
            save_mmlu_dataset(problems)
            
            # Show integration steps
            integrate_with_existing_system()
            
            # Show benefits
            show_mmlu_benefits()
            
            print("\n🎯 Summary:")
            print(f"✅ Successfully loaded MMLU dataset")
            print(f"✅ Converted {len(problems)} problems")
            print(f"✅ Ready for integration")
            print(f"✅ High-quality high school math problems")
            
            print("\n📋 Next Steps:")
            print("1. Review the converted problems")
            print("2. Add them to your math_dataset.py")
            print("3. Test with your AI system")
            print("4. Consider loading more samples")
        else:
            print("❌ No problems were converted")
    else:
        print("❌ Could not load the dataset")

if __name__ == "__main__":
    main()
