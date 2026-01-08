#!/usr/bin/env python3
"""
Setup Kaggle authentication and try alternative approaches
"""

import os
import kagglehub
from kagglehub import KaggleDatasetAdapter

def setup_kaggle_authentication():
    """Guide for setting up Kaggle authentication"""
    
    print("🔐 Kaggle Authentication Setup")
    print("=" * 50)
    
    print("To access Kaggle datasets, you need to:")
    print("1. Create a Kaggle account at https://www.kaggle.com")
    print("2. Go to Account settings")
    print("3. Create API token (kaggle.json)")
    print("4. Place kaggle.json in ~/.kaggle/ directory")
    
    print("\n📁 Check if kaggle.json exists:")
    kaggle_path = os.path.expanduser("~/.kaggle/kaggle.json")
    if os.path.exists(kaggle_path):
        print(f"✅ Found kaggle.json at {kaggle_path}")
    else:
        print(f"❌ kaggle.json not found at {kaggle_path}")
        print("Please download it from Kaggle and place it there")

def try_alternative_datasets():
    """Try alternative math datasets that are publicly available"""
    
    print("\n🔄 Trying Alternative Math Datasets")
    print("=" * 50)
    
    # Alternative datasets to try
    alternative_datasets = [
        "hendrycks/competition_math",  # MATH dataset
        "openai/gsm8k",  # Grade school math
        "liyucheng/Ape210K",  # Chinese math problems
    ]
    
    for dataset_name in alternative_datasets:
        try:
            print(f"\n🔄 Trying {dataset_name}...")
            
            # Try to load without specifying file
            df = kagglehub.dataset_load(dataset_name)
            print(f"✅ Successfully loaded {dataset_name}")
            print(f"   Type: {type(df)}")
            
            if hasattr(df, 'shape'):
                print(f"   Shape: {df.shape}")
            if hasattr(df, 'columns'):
                print(f"   Columns: {list(df.columns)}")
            
            return df
            
        except Exception as e:
            print(f"❌ Could not load {dataset_name}: {e}")
    
    return None

def try_huggingface_datasets():
    """Try Hugging Face datasets as alternative"""
    
    print("\n🤗 Trying Hugging Face Datasets")
    print("=" * 50)
    
    try:
        from datasets import load_dataset
        
        datasets_to_try = [
            "hendrycks/competition_math",
            "openai/gsm8k", 
            "allenai/sciq"
        ]
        
        for dataset_name in datasets_to_try:
            try:
                print(f"\n🔄 Trying {dataset_name} from Hugging Face...")
                dataset = load_dataset(dataset_name, split="train[:10]")  # Load first 10 samples
                
                print(f"✅ Successfully loaded {dataset_name}")
                print(f"   Type: {type(dataset)}")
                print(f"   Length: {len(dataset)}")
                
                # Show sample
                if len(dataset) > 0:
                    sample = dataset[0]
                    print(f"   Sample keys: {list(sample.keys())}")
                    for key, value in sample.items():
                        if isinstance(value, str) and len(value) > 100:
                            value = value[:100] + "..."
                        print(f"     {key}: {value}")
                
                return dataset
                
            except Exception as e:
                print(f"❌ Could not load {dataset_name}: {e}")
    
    except ImportError:
        print("❌ datasets library not installed")
        print("Install with: pip install datasets")
    
    return None

def create_sample_math_dataset():
    """Create a sample math dataset for testing"""
    
    print("\n📝 Creating Sample Math Dataset")
    print("=" * 50)
    
    sample_problems = [
        {
            "id": "sample_001",
            "question": "Solve for x: 3x + 7 = 22",
            "difficulty": "beginner",
            "topic": "linear_equations",
            "solution": {
                "steps": [
                    "Step 1: Subtract 7 from both sides",
                    "3x + 7 - 7 = 22 - 7",
                    "3x = 15",
                    "Step 2: Divide both sides by 3",
                    "3x ÷ 3 = 15 ÷ 3",
                    "x = 5"
                ],
                "answer": "x = 5",
                "explanation": "To solve linear equations, use inverse operations to isolate the variable."
            }
        },
        {
            "id": "sample_002",
            "question": "Find the area of a rectangle with length 10 cm and width 6 cm",
            "difficulty": "beginner",
            "topic": "geometry",
            "solution": {
                "steps": [
                    "Step 1: Identify the formula",
                    "Area = length × width",
                    "Step 2: Substitute values",
                    "Area = 10 cm × 6 cm",
                    "Step 3: Calculate",
                    "Area = 60 cm²"
                ],
                "answer": "60 cm²",
                "explanation": "The area of a rectangle is found by multiplying its length and width."
            }
        },
        {
            "id": "sample_003",
            "question": "What is 15% of 200?",
            "difficulty": "beginner",
            "topic": "percentages",
            "solution": {
                "steps": [
                    "Step 1: Convert percentage to decimal",
                    "15% = 0.15",
                    "Step 2: Multiply by the number",
                    "0.15 × 200 = 30"
                ],
                "answer": "30",
                "explanation": "To find a percentage of a number, convert the percentage to a decimal and multiply."
            }
        }
    ]
    
    print(f"✅ Created {len(sample_problems)} sample problems")
    
    # Save to file
    import json
    with open("sample_math_problems.json", "w") as f:
        json.dump(sample_problems, f, indent=2)
    
    print("✅ Saved to sample_math_problems.json")
    
    return sample_problems

def main():
    """Run all approaches"""
    
    print("🧮 Math Dataset Access Solutions")
    print("=" * 60)
    
    # Setup authentication
    setup_kaggle_authentication()
    
    # Try alternative Kaggle datasets
    kaggle_data = try_alternative_datasets()
    
    # Try Hugging Face datasets
    hf_data = try_huggingface_datasets()
    
    # Create sample dataset
    sample_data = create_sample_math_dataset()
    
    print("\n🎯 Summary:")
    if kaggle_data is not None:
        print("✅ Successfully loaded Kaggle dataset")
    if hf_data is not None:
        print("✅ Successfully loaded Hugging Face dataset")
    if sample_data is not None:
        print("✅ Created sample dataset for testing")
    
    print("\n📋 Next Steps:")
    print("1. If you got a dataset: Convert it to your format")
    print("2. If not: Use the sample dataset to test your system")
    print("3. Set up Kaggle authentication for future datasets")
    print("4. Try Hugging Face datasets as alternatives")

if __name__ == "__main__":
    main()





