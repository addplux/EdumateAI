"""
Load HumanEval dataset for Python code generation challenges
This provides 164 hand-written Python programming problems with test cases
"""

import os
import sys
import json
import pandas as pd

# Add the app directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

def load_humaneval_dataset():
    """Load the HumanEval dataset from Hugging Face."""
    try:
        print("🐍 Loading HumanEval Dataset...")
        print("=" * 60)
        
        # Install datasets if needed
        try:
            from datasets import load_dataset
        except ImportError:
            print("⚠️  Installing datasets library...")
            os.system("pip install datasets")
            from datasets import load_dataset
        
        # Load the dataset
        print("\n📥 Downloading HumanEval dataset...")
        dataset = load_dataset("openai_humaneval")
        
        # Get the test split (contains all problems)
        problems = dataset['test']
        
        print(f"\n✅ Dataset loaded successfully!")
        print(f"📊 Total problems: {len(problems)}")
        
        # Convert to our format
        converted_problems = []
        for i, problem in enumerate(problems):
            converted_problem = {
                "id": f"humaneval_{i}",
                "task_id": problem['task_id'],
                "prompt": problem['prompt'],
                "canonical_solution": problem['canonical_solution'],
                "test": problem['test'],
                "entry_point": problem['entry_point'],
                "difficulty": "intermediate",  # Default difficulty
                "topic": "python_programming",
                "type": "code_generation",
                "source": "HumanEval"
            }
            converted_problems.append(converted_problem)
        
        # Save to local file
        output_path = os.path.join(os.path.dirname(__file__), 'app', 'data', 'humaneval_problems.json')
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(converted_problems, f, indent=2, ensure_ascii=False)
        
        print(f"\n💾 Dataset saved to: {output_path}")
        
        # Show sample problem
        if converted_problems:
            print("\n📝 Sample Problem:")
            print("-" * 60)
            sample = converted_problems[0]
            print(f"Task ID: {sample['task_id']}")
            print(f"Prompt: {sample['prompt'][:200]}...")
            print(f"Solution: {sample['canonical_solution'][:200]}...")
            print("-" * 60)
        
        return converted_problems
        
    except Exception as e:
        print(f"\n❌ Error loading HumanEval dataset: {e}")
        print("\n💡 Make sure you have:")
        print("   1. Internet connection")
        print("   2. Hugging Face datasets library installed")
        return None

def create_humaneval_service():
    """Create a service class for HumanEval dataset."""
    
    service_code = '''
"""
HumanEval Dataset Service
Provides access to HumanEval Python programming problems
"""

import json
import os
import random
from typing import List, Dict, Optional

class HumanEvalService:
    def __init__(self):
        self.dataset_path = os.path.join(os.path.dirname(__file__), 'data', 'humaneval_problems.json')
        self.problems = self._load_problems()
    
    def _load_problems(self) -> List[Dict]:
        """Load problems from JSON file."""
        try:
            with open(self.dataset_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            print("⚠️  HumanEval dataset not found. Run load_humaneval_dataset.py first.")
            return []
    
    def get_problem(self, problem_id: str) -> Optional[Dict]:
        """Get a specific problem by ID."""
        for problem in self.problems:
            if problem['id'] == problem_id or problem['task_id'] == problem_id:
                return problem
        return None
    
    def get_random_problem(self) -> Optional[Dict]:
        """Get a random problem."""
        if self.problems:
            return random.choice(self.problems)
        return None
    
    def search_problems(self, keyword: str) -> List[Dict]:
        """Search problems by keyword in prompt."""
        keyword = keyword.lower()
        return [p for p in self.problems if keyword in p['prompt'].lower()]
    
    def get_problems_by_difficulty(self, difficulty: str) -> List[Dict]:
        """Get problems by difficulty level."""
        return [p for p in self.problems if p['difficulty'] == difficulty]
    
    def get_problem_count(self) -> int:
        """Get total number of problems."""
        return len(self.problems)
    
    def get_dataset_stats(self) -> Dict:
        """Get dataset statistics."""
        if not self.problems:
            return {"total": 0}
        
        difficulties = {}
        topics = {}
        
        for problem in self.problems:
            diff = problem.get('difficulty', 'unknown')
            topic = problem.get('topic', 'unknown')
            
            difficulties[diff] = difficulties.get(diff, 0) + 1
            topics[topic] = topics.get(topic, 0) + 1
        
        return {
            "total": len(self.problems),
            "difficulties": difficulties,
            "topics": topics
        }

# Create global instance
humaneval_service = HumanEvalService()
'''
    
    # Save service file
    service_path = os.path.join(os.path.dirname(__file__), 'app', 'services', 'humaneval_service.py')
    os.makedirs(os.path.dirname(service_path), exist_ok=True)
    
    with open(service_path, 'w', encoding='utf-8') as f:
        f.write(service_code)
    
    print(f"\n🔧 HumanEval service created: {service_path}")

def main():
    """Run the complete HumanEval integration."""
    
    print("🐍 HumanEval Dataset Integration")
    print("=" * 60)
    
    # Load dataset
    problems = load_humaneval_dataset()
    
    # Create service
    create_humaneval_service()
    
    if problems:
        print("\n🎯 Summary:")
        print(f"✅ Loaded {len(problems)} HumanEval problems")
        print("✅ Created HumanEval service")
        print("✅ Ready for integration with your AI tutor")
        
        print("\n📋 Usage Examples:")
        print("""
# In your tutor service:
from app.services.humaneval_service import humaneval_service

# Get a random problem
problem = humaneval_service.get_random_problem()

# Search for specific topics
problems = humaneval_service.search_problems("function")

# Get problem by ID
problem = humaneval_service.get_problem("humaneval_0")
        """)
        
        print("\n🚀 Next Steps:")
        print("1. Test the service with your AI tutor")
        print("2. Integrate with your programming Q&A")
        print("3. Add to your course content generation")
    
    else:
        print("\n❌ Failed to load HumanEval dataset")
        print("Please check your internet connection and try again.")

if __name__ == "__main__":
    main()
