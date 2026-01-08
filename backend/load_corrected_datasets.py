#!/usr/bin/env python3
"""
Load math datasets with correct configurations
"""

from datasets import load_dataset
import json

def load_gsm8k_corrected():
    """Load GSM8K with correct config"""
    
    print("🧮 Loading GSM8K Dataset (Corrected)")
    print("=" * 50)
    
    try:
        # Load with 'main' config
        dataset = load_dataset("openai/gsm8k", "main", split="train[:10]")
        
        print(f"✅ Successfully loaded GSM8K")
        print(f"   Length: {len(dataset)}")
        
        # Show sample
        if len(dataset) > 0:
            sample = dataset[0]
            print(f"   Question: {sample['question']}")
            print(f"   Answer: {sample['answer']}")
        
        return dataset
        
    except Exception as e:
        print(f"❌ Could not load GSM8K: {e}")
        return None

def load_alternative_math_datasets():
    """Try alternative math datasets"""
    
    print("\n🧮 Trying Alternative Math Datasets")
    print("=" * 50)
    
    alternative_datasets = [
        "allenai/sciq",  # Science questions
        "commonsense_qa",  # Commonsense questions
        "allenai/ai2_arc",  # Science questions
    ]
    
    for dataset_name in alternative_datasets:
        try:
            print(f"\n🔄 Trying {dataset_name}...")
            dataset = load_dataset(dataset_name, split="train[:5]")
            
            print(f"✅ Successfully loaded {dataset_name}")
            print(f"   Length: {len(dataset)}")
            
            # Show sample
            if len(dataset) > 0:
                sample = dataset[0]
                print(f"   Keys: {list(sample.keys())}")
                for key, value in sample.items():
                    if isinstance(value, str) and len(value) > 100:
                        value = value[:100] + "..."
                    print(f"   {key}: {value}")
            
            return dataset
            
        except Exception as e:
            print(f"❌ Could not load {dataset_name}: {e}")
    
    return None

def create_comprehensive_sample_dataset():
    """Create a comprehensive sample dataset"""
    
    print("\n📝 Creating Comprehensive Sample Dataset")
    print("=" * 50)
    
    sample_problems = [
        # Algebra problems
        {
            "id": "alg_001",
            "question": "Solve for x: 2x + 5 = 13",
            "difficulty": "beginner",
            "topic": "linear_equations",
            "solution": {
                "steps": [
                    "Step 1: Subtract 5 from both sides",
                    "2x + 5 - 5 = 13 - 5",
                    "2x = 8",
                    "Step 2: Divide both sides by 2",
                    "2x ÷ 2 = 8 ÷ 2",
                    "x = 4"
                ],
                "answer": "x = 4",
                "explanation": "To solve linear equations, use inverse operations to isolate the variable."
            }
        },
        {
            "id": "alg_002",
            "question": "Solve for x: 3x - 7 = 14",
            "difficulty": "beginner",
            "topic": "linear_equations",
            "solution": {
                "steps": [
                    "Step 1: Add 7 to both sides",
                    "3x - 7 + 7 = 14 + 7",
                    "3x = 21",
                    "Step 2: Divide both sides by 3",
                    "3x ÷ 3 = 21 ÷ 3",
                    "x = 7"
                ],
                "answer": "x = 7",
                "explanation": "When you have subtraction, add the same number to both sides."
            }
        },
        # Geometry problems
        {
            "id": "geo_001",
            "question": "Find the area of a rectangle with length 8 cm and width 5 cm",
            "difficulty": "beginner",
            "topic": "area",
            "solution": {
                "steps": [
                    "Step 1: Identify the formula",
                    "Area = length × width",
                    "Step 2: Substitute values",
                    "Area = 8 cm × 5 cm",
                    "Step 3: Calculate",
                    "Area = 40 cm²"
                ],
                "answer": "40 cm²",
                "explanation": "The area of a rectangle is found by multiplying its length and width."
            }
        },
        {
            "id": "geo_002",
            "question": "Find the area of a triangle with base 6 cm and height 8 cm",
            "difficulty": "intermediate",
            "topic": "area",
            "solution": {
                "steps": [
                    "Step 1: Identify the formula",
                    "Area = (base × height) ÷ 2",
                    "Step 2: Substitute values",
                    "Area = (6 cm × 8 cm) ÷ 2",
                    "Step 3: Calculate",
                    "Area = 48 cm² ÷ 2",
                    "Area = 24 cm²"
                ],
                "answer": "24 cm²",
                "explanation": "The area of a triangle is half the product of its base and height."
            }
        },
        # Word problems
        {
            "id": "word_001",
            "question": "Sarah has 15 apples. She gives 7 apples to her friend. How many apples does Sarah have left?",
            "difficulty": "beginner",
            "topic": "word_problems",
            "solution": {
                "steps": [
                    "Step 1: Identify what we need to find",
                    "Apples Sarah has left",
                    "Step 2: Set up the problem",
                    "Starting apples - Given apples = Remaining apples",
                    "Step 3: Substitute values",
                    "15 - 7 = 8",
                    "Step 4: Answer",
                    "Sarah has 8 apples left"
                ],
                "answer": "8 apples",
                "explanation": "Subtract the number of apples given away from the total."
            }
        },
        {
            "id": "word_002",
            "question": "A store sells notebooks for $3 each. If you buy 4 notebooks, how much will you pay?",
            "difficulty": "beginner",
            "topic": "word_problems",
            "solution": {
                "steps": [
                    "Step 1: Identify what we need to find",
                    "Total cost for 4 notebooks",
                    "Step 2: Set up the problem",
                    "Price per notebook × Number of notebooks = Total cost",
                    "Step 3: Substitute values",
                    "$3 × 4 = $12",
                    "Step 4: Answer",
                    "You will pay $12"
                ],
                "answer": "$12",
                "explanation": "Multiply the price per item by the number of items."
            }
        },
        # Percentage problems
        {
            "id": "perc_001",
            "question": "What is 20% of 150?",
            "difficulty": "beginner",
            "topic": "percentages",
            "solution": {
                "steps": [
                    "Step 1: Convert percentage to decimal",
                    "20% = 0.20",
                    "Step 2: Multiply by the number",
                    "0.20 × 150 = 30",
                    "Step 3: Answer",
                    "20% of 150 is 30"
                ],
                "answer": "30",
                "explanation": "To find a percentage of a number, convert the percentage to a decimal and multiply."
            }
        },
        # Fractions
        {
            "id": "frac_001",
            "question": "What is 2/3 of 18?",
            "difficulty": "beginner",
            "topic": "fractions",
            "solution": {
                "steps": [
                    "Step 1: Set up the problem",
                    "2/3 × 18",
                    "Step 2: Multiply",
                    "(2 × 18) ÷ 3 = 36 ÷ 3 = 12",
                    "Step 3: Answer",
                    "2/3 of 18 is 12"
                ],
                "answer": "12",
                "explanation": "To find a fraction of a number, multiply the fraction by the number."
            }
        }
    ]
    
    print(f"✅ Created {len(sample_problems)} comprehensive sample problems")
    
    # Save to file
    with open("comprehensive_math_problems.json", "w", encoding="utf-8") as f:
        json.dump(sample_problems, f, indent=2, ensure_ascii=False)
    
    print("✅ Saved to comprehensive_math_problems.json")
    
    return sample_problems

def show_integration_with_sample():
    """Show how to integrate the sample dataset"""
    
    print("\n🔗 Integration with Sample Dataset")
    print("=" * 50)
    
    print("1. Update your math_dataset.py:")
    print("""
# In backend/app/data/math_dataset.py
import json

# Load comprehensive sample dataset
with open("comprehensive_math_problems.json", "r") as f:
    COMPREHENSIVE_PROBLEMS = json.load(f)

MATH_PROBLEMS = {
    "algebra_basic": [
        # Your existing problems
    ],
    "comprehensive_sample": COMPREHENSIVE_PROBLEMS
}
    """)
    
    print("\n2. Test the integration:")
    print("""
from app.services.dataset_service import DatasetService
ds = DatasetService()

# Test with different types of problems
test_questions = [
    "Solve for x: 2x + 5 = 13",
    "Find the area of a rectangle with length 8 cm and width 5 cm",
    "What is 20% of 150?"
]

for question in test_questions:
    response = ds.generate_ai_response(question, "math")
    print(f"Question: {question}")
    print(f"Response: {response['content'][:100]}...")
    print()
    """)

def main():
    """Run the complete process"""
    
    print("🧮 Math Dataset Integration (Corrected)")
    print("=" * 60)
    
    # Try loading real datasets
    gsm8k_dataset = load_gsm8k_corrected()
    alternative_dataset = load_alternative_math_datasets()
    
    # Create comprehensive sample
    sample_problems = create_comprehensive_sample_dataset()
    
    # Show integration steps
    show_integration_with_sample()
    
    print("\n🎯 Summary:")
    if gsm8k_dataset:
        print("✅ Successfully loaded GSM8K dataset")
    if alternative_dataset:
        print("✅ Successfully loaded alternative dataset")
    if sample_problems:
        print(f"✅ Created {len(sample_problems)} comprehensive sample problems")
    
    print("\n📋 Recommendations:")
    print("1. Start with the comprehensive sample dataset")
    print("2. Test your system with these problems")
    print("3. Gradually add more real datasets")
    print("4. Focus on quality over quantity")

if __name__ == "__main__":
    main()





