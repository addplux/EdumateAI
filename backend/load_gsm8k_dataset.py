"""
Load GSM8K dataset for math problems and programming logic
This provides 8,000 grade school math word problems for programming logic training
"""

import os
import sys
import json
import pandas as pd

# Add the app directory to the Python path
sys.path.append(os.path.dirname(__file__))

def load_gsm8k_dataset():
    """Load the GSM8K dataset from Hugging Face."""
    try:
        print("🧮 Loading GSM8K Math Problems Dataset...")
        print("=" * 60)
        
        # Install datasets if needed
        try:
            from datasets import load_dataset
        except ImportError:
            print("⚠️  Installing datasets library...")
            os.system("pip install datasets")
            from datasets import load_dataset
        
        # Load the dataset
        print("\n📥 Downloading GSM8K dataset...")
        dataset = load_dataset("gsm8k", "main")
        
        # Get the train split (contains all problems)
        problems = dataset['train']
        
        print(f"\n✅ Dataset loaded successfully!")
        print(f"📊 Total problems: {len(problems)}")
        
        # Convert to our format
        converted_problems = []
        for i, problem in enumerate(problems):
            converted_problem = {
                "id": f"gsm8k_{i}",
                "question": problem['question'],
                "answer": problem['answer'],
                "difficulty": "intermediate",  # Default difficulty
                "topic": "math_word_problems",
                "type": "math_reasoning",
                "source": "GSM8K",
                "programming_relevance": "high",  # These help with programming logic
                "concepts": extract_math_concepts(problem['question']),
                "programming_skills": extract_programming_skills(problem['question'])
            }
            converted_problems.append(converted_problem)
        
        # Save to local file
        output_path = os.path.join(os.path.dirname(__file__), 'app', 'data', 'gsm8k_problems.json')
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(converted_problems, f, indent=2, ensure_ascii=False)
        
        print(f"\n💾 Dataset saved to: {output_path}")
        
        # Show sample problem
        if converted_problems:
            print("\n📝 Sample Problem:")
            print("-" * 60)
            sample = converted_problems[0]
            print(f"Question: {sample['question']}")
            print(f"Answer: {sample['answer']}")
            print(f"Concepts: {', '.join(sample['concepts'])}")
            print(f"Programming Skills: {', '.join(sample['programming_skills'])}")
            print("-" * 60)
        
        return converted_problems
        
    except Exception as e:
        print(f"\n❌ Error loading GSM8K dataset: {e}")
        print("\n💡 Make sure you have:")
        print("   1. Internet connection")
        print("   2. Hugging Face datasets library installed")
        return None

def extract_math_concepts(question):
    """Extract mathematical concepts from the question."""
    concepts = []
    question_lower = question.lower()
    
    if any(word in question_lower for word in ['add', 'plus', 'sum', 'total']):
        concepts.append('addition')
    if any(word in question_lower for word in ['subtract', 'minus', 'difference', 'less']):
        concepts.append('subtraction')
    if any(word in question_lower for word in ['multiply', 'times', 'product']):
        concepts.append('multiplication')
    if any(word in question_lower for word in ['divide', 'split', 'share']):
        concepts.append('division')
    if any(word in question_lower for word in ['percent', '%', 'percentage']):
        concepts.append('percentages')
    if any(word in question_lower for word in ['fraction', 'half', 'quarter']):
        concepts.append('fractions')
    if any(word in question_lower for word in ['average', 'mean']):
        concepts.append('averages')
    if any(word in question_lower for word in ['ratio', 'proportion']):
        concepts.append('ratios')
    
    return concepts if concepts else ['arithmetic']

def extract_programming_skills(question):
    """Extract programming skills that can be developed from the problem."""
    skills = []
    question_lower = question.lower()
    
    # Problem-solving and logic
    skills.append('problem_solving')
    skills.append('logical_thinking')
    
    # Data processing
    if any(word in question_lower for word in ['list', 'array', 'group', 'collection']):
        skills.append('data_structures')
    if any(word in question_lower for word in ['count', 'total', 'sum']):
        skills.append('iteration')
    if any(word in question_lower for word in ['if', 'when', 'condition']):
        skills.append('conditional_logic')
    
    # Mathematical operations
    if any(word in question_lower for word in ['calculate', 'compute', 'find']):
        skills.append('computation')
    if any(word in question_lower for word in ['compare', 'greater', 'less', 'equal']):
        skills.append('comparison')
    
    # Pattern recognition
    if any(word in question_lower for word in ['pattern', 'sequence', 'repeat']):
        skills.append('pattern_recognition')
    
    return skills

def create_gsm8k_service():
    """Create a service class for GSM8K dataset."""
    
    service_code = '''
"""
GSM8K Math Problems Service
Provides access to math word problems for programming logic training
"""

import json
import os
import random
from typing import List, Dict, Optional

class GSM8KService:
    def __init__(self):
        self.dataset_path = os.path.join(os.path.dirname(__file__), 'data', 'gsm8k_problems.json')
        self.problems = self._load_problems()
    
    def _load_problems(self) -> List[Dict]:
        """Load problems from JSON file."""
        try:
            with open(self.dataset_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            print("⚠️  GSM8K dataset not found. Run load_gsm8k_dataset.py first.")
            return []
    
    def get_problem(self, problem_id: str) -> Optional[Dict]:
        """Get a specific problem by ID."""
        for problem in self.problems:
            if problem['id'] == problem_id:
                return problem
        return None
    
    def get_random_problem(self) -> Optional[Dict]:
        """Get a random problem."""
        if self.problems:
            return random.choice(self.problems)
        return None
    
    def get_problems_by_concept(self, concept: str) -> List[Dict]:
        """Get problems by mathematical concept."""
        return [p for p in self.problems if concept in p['concepts']]
    
    def get_problems_by_skill(self, skill: str) -> List[Dict]:
        """Get problems by programming skill."""
        return [p for p in self.problems if skill in p['programming_skills']]
    
    def search_problems(self, keyword: str) -> List[Dict]:
        """Search problems by keyword in question."""
        keyword = keyword.lower()
        return [p for p in self.problems if keyword in p['question'].lower()]
    
    def get_problems_for_programming(self) -> List[Dict]:
        """Get problems that are most relevant for programming logic."""
        return [p for p in self.problems if p['programming_relevance'] == 'high']
    
    def get_problem_count(self) -> int:
        """Get total number of problems."""
        return len(self.problems)
    
    def get_dataset_stats(self) -> Dict:
        """Get dataset statistics."""
        if not self.problems:
            return {"total": 0}
        
        concepts = {}
        skills = {}
        
        for problem in self.problems:
            for concept in problem.get('concepts', []):
                concepts[concept] = concepts.get(concept, 0) + 1
            for skill in problem.get('programming_skills', []):
                skills[skill] = skills.get(skill, 0) + 1
        
        return {
            "total": len(self.problems),
            "concepts": concepts,
            "programming_skills": skills
        }
    
    def get_programming_exercise(self, skill: str) -> Optional[Dict]:
        """Get a math problem that can be used as a programming exercise."""
        relevant_problems = self.get_problems_by_skill(skill)
        if relevant_problems:
            return random.choice(relevant_problems)
        return None

# Create global instance
gsm8k_service = GSM8KService()
'''
    
    # Save service file
    service_path = os.path.join(os.path.dirname(__file__), 'app', 'services', 'gsm8k_service.py')
    os.makedirs(os.path.dirname(service_path), exist_ok=True)
    
    with open(service_path, 'w', encoding='utf-8') as f:
        f.write(service_code)
    
    print(f"\n🔧 GSM8K service created: {service_path}")

def main():
    """Run the complete GSM8K integration."""
    
    print("🧮 GSM8K Math Problems Dataset Integration")
    print("=" * 60)
    
    # Load dataset
    problems = load_gsm8k_dataset()
    
    # Create service
    create_gsm8k_service()
    
    if problems:
        print("\n🎯 Summary:")
        print(f"✅ Loaded {len(problems)} GSM8K math problems")
        print("✅ Created GSM8K service")
        print("✅ Ready for integration with your AI tutor")
        
        print("\n📋 Usage Examples:")
        print("""
# In your tutor service:
from app.services.gsm8k_service import gsm8k_service

# Get a random math problem
problem = gsm8k_service.get_random_problem()

# Get problems for specific programming skills
logic_problems = gsm8k_service.get_problems_by_skill("logical_thinking")

# Get programming exercise
exercise = gsm8k_service.get_programming_exercise("problem_solving")
        """)
        
        print("\n🚀 Next Steps:")
        print("1. Test the service with your AI tutor")
        print("2. Use math problems for programming logic training")
        print("3. Integrate with your Python/React learning content")
        print("4. Create programming exercises from math problems")
    
    else:
        print("\n❌ Failed to load GSM8K dataset")
        print("Please check your internet connection and try again.")

if __name__ == "__main__":
    main()
