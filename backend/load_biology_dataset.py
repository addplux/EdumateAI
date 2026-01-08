#!/usr/bin/env python3
"""
Load and integrate MMLU High School Biology dataset
"""

from datasets import load_dataset
import json

def load_biology_dataset():
    """Load MMLU High School Biology dataset"""
    
    print("🧬 Loading MMLU High School Biology Dataset")
    print("=" * 60)
    
    try:
        # Load the dataset (MMLU has 'test' and 'dev' splits)
        dataset = load_dataset("joey234/mmlu-high_school_biology-neg-prepend-verbal", split="test[:20]")  # Load first 20 samples
        
        print(f"✅ Successfully loaded Biology dataset")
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
        print(f"❌ Could not load Biology dataset: {e}")
        return None

def analyze_biology_structure(dataset):
    """Analyze the structure of Biology dataset"""
    
    print("\n📊 Biology Dataset Structure Analysis")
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
    print("\n📝 Sample Biology Problems:")
    for i, item in enumerate(dataset[:3]):
        print(f"\nProblem {i+1}:")
        if hasattr(item, 'items'):
            for key, value in item.items():
                if isinstance(value, str) and len(value) > 150:
                    value = value[:150] + "..."
                print(f"  {key}: {value}")
        else:
            print(f"  Item: {item}")

def convert_biology_to_our_format(dataset):
    """Convert Biology dataset to our educational format"""
    
    print("\n🔄 Converting Biology to Our Format")
    print("=" * 60)
    
    converted_problems = []
    
    for i, item in enumerate(dataset):
        try:
            # Extract question
            question = item.get('question', f'Biology Problem {i+1}')
            
            # Extract choices if available
            choices = item.get('choices', [])
            choices_text = ""
            if choices:
                choices_text = "\n".join([f"{chr(65+j)}. {choice}" for j, choice in enumerate(choices)])
            
            # Extract answer
            answer = item.get('answer', 'No answer provided')
            
            # Create our format
            problem = {
                "id": f"biology_{i}",
                "question": question,
                "difficulty": "intermediate",  # MMLU is high school level
                "topic": "high_school_biology",
                "solution": {
                    "steps": [
                        f"Question: {question}",
                        f"Options: {choices_text}" if choices_text else "Multiple choice question",
                        f"Correct Answer: {answer}"
                    ],
                    "answer": answer,
                    "explanation": f"This is a high school biology problem from the MMLU dataset. The correct answer is {answer}."
                }
            }
            
            converted_problems.append(problem)
            
            print(f"✅ Converted biology problem {i+1}")
            print(f"   Question: {question[:80]}...")
            print(f"   Answer: {answer}")
            
        except Exception as e:
            print(f"❌ Error converting problem {i}: {e}")
    
    return converted_problems

def save_biology_dataset(problems):
    """Save converted Biology dataset"""
    
    print(f"\n💾 Saving Biology Dataset")
    print("=" * 60)
    
    # Save to JSON file
    with open("biology_problems.json", "w", encoding="utf-8") as f:
        json.dump(problems, f, indent=2, ensure_ascii=False)
    
    print(f"✅ Saved {len(problems)} Biology problems to biology_problems.json")
    
    # Show sample
    if problems:
        print("\n📝 Sample converted biology problem:")
        sample = problems[0]
        print(f"ID: {sample['id']}")
        print(f"Question: {sample['question']}")
        print(f"Answer: {sample['solution']['answer']}")

def integrate_with_existing_system():
    """Show how to integrate with existing system"""
    
    print("\n🔗 Integration with Existing System")
    print("=" * 60)
    
    print("1. Update science_dataset.py:")
    print("""
# In backend/app/data/science_dataset.py
import json
import os

def load_biology_problems():
    \"\"\"Load Biology problems from JSON file\"\"\"
    try:
        current_dir = os.path.dirname(os.path.abspath(__file__))
        json_path = os.path.join(current_dir, "..", "..", "biology_problems.json")
        
        with open(json_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"Could not load Biology problems: {e}")
        return []

# Load Biology problems
BIOLOGY_PROBLEMS = load_biology_problems()

# Add to SCIENCE_PROBLEMS
SCIENCE_PROBLEMS = {
    "biology_basic": [
        # Your existing problems
    ],
    "mmlu_biology": BIOLOGY_PROBLEMS  # Add this
}
    """)
    
    print("\n2. Update dataset_service.py:")
    print("""
# In backend/app/services/dataset_service.py
from app.data.science_dataset import SCIENCE_PROBLEMS

# Add biology support
def find_biology_problem(self, question):
    # Search through biology problems
    pass
    """)

def show_biology_benefits():
    """Show benefits of Biology dataset"""
    
    print("\n🚀 Benefits of Biology Dataset")
    print("=" * 60)
    
    benefits = [
        {
            "benefit": "🧬 Biology Focus",
            "description": "Specialized high school biology content",
            "example": "Cell biology, genetics, evolution"
        },
        {
            "benefit": "📚 High Quality",
            "description": "Research-validated biology questions",
            "example": "Benchmark-quality problems"
        },
        {
            "benefit": "🎯 High School Level",
            "description": "Appropriate for your target audience",
            "example": "Advanced but accessible"
        },
        {
            "benefit": "📊 Multiple Choice",
            "description": "Standardized testing format",
            "example": "A, B, C, D options"
        },
        {
            "benefit": "🔬 Scientific Accuracy",
            "description": "Curated by biology experts",
            "example": "Factually correct content"
        }
    ]
    
    for benefit in benefits:
        print(f"\n{benefit['benefit']}: {benefit['description']}")
        print(f"   Example: {benefit['example']}")

def main():
    """Run the complete Biology integration"""
    
    print("🧬 MMLU High School Biology Dataset Integration")
    print("=" * 70)
    
    # Load dataset
    dataset = load_biology_dataset()
    
    if dataset:
        # Analyze structure
        analyze_biology_structure(dataset)
        
        # Convert to our format
        problems = convert_biology_to_our_format(dataset)
        
        if problems:
            # Save dataset
            save_biology_dataset(problems)
            
            # Show integration steps
            integrate_with_existing_system()
            
            # Show benefits
            show_biology_benefits()
            
            print("\n🎯 Summary:")
            print(f"✅ Successfully loaded Biology dataset")
            print(f"✅ Converted {len(problems)} problems")
            print(f"✅ Ready for integration")
            print(f"✅ High-quality high school biology problems")
            
            print("\n📋 Next Steps:")
            print("1. Review the converted problems")
            print("2. Add them to your science_dataset.py")
            print("3. Update dataset_service.py for biology")
            print("4. Test with your AI system")
            print("5. Consider loading more samples")
        else:
            print("❌ No problems were converted")
    else:
        print("❌ Could not load the dataset")

if __name__ == "__main__":
    main()





