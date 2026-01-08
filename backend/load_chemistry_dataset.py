#!/usr/bin/env python3
"""
Load and integrate MMLU High School Chemistry dataset
"""

from datasets import load_dataset
import json

def load_chemistry_dataset():
    """Load MMLU High School Chemistry dataset"""
    
    print("🧪 Loading MMLU High School Chemistry Dataset")
    print("=" * 60)
    
    try:
        # Load the dataset (MMLU has 'test' and 'dev' splits)
        dataset = load_dataset("joey234/mmlu-high_school_chemistry", split="test[:20]")  # Load first 20 samples
        
        print(f"✅ Successfully loaded Chemistry dataset")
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
        print(f"❌ Could not load Chemistry dataset: {e}")
        return None

def analyze_chemistry_structure(dataset):
    """Analyze the structure of Chemistry dataset"""
    
    print("\n📊 Chemistry Dataset Structure Analysis")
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
    print("\n📝 Sample Chemistry Problems:")
    for i, item in enumerate(dataset[:3]):
        print(f"\nProblem {i+1}:")
        if hasattr(item, 'items'):
            for key, value in item.items():
                if isinstance(value, str) and len(value) > 150:
                    value = value[:150] + "..."
                print(f"  {key}: {value}")
        else:
            print(f"  Item: {item}")

def convert_chemistry_to_our_format(dataset):
    """Convert Chemistry dataset to our educational format"""
    
    print("\n🔄 Converting Chemistry to Our Format")
    print("=" * 60)
    
    converted_problems = []
    
    for i, item in enumerate(dataset):
        try:
            # Extract question
            question = item.get('question', f'Chemistry Problem {i+1}')
            
            # Extract choices if available
            choices = item.get('choices', [])
            choices_text = ""
            if choices:
                choices_text = "\n".join([f"{chr(65+j)}. {choice}" for j, choice in enumerate(choices)])
            
            # Extract answer
            answer = item.get('answer', 'No answer provided')
            
            # Create our format
            problem = {
                "id": f"chemistry_{i}",
                "question": question,
                "difficulty": "intermediate",  # MMLU is high school level
                "topic": "high_school_chemistry",
                "solution": {
                    "steps": [
                        f"Question: {question}",
                        f"Options: {choices_text}" if choices_text else "Multiple choice question",
                        f"Correct Answer: {answer}"
                    ],
                    "answer": answer,
                    "explanation": f"This is a high school chemistry problem from the MMLU dataset. The correct answer is {answer}."
                }
            }
            
            converted_problems.append(problem)
            
            print(f"✅ Converted chemistry problem {i+1}")
            print(f"   Question: {question[:80]}...")
            print(f"   Answer: {answer}")
            
        except Exception as e:
            print(f"❌ Error converting problem {i}: {e}")
    
    return converted_problems

def save_chemistry_dataset(problems):
    """Save converted Chemistry dataset"""
    
    print(f"\n💾 Saving Chemistry Dataset")
    print("=" * 60)
    
    # Save to JSON file
    with open("chemistry_problems.json", "w", encoding="utf-8") as f:
        json.dump(problems, f, indent=2, ensure_ascii=False)
    
    print(f"✅ Saved {len(problems)} Chemistry problems to chemistry_problems.json")
    
    # Show sample
    if problems:
        print("\n📝 Sample converted chemistry problem:")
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

def load_chemistry_problems():
    \"\"\"Load Chemistry problems from JSON file\"\"\"
    try:
        current_dir = os.path.dirname(os.path.abspath(__file__))
        json_path = os.path.join(current_dir, "..", "..", "chemistry_problems.json")
        
        with open(json_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"Could not load Chemistry problems: {e}")
        return []

# Load Chemistry problems
CHEMISTRY_PROBLEMS = load_chemistry_problems()

# Add to SCIENCE_PROBLEMS
SCIENCE_PROBLEMS = {
    "physics_basic": [
        # Your existing problems
    ],
    "chemistry_basic": [
        # Your existing problems
    ],
    "mmlu_biology": BIOLOGY_PROBLEMS,
    "mmlu_chemistry": CHEMISTRY_PROBLEMS  # Add this
}
    """)
    
    print("\n2. Update dataset_service.py:")
    print("""
# In backend/app/services/dataset_service.py
# Add chemistry keywords to pattern matching
chemistry_keywords = [
    'molar mass', 'mole', 'avogadro', 'stoichiometry',
    'periodic table', 'electron configuration', 'valence',
    'bonding', 'ionic', 'covalent', 'metallic',
    'acid', 'base', 'ph', 'neutralization',
    'oxidation', 'reduction', 'redox', 'electrochemistry',
    'thermodynamics', 'enthalpy', 'entropy', 'gibbs',
    'kinetics', 'reaction rate', 'catalyst', 'activation energy',
    'equilibrium', 'le chatelier', 'ksp', 'solubility',
    'organic', 'hydrocarbon', 'functional group', 'isomer'
]
    """)

def show_chemistry_benefits():
    """Show benefits of Chemistry dataset"""
    
    print("\n🚀 Benefits of Chemistry Dataset")
    print("=" * 60)
    
    benefits = [
        {
            "benefit": "🧪 Chemistry Focus",
            "description": "Specialized high school chemistry content",
            "example": "Stoichiometry, bonding, thermodynamics"
        },
        {
            "benefit": "📚 High Quality",
            "description": "Research-validated chemistry questions",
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
            "description": "Curated by chemistry experts",
            "example": "Factually correct content"
        }
    ]
    
    for benefit in benefits:
        print(f"\n{benefit['benefit']}: {benefit['description']}")
        print(f"   Example: {benefit['example']}")

def main():
    """Run the complete Chemistry integration"""
    
    print("🧪 MMLU High School Chemistry Dataset Integration")
    print("=" * 70)
    
    # Load dataset
    dataset = load_chemistry_dataset()
    
    if dataset:
        # Analyze structure
        analyze_chemistry_structure(dataset)
        
        # Convert to our format
        problems = convert_chemistry_to_our_format(dataset)
        
        if problems:
            # Save dataset
            save_chemistry_dataset(problems)
            
            # Show integration steps
            integrate_with_existing_system()
            
            # Show benefits
            show_chemistry_benefits()
            
            print("\n🎯 Summary:")
            print(f"✅ Successfully loaded Chemistry dataset")
            print(f"✅ Converted {len(problems)} problems")
            print(f"✅ Ready for integration")
            print(f"✅ High-quality high school chemistry problems")
            
            print("\n📋 Next Steps:")
            print("1. Review the converted problems")
            print("2. Add them to your science_dataset.py")
            print("3. Update dataset_service.py for chemistry")
            print("4. Test with your AI system")
            print("5. Consider loading more samples")
        else:
            print("❌ No problems were converted")
    else:
        print("❌ Could not load the dataset")

if __name__ == "__main__":
    main()





