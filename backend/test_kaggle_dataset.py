#!/usr/bin/env python3
"""
Test loading the Kaggle math dataset
"""

import kagglehub
from kagglehub import KaggleDatasetAdapter
import pandas as pd
import os

def test_dataset_loading():
    """Test loading the Kaggle math dataset"""
    
    print("🧮 Testing Kaggle Math Dataset Loading")
    print("=" * 50)
    
    # Common file names to try
    file_paths = [
        "train.csv",
        "test.csv",
        "train.json",
        "test.json", 
        "train.jsonl",
        "test.jsonl",
        "data.csv",
        "math_problems.csv",
        "problems.json"
    ]
    
    successful_loads = []
    
    for file_path in file_paths:
        try:
            print(f"\n🔄 Trying to load: {file_path}")
            
            df = kagglehub.load_dataset(
                KaggleDatasetAdapter.PANDAS,
                "awsaf49/math-dataset",
                file_path
            )
            
            print(f"✅ Successfully loaded {file_path}")
            print(f"   Shape: {df.shape}")
            print(f"   Columns: {list(df.columns)}")
            print(f"   Data types:")
            for col, dtype in df.dtypes.items():
                print(f"     {col}: {dtype}")
            
            print(f"   Sample data:")
            for i, row in df.head(2).iterrows():
                print(f"     Row {i}:")
                for col in df.columns:
                    value = str(row[col])
                    if len(value) > 100:
                        value = value[:100] + "..."
                    print(f"       {col}: {value}")
            
            successful_loads.append((file_path, df))
            
        except Exception as e:
            print(f"❌ Could not load {file_path}: {e}")
    
    return successful_loads

def analyze_loaded_data(successful_loads):
    """Analyze the successfully loaded data"""
    
    print(f"\n📊 Analysis of {len(successful_loads)} loaded files")
    print("=" * 50)
    
    for file_path, df in successful_loads:
        print(f"\n📄 File: {file_path}")
        print(f"Shape: {df.shape}")
        print(f"Columns: {list(df.columns)}")
        
        # Look for question/problem columns
        question_cols = [col for col in df.columns if 'problem' in col.lower() or 'question' in col.lower()]
        answer_cols = [col for col in df.columns if 'solution' in col.lower() or 'answer' in col.lower()]
        topic_cols = [col for col in df.columns if 'type' in col.lower() or 'category' in col.lower()]
        
        print(f"Potential question columns: {question_cols}")
        print(f"Potential answer columns: {answer_cols}")
        print(f"Potential topic columns: {topic_cols}")
        
        # Show unique values for categorical columns
        for col in df.columns:
            if df[col].dtype == 'object' and df[col].nunique() < 20:
                print(f"Unique values in {col}: {df[col].unique()[:10]}")

def convert_sample_data(successful_loads):
    """Convert a sample of the data to our format"""
    
    print(f"\n🔄 Converting Sample Data")
    print("=" * 50)
    
    converted_problems = []
    
    for file_path, df in successful_loads:
        print(f"\n📄 Converting from {file_path}...")
        
        # Take first 5 rows as sample
        sample_df = df.head(5)
        
        for i, row in sample_df.iterrows():
            try:
                # Try to identify columns
                question_col = None
                answer_col = None
                topic_col = None
                
                for col in df.columns:
                    if 'problem' in col.lower() or 'question' in col.lower():
                        question_col = col
                    elif 'solution' in col.lower() or 'answer' in col.lower():
                        answer_col = col
                    elif 'type' in col.lower() or 'category' in col.lower():
                        topic_col = col
                
                # Create problem
                problem = {
                    "id": f"kaggle_{file_path}_{i}",
                    "question": str(row[question_col]) if question_col else f"Problem from {file_path} row {i}",
                    "difficulty": "intermediate",
                    "topic": str(row[topic_col]) if topic_col else "general",
                    "solution": {
                        "steps": [str(row[answer_col])] if answer_col else ["No solution provided"],
                        "answer": str(row[answer_col]) if answer_col else "See solution",
                        "explanation": str(row[answer_col]) if answer_col else "No explanation"
                    }
                }
                
                converted_problems.append(problem)
                
                print(f"  ✅ Converted problem {i+1}")
                print(f"     Question: {problem['question'][:80]}...")
                print(f"     Topic: {problem['topic']}")
                
            except Exception as e:
                print(f"  ❌ Error converting row {i}: {e}")
    
    return converted_problems

def main():
    """Run the test"""
    
    print("🧪 Kaggle Math Dataset Test")
    print("=" * 60)
    
    # Test loading
    successful_loads = test_dataset_loading()
    
    if successful_loads:
        # Analyze
        analyze_loaded_data(successful_loads)
        
        # Convert sample
        converted_problems = convert_sample_data(successful_loads)
        
        print(f"\n🎯 Summary:")
        print(f"✅ Successfully loaded {len(successful_loads)} files")
        print(f"✅ Converted {len(converted_problems)} sample problems")
        print(f"✅ Ready for integration!")
        
        if converted_problems:
            print(f"\n📝 Sample converted problem:")
            sample = converted_problems[0]
            print(f"ID: {sample['id']}")
            print(f"Question: {sample['question']}")
            print(f"Topic: {sample['topic']}")
            print(f"Answer: {sample['solution']['answer']}")
    else:
        print("❌ Could not load any files from the dataset")
        print("This might be due to:")
        print("- Dataset not publicly available")
        print("- Need Kaggle authentication")
        print("- Different file structure")

if __name__ == "__main__":
    main()





