#!/usr/bin/env python3
"""
Explore and integrate the Kaggle math dataset
"""

import kagglehub
from kagglehub import KaggleDatasetAdapter
import pandas as pd
import json

def explore_dataset():
    """Explore the Kaggle math dataset structure"""
    
    print("🧮 Exploring Kaggle Math Dataset")
    print("=" * 50)
    
    try:
        # First, let's see what files are available
        print("📁 Available files in the dataset:")
        
        # List all files in the dataset
        files = kagglehub.list_files("awsaf49/math-dataset")
        for file in files:
            print(f"  - {file}")
        
        print("\n📊 Loading dataset files...")
        
        # Try to load different files
        file_paths = [
            "train.csv",
            "test.csv", 
            "train.json",
            "test.json",
            "train.jsonl",
            "test.jsonl"
        ]
        
        loaded_data = {}
        
        for file_path in file_paths:
            try:
                print(f"\n🔄 Trying to load: {file_path}")
                df = kagglehub.load_dataset(
                    KaggleDatasetAdapter.PANDAS,
                    "awsaf49/math-dataset",
                    file_path
                )
                loaded_data[file_path] = df
                print(f"✅ Successfully loaded {file_path}")
                print(f"   Shape: {df.shape}")
                print(f"   Columns: {list(df.columns)}")
                print(f"   First few rows:")
                print(df.head(2))
                
            except Exception as e:
                print(f"❌ Could not load {file_path}: {e}")
        
        return loaded_data
        
    except Exception as e:
        print(f"❌ Error exploring dataset: {e}")
        return None

def analyze_dataset_structure(data):
    """Analyze the structure of the loaded dataset"""
    
    print("\n📊 Dataset Structure Analysis")
    print("=" * 50)
    
    if not data:
        print("No data loaded to analyze")
        return
    
    for filename, df in data.items():
        print(f"\n📄 File: {filename}")
        print(f"Shape: {df.shape}")
        print(f"Columns: {list(df.columns)}")
        
        # Show data types
        print("Data types:")
        for col, dtype in df.dtypes.items():
            print(f"  {col}: {dtype}")
        
        # Show sample data
        print("Sample data:")
        for i, row in df.head(3).iterrows():
            print(f"  Row {i}:")
            for col in df.columns:
                value = str(row[col])[:100]  # Truncate long values
                print(f"    {col}: {value}")
            print()

def convert_to_our_format(data):
    """Convert Kaggle dataset to our educational format"""
    
    print("\n🔄 Converting to Educational Format")
    print("=" * 50)
    
    converted_problems = []
    
    for filename, df in data.items():
        print(f"\n📄 Converting {filename}...")
        
        # Common column mappings
        question_cols = ['problem', 'question', 'Problem', 'Question']
        answer_cols = ['solution', 'answer', 'Solution', 'Answer']
        topic_cols = ['type', 'category', 'Type', 'Category']
        
        # Find the right columns
        question_col = None
        answer_col = None
        topic_col = None
        
        for col in df.columns:
            if col.lower() in ['problem', 'question']:
                question_col = col
            elif col.lower() in ['solution', 'answer']:
                answer_col = col
            elif col.lower() in ['type', 'category']:
                topic_col = col
        
        print(f"Question column: {question_col}")
        print(f"Answer column: {answer_col}")
        print(f"Topic column: {topic_col}")
        
        # Convert each row
        for i, row in df.iterrows():
            try:
                problem = {
                    "id": f"kaggle_{filename}_{i}",
                    "question": str(row[question_col]) if question_col else f"Problem {i}",
                    "difficulty": "intermediate",
                    "topic": str(row[topic_col]) if topic_col else "general",
                    "solution": {
                        "steps": [str(row[answer_col])] if answer_col else ["No solution provided"],
                        "answer": str(row[answer_col]) if answer_col else "See solution",
                        "explanation": str(row[answer_col]) if answer_col else "No explanation"
                    }
                }
                converted_problems.append(problem)
                
            except Exception as e:
                print(f"Error converting row {i}: {e}")
        
        print(f"Converted {len(converted_problems)} problems from {filename}")
    
    return converted_problems

def save_converted_dataset(problems):
    """Save the converted dataset to our format"""
    
    print(f"\n💾 Saving {len(problems)} converted problems")
    print("=" * 50)
    
    # Save to JSON file
    output_file = "kaggle_math_problems.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(problems, f, indent=2, ensure_ascii=False)
    
    print(f"✅ Saved to {output_file}")
    
    # Show sample of converted problems
    print("\n📝 Sample converted problems:")
    for i, problem in enumerate(problems[:3]):
        print(f"\nProblem {i+1}:")
        print(f"  ID: {problem['id']}")
        print(f"  Question: {problem['question'][:100]}...")
        print(f"  Topic: {problem['topic']}")
        print(f"  Answer: {problem['solution']['answer'][:100]}...")

def integrate_with_our_system(problems):
    """Show how to integrate with our existing system"""
    
    print("\n🔗 Integration with Our System")
    print("=" * 50)
    
    print("Step 1: Add to math_dataset.py")
    print("""
# In backend/app/data/math_dataset.py
from .kaggle_math_problems import KAGGLE_MATH_PROBLEMS

MATH_PROBLEMS = {
    "algebra_basic": [
        # Your existing problems
    ],
    "kaggle_problems": KAGGLE_MATH_PROBLEMS  # Add this
}
    """)
    
    print("\nStep 2: Create kaggle_math_problems.py")
    print("""
# backend/app/data/kaggle_math_problems.py
KAGGLE_MATH_PROBLEMS = [
    # Your converted problems here
]
    """)
    
    print("\nStep 3: Test integration")
    print("""
from app.services.dataset_service import DatasetService
ds = DatasetService()

# Test with a Kaggle problem
response = ds.generate_ai_response("Your Kaggle question here", "math")
print(response)
    """)

def main():
    """Run the complete exploration and integration"""
    
    print("🧮 Kaggle Math Dataset Integration")
    print("=" * 60)
    
    # Explore the dataset
    data = explore_dataset()
    
    if data:
        # Analyze structure
        analyze_dataset_structure(data)
        
        # Convert to our format
        problems = convert_to_our_format(data)
        
        if problems:
            # Save converted dataset
            save_converted_dataset(problems)
            
            # Show integration steps
            integrate_with_our_system(problems)
            
            print("\n🎯 Next Steps:")
            print("1. Review the converted problems")
            print("2. Add them to your math_dataset.py")
            print("3. Test with your AI system")
            print("4. Expand with more Kaggle datasets")
        else:
            print("❌ No problems were converted")
    else:
        print("❌ Could not load the dataset")

if __name__ == "__main__":
    main()





