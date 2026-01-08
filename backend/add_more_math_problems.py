#!/usr/bin/env python3
"""
Example script showing how to add more problems to existing datasets
"""

# Example: Adding more math problems to math_dataset.py

NEW_MATH_PROBLEMS = {
    "algebra_intermediate": [
        {
            "id": "alg_003",
            "question": "Solve for x: 3x - 7 = 14",
            "difficulty": "intermediate",
            "topic": "linear_equations",
            "solution": {
                "steps": [
                    "Step 1: Add 7 to both sides",
                    "3x - 7 + 7 = 14 + 7",
                    "3x = 21",
                    "Step 2: Divide both sides by 3",
                    "3x ÷ 3 = 21 ÷ 3",
                    "x = 7"
                ],
                "answer": "x = 7",
                "explanation": "When you have subtraction, add the same number to both sides to isolate the variable."
            },
            "common_mistakes": [
                "Forgetting to add 7 to both sides",
                "Making arithmetic errors in addition"
            ]
        },
        {
            "id": "alg_004",
            "question": "Solve for x: 2(x + 3) = 10",
            "difficulty": "intermediate",
            "topic": "linear_equations",
            "solution": {
                "steps": [
                    "Step 1: Distribute the 2",
                    "2x + 6 = 10",
                    "Step 2: Subtract 6 from both sides",
                    "2x + 6 - 6 = 10 - 6",
                    "2x = 4",
                    "Step 3: Divide both sides by 2",
                    "2x ÷ 2 = 4 ÷ 2",
                    "x = 2"
                ],
                "answer": "x = 2",
                "explanation": "First distribute, then solve like a regular linear equation."
            },
            "common_mistakes": [
                "Forgetting to distribute the 2",
                "Not following order of operations"
            ]
        }
    ],
    "geometry_intermediate": [
        {
            "id": "geo_002",
            "question": "Find the area of a triangle with base 6 cm and height 8 cm",
            "difficulty": "intermediate",
            "topic": "area",
            "solution": {
                "steps": [
                    "Step 1: Identify the formula for triangle area",
                    "Area = (base × height) ÷ 2",
                    "Step 2: Substitute the given values",
                    "Area = (6 cm × 8 cm) ÷ 2",
                    "Step 3: Calculate",
                    "Area = 48 cm² ÷ 2",
                    "Area = 24 cm²"
                ],
                "answer": "24 cm²",
                "explanation": "The area of a triangle is half the product of its base and height."
            },
            "common_mistakes": [
                "Forgetting to divide by 2",
                "Confusing base and height"
            ]
        }
    ]
}

NEW_MATH_CONCEPTS = {
    "quadratic_equations": {
        "definition": "Quadratic equations are equations where the highest power of the variable is 2.",
        "key_points": [
            "Standard form: ax² + bx + c = 0",
            "Can be solved by factoring, completing the square, or quadratic formula",
            "May have 0, 1, or 2 real solutions"
        ],
        "examples": ["x² - 5x + 6 = 0", "2x² + 3x - 1 = 0"]
    },
    "pythagorean_theorem": {
        "definition": "In a right triangle, the square of the hypotenuse equals the sum of squares of the other two sides.",
        "key_points": [
            "Formula: a² + b² = c²",
            "Only works for right triangles",
            "c is always the hypotenuse (longest side)"
        ],
        "examples": ["3² + 4² = 5²", "5² + 12² = 13²"]
    }
}

print("📚 Example: How to Add More Math Problems")
print("=" * 50)
print("1. Add new problems to existing categories")
print("2. Create new categories for different difficulty levels")
print("3. Add new concepts with definitions and examples")
print("4. Test the integration")
print("\n🚀 Your dataset is ready to grow!")

# To add these to your actual dataset:
print("\n📝 To add these problems:")
print("1. Copy the NEW_MATH_PROBLEMS to math_dataset.py")
print("2. Copy the NEW_MATH_CONCEPTS to math_dataset.py")
print("3. Test with: python test_datasets.py")
print("4. Add more problems as needed!")





