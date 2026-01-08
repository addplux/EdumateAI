"""
Load and integrate the verifiable coding problems dataset into EduMate AI for Coding
"""

import json
import os
from typing import Dict, List, Any, Optional
from datasets import load_dataset

def load_verifiable_coding_dataset(sample_size: int = 100) -> List[Dict[str, Any]]:
    """
    Load the verifiable coding problems dataset from Hugging Face
    
    Args:
        sample_size: Number of problems to load (for testing/development)
    
    Returns:
        List of coding problems formatted for the app
    """
    try:
        print("Loading verifiable coding problems dataset...")
        
        # Load the dataset
        ds = load_dataset("open-r1/verifiable-coding-problems-python")
        
        # Get the train split (or test if available)
        if 'train' in ds:
            data = ds['train']
        elif 'test' in ds:
            data = ds['test']
        else:
            # Use the first available split
            data = ds[list(ds.keys())[0]]
        
        print(f"Dataset loaded successfully! Found {len(data)} problems.")
        
        # Convert to our app format
        coding_problems = []
        
        for i, item in enumerate(data):
            if i >= sample_size:
                break
                
            # Extract problem information
            problem = {
                "id": f"verifiable_{i}",
                "question": item.get("prompt", ""),
                "difficulty": _determine_difficulty(item),
                "topic": _extract_topic(item),
                "solution": {
                    "steps": _format_solution_steps(item),
                    "answer": item.get("reference_solution", ""),
                    "explanation": _generate_explanation(item)
                },
                "test_cases": _format_test_cases(item),
                "common_mistakes": _generate_common_mistakes(item),
                "source": "verifiable_coding_dataset"
            }
            
            coding_problems.append(problem)
        
        print(f"Successfully processed {len(coding_problems)} coding problems!")
        return coding_problems
        
    except Exception as e:
        print(f"Error loading dataset: {e}")
        print("Make sure you're logged in with: huggingface-cli login")
        return []

def _determine_difficulty(item: Dict[str, Any]) -> str:
    """Determine difficulty level based on problem characteristics"""
    prompt = item.get("prompt", "").lower()
    solution = item.get("reference_solution", "")
    
    # Simple heuristics for difficulty
    if len(solution.split('\n')) > 20 or any(word in prompt for word in ['algorithm', 'optimize', 'complex', 'recursive']):
        return "advanced"
    elif len(solution.split('\n')) > 10 or any(word in prompt for word in ['function', 'class', 'loop', 'array']):
        return "intermediate"
    else:
        return "beginner"

def _extract_topic(item: Dict[str, Any]) -> str:
    """Extract topic/category from the problem"""
    prompt = item.get("prompt", "").lower()
    
    # Topic mapping based on keywords
    if any(word in prompt for word in ['array', 'list', 'index']):
        return "arrays"
    elif any(word in prompt for word in ['string', 'text', 'character']):
        return "strings"
    elif any(word in prompt for word in ['number', 'integer', 'float', 'math']):
        return "numbers"
    elif any(word in prompt for word in ['loop', 'for', 'while', 'iterate']):
        return "loops"
    elif any(word in prompt for word in ['function', 'def', 'return']):
        return "functions"
    elif any(word in prompt for word in ['class', 'object', 'method']):
        return "oop"
    elif any(word in prompt for word in ['sort', 'search', 'algorithm']):
        return "algorithms"
    else:
        return "general"

def _format_solution_steps(item: Dict[str, Any]) -> List[str]:
    """Format the solution into step-by-step instructions"""
    solution = item.get("reference_solution", "")
    prompt = item.get("prompt", "")
    
    steps = [
        f"Step 1: Understand the problem - {prompt[:100]}...",
        "Step 2: Plan your approach",
        "Step 3: Write the solution",
        f"Step 4: Test with the provided examples",
        "Step 5: Verify the solution works correctly"
    ]
    
    return steps

def _generate_explanation(item: Dict[str, Any]) -> str:
    """Generate an explanation for the solution"""
    prompt = item.get("prompt", "")
    solution = item.get("reference_solution", "")
    
    return f"This problem requires understanding of Python programming concepts. The solution involves implementing the required functionality as specified in the problem statement. The reference solution demonstrates the correct approach to solve this coding challenge."

def _format_test_cases(item: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Format test cases from the dataset"""
    # The dataset might have input/output examples
    # This is a placeholder - you'd need to check the actual dataset structure
    return [
        {
            "input": "Example input",
            "expected_output": "Expected output",
            "description": "Test case description"
        }
    ]

def _generate_common_mistakes(item: Dict[str, Any]) -> List[str]:
    """Generate common mistakes for this type of problem"""
    topic = _extract_topic(item)
    
    mistake_map = {
        "arrays": [
            "Forgetting to handle empty arrays",
            "Off-by-one errors in array indexing",
            "Not considering edge cases"
        ],
        "strings": [
            "Case sensitivity issues",
            "Not handling special characters",
            "String immutability confusion"
        ],
        "functions": [
            "Missing return statement",
            "Incorrect parameter handling",
            "Not handling all edge cases"
        ],
        "loops": [
            "Infinite loop conditions",
            "Incorrect loop bounds",
            "Modifying loop variable inside loop"
        ]
    }
    
    return mistake_map.get(topic, [
        "Not handling edge cases",
        "Incorrect logic implementation",
        "Missing error handling"
    ])

def save_to_app_format(problems: List[Dict[str, Any]], filename: str = "verifiable_coding_problems.json"):
    """Save the problems in the app's expected format"""
    
    # Group by topic for better organization
    organized_problems = {}
    
    for problem in problems:
        topic = problem["topic"]
        if topic not in organized_problems:
            organized_problems[topic] = []
        organized_problems[topic].append(problem)
    
    # Save to file
    output_path = os.path.join("backend", filename)
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(organized_problems, f, indent=2, ensure_ascii=False)
    
    print(f"Saved {len(problems)} problems to {output_path}")
    
    # Also create a summary
    summary = {
        "total_problems": len(problems),
        "topics": list(organized_problems.keys()),
        "difficulty_distribution": {
            "beginner": len([p for p in problems if p["difficulty"] == "beginner"]),
            "intermediate": len([p for p in problems if p["difficulty"] == "intermediate"]),
            "advanced": len([p for p in problems if p["difficulty"] == "advanced"])
        },
        "source": "open-r1/verifiable-coding-problems-python"
    }
    
    summary_path = os.path.join("backend", "dataset_summary.json")
    with open(summary_path, 'w', encoding='utf-8') as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
    
    print(f"Dataset summary saved to {summary_path}")
    return organized_problems

def main():
    """Main function to load and process the dataset"""
    print("🚀 Loading Verifiable Coding Problems Dataset for EduMate AI for Coding")
    print("=" * 70)
    
    # Load a sample of problems (start with 50 for testing)
    problems = load_verifiable_coding_dataset(sample_size=50)
    
    if problems:
        # Save in app format
        organized_problems = save_to_app_format(problems)
        
        print("\n✅ Dataset Integration Complete!")
        print(f"📊 Loaded {len(problems)} coding problems")
        print(f"📚 Topics covered: {', '.join(organized_problems.keys())}")
        
        # Show sample problem
        if problems:
            sample = problems[0]
            print(f"\n📝 Sample Problem:")
            print(f"ID: {sample['id']}")
            print(f"Topic: {sample['topic']}")
            print(f"Difficulty: {sample['difficulty']}")
            print(f"Question: {sample['question'][:100]}...")
        
        print("\n🎯 Next Steps:")
        print("1. Update dataset_service.py to use this new dataset")
        print("2. Test the integration with your app")
        print("3. Increase sample_size for production use")
        
    else:
        print("❌ Failed to load dataset. Please check your Hugging Face login.")

if __name__ == "__main__":
    main()




