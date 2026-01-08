"""
Load all datasets for the Python & React learning platform (Windows Compatible)
This script loads all the recommended datasets in one go
"""

import os
import sys
import subprocess

def run_script(script_name):
    """Run a Python script and return success status."""
    try:
        print(f"\nRunning {script_name}...")
        result = subprocess.run([sys.executable, script_name], 
                              capture_output=True, text=True, cwd=os.path.dirname(__file__))
        if result.returncode == 0:
            print(f"SUCCESS: {script_name} completed successfully")
            return True
        else:
            print(f"FAILED: {script_name} failed: {result.stderr}")
            return False
    except Exception as e:
        print(f"ERROR: Error running {script_name}: {e}")
        return False

def main():
    """Load all datasets for the learning platform."""
    print("Loading All Datasets for Python & React Learning Platform")
    print("=" * 70)
    
    # List of scripts to run
    scripts = [
        "load_python_programming_datasets.py",
        "load_react_frontend_datasets.py", 
        "update_stackoverflow_for_frontend.py"
    ]
    
    success_count = 0
    total_scripts = len(scripts)
    
    for script in scripts:
        if run_script(script):
            success_count += 1
    
    print(f"\nLoading Summary:")
    print(f"SUCCESSFUL: {success_count}/{total_scripts}")
    print(f"FAILED: {total_scripts - success_count}/{total_scripts}")
    
    if success_count == total_scripts:
        print("\nAll datasets loaded successfully!")
        print("\nWhat's Now Available:")
        print("Python Web Development Examples (Flask, FastAPI, Django)")
        print("React Frontend Examples (Hooks, Components, State Management)")
        print("Python & React Q&A Pairs (Detailed explanations with code)")
        
        print("\nNext Steps:")
        print("1. Start your backend: python main.py")
        print("2. Test in your frontend Programming Q&A tab")
        print("3. Try asking: 'Show me a FastAPI example'")
        print("4. Try asking: 'How do I use React hooks?'")
        
        print("\nTest Questions to Try:")
        print("- 'Create a FastAPI REST API with authentication'")
        print("- 'Show me a React form with validation'")
        print("- 'How do I connect React to Python backend?'")
        print("- 'Give me a Flask web application example'")
        
    else:
        print("\nSome datasets failed to load. Check the errors above.")
        print("You can still run your backend with: python main.py")
        print("But you'll have limited dataset content.")

if __name__ == "__main__":
    main()
