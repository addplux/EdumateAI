#!/usr/bin/env python3
"""
Example of how to integrate a real educational dataset
"""

def show_math_dataset_integration():
    """Show how to integrate the MATH dataset"""
    
    print("🧮 Integrating MATH Dataset")
    print("=" * 50)
    
    print("Step 1: Install required packages")
    print("pip install datasets")
    
    print("\nStep 2: Download the dataset")
    print("""
from datasets import load_dataset

# Download MATH dataset
dataset = load_dataset("hendrycks/competition_math")
print(f"Dataset size: {len(dataset['train'])} problems")
    """)
    
    print("\nStep 3: Convert to your format")
    print("""
def convert_math_dataset():
    converted_problems = []
    
    for item in dataset['train']:
        problem = {
            "id": f"math_{item['problem']}",
            "question": item['problem'],
            "difficulty": "intermediate",
            "topic": "algebra",  # You'd categorize this
            "solution": {
                "steps": item['solution'].split('\\n'),
                "answer": extract_final_answer(item['solution']),
                "explanation": item['solution']
            }
        }
        converted_problems.append(problem)
    
    return converted_problems
    """)
    
    print("\nStep 4: Add to your dataset service")
    print("""
# In your math_dataset.py
MATH_PROBLEMS = {
    "algebra_advanced": converted_problems[:1000],
    "geometry_advanced": converted_problems[1000:2000],
    # etc.
}
    """)

def show_science_dataset_integration():
    """Show how to integrate SciQ dataset"""
    
    print("\n🔬 Integrating SciQ Dataset")
    print("=" * 50)
    
    print("Step 1: Download SciQ dataset")
    print("""
from datasets import load_dataset

# Download SciQ dataset
dataset = load_dataset("allenai/sciq")
print(f"Dataset size: {len(dataset['train'])} questions")
    """)
    
    print("\nStep 2: Convert to your format")
    print("""
def convert_sciq_dataset():
    converted_problems = []
    
    for item in dataset['train']:
        problem = {
            "id": f"sci_{item['question']}",
            "question": item['question'],
            "difficulty": "beginner",
            "topic": item['subject'],
            "solution": {
                "steps": [
                    f"Question: {item['question']}",
                    f"Options: {item['choices']}",
                    f"Correct Answer: {item['correct_answer']}",
                    f"Explanation: {item['support']}"
                ],
                "answer": item['correct_answer'],
                "explanation": item['support']
            }
        }
        converted_problems.append(problem)
    
    return converted_problems
    """)

def show_khan_academy_integration():
    """Show how to integrate Khan Academy content"""
    
    print("\n🎓 Integrating Khan Academy Content")
    print("=" * 50)
    
    print("Step 1: Use Khan Academy API")
    print("""
import requests

def get_khan_academy_content(topic):
    # Khan Academy API endpoint
    url = f"https://www.khanacademy.org/api/v1/topic/{topic}"
    
    response = requests.get(url)
    if response.status_code == 200:
        data = response.json()
        return data
    return None
    """)
    
    print("\nStep 2: Extract educational content")
    print("""
def extract_khan_problems(topic_data):
    problems = []
    
    for item in topic_data.get('children', []):
        if item['kind'] == 'Exercise':
            problem = {
                "id": f"khan_{item['id']}",
                "question": item['title'],
                "difficulty": "beginner",
                "topic": topic_data['title'],
                "solution": {
                    "steps": [item['description']],
                    "answer": "See Khan Academy",
                    "explanation": item['description']
                }
            }
            problems.append(problem)
    
    return problems
    """)

def show_practical_example():
    """Show a practical example of integrating a small dataset"""
    
    print("\n📝 Practical Example: Adding 100 Math Problems")
    print("=" * 50)
    
    print("Here's how to add 100 real math problems to your system:")
    print("""
# 1. Download a small sample
from datasets import load_dataset
dataset = load_dataset("hendrycks/competition_math", split="train[:100]")

# 2. Convert to your format
new_math_problems = []
for i, item in enumerate(dataset):
    problem = {
        "id": f"real_math_{i}",
        "question": item['problem'],
        "difficulty": "intermediate",
        "topic": "algebra",
        "solution": {
            "steps": item['solution'].split('\\n'),
            "answer": "See solution",
            "explanation": item['solution']
        }
    }
    new_math_problems.append(problem)

# 3. Add to your existing dataset
MATH_PROBLEMS["algebra_real"] = new_math_problems

# 4. Test it
from app.services.dataset_service import DatasetService
ds = DatasetService()
response = ds.generate_ai_response("Solve this equation", "math")
print(response)
    """)

def show_benefits_of_real_datasets():
    """Show benefits of using real datasets"""
    
    print("\n🚀 Benefits of Using Real Datasets")
    print("=" * 50)
    
    benefits = [
        {
            "benefit": "📊 Large Scale",
            "description": "Thousands of real problems",
            "example": "MATH dataset: 12,500 problems"
        },
        {
            "benefit": "🎯 Quality",
            "description": "Curated by experts",
            "example": "Step-by-step solutions"
        },
        {
            "benefit": "🔄 Variety",
            "description": "Different difficulty levels",
            "example": "Beginner to advanced"
        },
        {
            "benefit": "💰 Free",
            "description": "No cost to use",
            "example": "Open source datasets"
        },
        {
            "benefit": "⚡ Ready",
            "description": "No need to create content",
            "example": "Download and use immediately"
        }
    ]
    
    for benefit in benefits:
        print(f"\n{benefit['benefit']}: {benefit['description']}")
        print(f"   Example: {benefit['example']}")

def main():
    """Run the integration guide"""
    
    print("🔧 Real Dataset Integration Guide")
    print("=" * 60)
    
    show_math_dataset_integration()
    show_science_dataset_integration()
    show_khan_academy_integration()
    show_practical_example()
    show_benefits_of_real_datasets()
    
    print("\n🎯 Next Steps:")
    print("1. Choose one dataset to start with (recommend MATH)")
    print("2. Download a small sample (100 problems)")
    print("3. Convert to your format")
    print("4. Test with your system")
    print("5. Expand gradually")
    print("6. Add more datasets over time")

if __name__ == "__main__":
    main()





