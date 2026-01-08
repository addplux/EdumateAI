"""
Verifiable Coding Dataset - Real programming problems from Hugging Face
"""

import json
import os
from typing import Dict, List, Optional, Any

def load_verifiable_problems():
    """Load verifiable coding problems from JSON file"""
    try:
        current_dir = os.path.dirname(os.path.abspath(__file__))
        json_path = os.path.join(current_dir, "..", "..", "verifiable_coding_problems.json")
        
        with open(json_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"Could not load verifiable coding problems: {e}")
        return {}

# Load verifiable problems
VERIFIABLE_PROBLEMS = load_verifiable_problems()

# Fallback to basic coding problems if verifiable dataset not available
BASIC_CODING_PROBLEMS = {
    "javascript_basic": [
        {
            "id": "js_001",
            "question": "How do you declare a variable in JavaScript?",
            "difficulty": "beginner",
            "topic": "variables",
            "solution": {
                "steps": [
                    "Step 1: Use 'let' for variables that can change",
                    "let name = 'John';",
                    "Step 2: Use 'const' for variables that won't change",
                    "const age = 25;",
                    "Step 3: Use 'var' (older syntax, not recommended)",
                    "var city = 'New York';"
                ],
                "answer": "Use 'let', 'const', or 'var' keywords",
                "explanation": "JavaScript has three ways to declare variables. 'let' and 'const' are preferred in modern JavaScript."
            },
            "common_mistakes": [
                "Forgetting to use a keyword (let/const/var)",
                "Using 'var' instead of 'let' or 'const'",
                "Trying to reassign a 'const' variable"
            ]
        }
    ]
}

# Use verifiable problems if available, otherwise fallback to basic
CODING_PROBLEMS = VERIFIABLE_PROBLEMS if VERIFIABLE_PROBLEMS else BASIC_CODING_PROBLEMS

# Print dataset status
if VERIFIABLE_PROBLEMS:
    total_problems = sum(len(problems) for problems in VERIFIABLE_PROBLEMS.values())
    print(f"✅ Verifiable coding dataset loaded: {total_problems} problems across {len(VERIFIABLE_PROBLEMS)} topics")
else:
    print("⚠️  Verifiable coding dataset not found - using basic fallback")

# Enhanced coding concepts
CODING_CONCEPTS = {
    "variables": {
        "definition": "Variables are containers that store data values in your program.",
        "key_points": [
            "Use 'let' for variables that can change",
            "Use 'const' for variables that won't change",
            "Avoid 'var' in modern JavaScript",
            "Variables must be declared before use"
        ],
        "examples": ["let name = 'John';", "const PI = 3.14159;", "let age = 25;"]
    },
    "functions": {
        "definition": "Functions are reusable blocks of code that perform specific tasks.",
        "key_points": [
            "Functions can take parameters (inputs)",
            "Functions can return values (outputs)",
            "Functions help avoid code repetition",
            "Arrow functions are shorter syntax"
        ],
        "examples": ["function add(a, b) { return a + b; }", "const multiply = (x, y) => x * y;"]
    },
    "arrays": {
        "definition": "Arrays are ordered collections of data that can hold multiple values.",
        "key_points": [
            "Arrays are zero-indexed (first element is at index 0)",
            "Use array methods like push(), pop(), map(), filter()",
            "Arrays can hold different data types",
            "Use length property to get array size"
        ],
        "examples": ["let fruits = ['apple', 'banana'];", "fruits.push('orange');"]
    },
    "loops": {
        "definition": "Loops allow you to repeat code execution multiple times.",
        "key_points": [
            "for loops: repeat a specific number of times",
            "while loops: repeat while condition is true",
            "forEach: iterate through array elements",
            "Avoid infinite loops with proper conditions"
        ],
        "examples": ["for (let i = 0; i < 5; i++) {}", "array.forEach(item => console.log(item));"]
    },
    "algorithms": {
        "definition": "Algorithms are step-by-step procedures for solving problems.",
        "key_points": [
            "Break complex problems into smaller steps",
            "Consider time and space complexity",
            "Test with different inputs",
            "Optimize for efficiency"
        ],
        "examples": ["Sorting algorithms", "Search algorithms", "Recursive solutions"]
    }
}

# Enhanced study tips for coding
CODING_STUDY_TIPS = [
    "Practice coding daily - consistency is key to improvement",
    "Build projects to apply what you learn - don't just read tutorials",
    "Read other people's code to learn different approaches",
    "Don't be afraid to make mistakes - errors are learning opportunities",
    "Use version control (Git) to track your code changes",
    "Join coding communities to get help and share knowledge",
    "Break complex problems into smaller, manageable pieces",
    "Learn to debug systematically - it's a crucial skill",
    "Write clean, readable code with good variable names",
    "Test your code with different inputs and edge cases",
    "Learn one programming language deeply before moving to others",
    "Build a portfolio of projects to showcase your skills"
]
