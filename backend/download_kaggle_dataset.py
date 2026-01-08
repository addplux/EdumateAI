"""
Download Kaggle Dataset for Python Courses
This script downloads the Python courses dataset from Kaggle
"""

import kagglehub
import os
import pandas as pd
import json

def download_python_courses_dataset():
    """Download the Python courses dataset from Kaggle"""
    try:
        print("🔄 Downloading Python courses dataset from Kaggle...")
        
        # Download the dataset
        path = kagglehub.dataset_download("aayushsameershah/python-courses-on-coursera")
        print(f"✅ Dataset downloaded to: {path}")
        
        # List files in the dataset
        files = os.listdir(path)
        print(f"📁 Files in dataset: {files}")
        
        # Process the dataset files
        for file in files:
            if file.endswith('.csv'):
                file_path = os.path.join(path, file)
                print(f"📊 Processing CSV file: {file}")
                
                # Read and display basic info about the CSV
                try:
                    df = pd.read_csv(file_path)
                    print(f"   - Shape: {df.shape}")
                    print(f"   - Columns: {list(df.columns)}")
                    print(f"   - First few rows:")
                    print(df.head())
                    
                    # Save a copy to our data directory
                    output_path = f"app/data/{file}"
                    df.to_csv(output_path, index=False)
                    print(f"   - Saved to: {output_path}")
                    
                except Exception as e:
                    print(f"   - Error reading {file}: {e}")
            
            elif file.endswith('.json'):
                file_path = os.path.join(path, file)
                print(f"📋 Processing JSON file: {file}")
                
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                    print(f"   - JSON structure: {type(data)}")
                    if isinstance(data, dict):
                        print(f"   - Keys: {list(data.keys())}")
                    elif isinstance(data, list):
                        print(f"   - List length: {len(data)}")
                        if len(data) > 0:
                            print(f"   - First item keys: {list(data[0].keys()) if isinstance(data[0], dict) else 'Not a dict'}")
                    
                    # Save a copy to our data directory
                    output_path = f"app/data/{file}"
                    with open(output_path, 'w', encoding='utf-8') as f:
                        json.dump(data, f, indent=2, ensure_ascii=False)
                    print(f"   - Saved to: {output_path}")
                    
                except Exception as e:
                    print(f"   - Error reading {file}: {e}")
        
        print("✅ Dataset processing complete!")
        return True
        
    except Exception as e:
        print(f"❌ Error downloading dataset: {e}")
        return False

if __name__ == "__main__":
    # Create data directory if it doesn't exist
    os.makedirs("app/data", exist_ok=True)
    
    # Download the dataset
    success = download_python_courses_dataset()
    
    if success:
        print("\n🎉 Python courses dataset downloaded successfully!")
        print("📚 You can now use this data in your learning app.")
    else:
        print("\n❌ Failed to download dataset. Please check your Kaggle setup.")













