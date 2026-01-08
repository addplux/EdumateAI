"""
Load Python code instruction dataset from Kaggle
This dataset will provide real Python coding exercises and examples for students
"""

import os
import sys
import pandas as pd

# Add the app directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

def load_python_dataset():
    """Load the Python code instruction dataset from Kaggle."""
    try:
        print("📦 Loading Python Code Instruction Dataset from Kaggle...")
        print("=" * 60)
        
        # Install kagglehub if needed
        try:
            import kagglehub
            from kagglehub import KaggleDatasetAdapter
        except ImportError:
            print("⚠️  Installing kagglehub...")
            os.system("pip install kagglehub[pandas-datasets]")
            import kagglehub
            from kagglehub import KaggleDatasetAdapter
        
        # Load the dataset
        print("\n📥 Downloading dataset...")
        df = kagglehub.load_dataset(
            KaggleDatasetAdapter.PANDAS,
            "thedevastator/python-code-instruction-dataset",
            "",  # Load the main file
        )
        
        print(f"\n✅ Dataset loaded successfully!")
        print(f"📊 Total records: {len(df)}")
        print(f"📋 Columns: {list(df.columns)}")
        
        # Display first 5 records
        print("\n🔍 First 5 records:")
        print(df.head())
        
        # Save to local file for easy access
        output_path = os.path.join(os.path.dirname(__file__), 'app', 'data', 'python_instructions.csv')
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        df.to_csv(output_path, index=False)
        print(f"\n💾 Dataset saved to: {output_path}")
        
        # Analyze dataset structure
        print("\n📈 Dataset Analysis:")
        print(f"   - Shape: {df.shape}")
        print(f"   - Memory usage: {df.memory_usage().sum() / 1024 / 1024:.2f} MB")
        
        # Show sample instruction
        if len(df) > 0:
            print("\n📝 Sample Instruction:")
            print("-" * 60)
            first_row = df.iloc[0]
            for col in df.columns:
                print(f"{col}: {first_row[col][:200] if isinstance(first_row[col], str) else first_row[col]}...")
            print("-" * 60)
        
        return df
        
    except Exception as e:
        print(f"\n❌ Error loading dataset: {e}")
        print("\n💡 Make sure you have:")
        print("   1. Kaggle account set up")
        print("   2. Kaggle API credentials configured")
        print("   3. Internet connection")
        return None

if __name__ == "__main__":
    df = load_python_dataset()
    
    if df is not None:
        print("\n" + "=" * 60)
        print("🎉 Dataset ready to use!")
        print("\n📚 You can now:")
        print("   - Generate Python coding exercises")
        print("   - Provide real-world Python examples")
        print("   - Create practice challenges for students")
        print("   - Enhance AI tutor responses with actual code samples")

