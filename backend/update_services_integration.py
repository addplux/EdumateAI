"""
Update backend services to integrate all new datasets
This script updates the existing services to use the new datasets
"""

import os
import sys
import json

# Add the app directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

def update_tutor_service():
    """Update the tutor service to integrate all new datasets."""
    
    print("🤖 Updating Tutor Service Integration...")
    print("=" * 60)
    
    # Enhanced tutor service with all datasets
    tutor_service_code = '''
"""
Enhanced Tutor Service with Multiple Dataset Integration
Integrates HumanEval, React Examples, GSM8K, and Stack Overflow Q&A
"""

import os
import json
from typing import Dict, List, Optional, Any
from app.services.humaneval_service import humaneval_service
from app.services.react_examples_service import react_examples_service
from app.services.gsm8k_service import gsm8k_service
from app.services.stackoverflow_service import stackoverflow_service

class EnhancedTutorService:
    def __init__(self):
        self.humaneval = humaneval_service
        self.react_examples = react_examples_service
        self.gsm8k = gsm8k_service
        self.stackoverflow = stackoverflow_service
    
    async def get_python_challenge(self, difficulty: str = "intermediate") -> Dict:
        """Get a Python programming challenge from HumanEval."""
        try:
            if difficulty == "beginner":
                # Get easier problems
                problems = self.humaneval.get_problems_by_difficulty("beginner")
                if not problems:
                    problems = self.humaneval.problems[:10]  # First 10 are usually easier
            else:
                problem = self.humaneval.get_random_problem()
                if not problem:
                    return {"error": "No Python challenges available"}
                
                return {
                    "type": "python_challenge",
                    "title": f"Python Challenge: {problem['task_id']}",
                    "description": problem['prompt'],
                    "difficulty": difficulty,
                    "source": "HumanEval",
                    "test_cases": problem['test'],
                    "entry_point": problem['entry_point'],
                    "solution": problem['canonical_solution'],
                    "concepts": ["python", "programming", "algorithms"]
                }
        except Exception as e:
            return {"error": f"Failed to get Python challenge: {str(e)}"}
    
    async def get_react_example(self, topic: str = "hooks") -> Dict:
        """Get a React example from the React examples dataset."""
        try:
            examples = self.react_examples.get_examples_by_topic(topic)
            if not examples:
                example = self.react_examples.get_random_example()
            else:
                example = examples[0]  # Get first example from topic
            
            if not example:
                return {"error": "No React examples available"}
            
            return {
                "type": "react_example",
                "title": example['title'],
                "description": example['description'],
                "difficulty": example['difficulty'],
                "topic": example['topic'],
                "code": example['code'],
                "explanation": example['explanation'],
                "use_cases": example['use_cases'],
                "related_concepts": example['related_concepts'],
                "source": "React Examples"
            }
        except Exception as e:
            return {"error": f"Failed to get React example: {str(e)}"}
    
    async def get_math_problem(self, skill: str = "problem_solving") -> Dict:
        """Get a math problem for programming logic training."""
        try:
            problem = self.gsm8k.get_programming_exercise(skill)
            if not problem:
                problem = self.gsm8k.get_random_problem()
            
            if not problem:
                return {"error": "No math problems available"}
            
            return {
                "type": "math_problem",
                "title": "Programming Logic Problem",
                "question": problem['question'],
                "answer": problem['answer'],
                "difficulty": problem['difficulty'],
                "concepts": problem['concepts'],
                "programming_skills": problem['programming_skills'],
                "source": "GSM8K",
                "programming_relevance": "Use this problem to practice logical thinking and problem-solving skills that apply to programming."
            }
        except Exception as e:
            return {"error": f"Failed to get math problem: {str(e)}"}
    
    async def get_concept_explanation(self, concept: str) -> Dict:
        """Get a detailed explanation for a programming concept."""
        try:
            explanation = self.stackoverflow.get_explanation_for_concept(concept)
            if not explanation:
                # Search for concept in Q&A pairs
                search_results = self.stackoverflow.search_qa(concept)
                if search_results:
                    explanation = search_results[0]
                else:
                    return {"error": f"No explanation found for concept: {concept}"}
            
            return {
                "type": "concept_explanation",
                "title": explanation['question'],
                "answer": explanation['answer'],
                "difficulty": explanation['difficulty'],
                "topic": explanation['topic'],
                "tags": explanation['tags'],
                "programming_concept": explanation['programming_concept'],
                "code_examples": explanation.get('code_examples', []),
                "source": "Stack Overflow Q&A"
            }
        except Exception as e:
            return {"error": f"Failed to get concept explanation: {str(e)}"}
    
    async def get_adaptive_content(self, user_level: str, topic: str, content_type: str) -> Dict:
        """Get adaptive content based on user level and preferences."""
        try:
            if content_type == "python_challenge":
                return await self.get_python_challenge(user_level)
            elif content_type == "react_example":
                return await self.get_react_example(topic)
            elif content_type == "math_problem":
                return await self.get_math_problem("problem_solving")
            elif content_type == "concept_explanation":
                return await self.get_concept_explanation(topic)
            else:
                # Return mixed content
                import random
                content_types = ["python_challenge", "react_example", "math_problem", "concept_explanation"]
                selected_type = random.choice(content_types)
                return await self.get_adaptive_content(user_level, topic, selected_type)
        except Exception as e:
            return {"error": f"Failed to get adaptive content: {str(e)}"}
    
    async def search_content(self, query: str, content_type: str = "all") -> List[Dict]:
        """Search across all datasets for relevant content."""
        try:
            results = []
            
            if content_type in ["all", "python"]:
                # Search HumanEval
                python_results = self.humaneval.search_problems(query)
                for result in python_results[:3]:  # Limit to 3 results
                    results.append({
                        "type": "python_challenge",
                        "title": f"Python: {result['task_id']}",
                        "description": result['prompt'][:200] + "...",
                        "source": "HumanEval"
                    })
            
            if content_type in ["all", "react"]:
                # Search React examples
                react_results = self.react_examples.search_examples(query)
                for result in react_results[:3]:
                    results.append({
                        "type": "react_example",
                        "title": result['title'],
                        "description": result['description'],
                        "source": "React Examples"
                    })
            
            if content_type in ["all", "math"]:
                # Search GSM8K
                math_results = self.gsm8k.search_problems(query)
                for result in math_results[:3]:
                    results.append({
                        "type": "math_problem",
                        "title": "Math Problem",
                        "description": result['question'][:200] + "...",
                        "source": "GSM8K"
                    })
            
            if content_type in ["all", "concepts"]:
                # Search Stack Overflow
                qa_results = self.stackoverflow.search_qa(query)
                for result in qa_results[:3]:
                    results.append({
                        "type": "concept_explanation",
                        "title": result['question'],
                        "description": result['answer'][:200] + "...",
                        "source": "Stack Overflow Q&A"
                    })
            
            return results
        except Exception as e:
            return [{"error": f"Failed to search content: {str(e)}"}]
    
    def get_dataset_stats(self) -> Dict:
        """Get statistics from all datasets."""
        try:
            return {
                "humaneval": self.humaneval.get_dataset_stats(),
                "react_examples": self.react_examples.get_dataset_stats(),
                "gsm8k": self.gsm8k.get_dataset_stats(),
                "stackoverflow": self.stackoverflow.get_dataset_stats()
            }
        except Exception as e:
            return {"error": f"Failed to get dataset stats: {str(e)}"}
    
    async def get_personalized_recommendations(self, user_interests: List[str], user_level: str) -> List[Dict]:
        """Get personalized content recommendations based on user interests and level."""
        try:
            recommendations = []
            
            # Get content based on interests
            for interest in user_interests:
                if interest.lower() in ["python", "programming"]:
                    challenge = await self.get_python_challenge(user_level)
                    if "error" not in challenge:
                        recommendations.append(challenge)
                
                elif interest.lower() in ["react", "frontend", "javascript"]:
                    example = await self.get_react_example("hooks")
                    if "error" not in example:
                        recommendations.append(example)
                
                elif interest.lower() in ["math", "logic", "algorithms"]:
                    problem = await self.get_math_problem("problem_solving")
                    if "error" not in problem:
                        recommendations.append(problem)
                
                elif interest.lower() in ["concepts", "theory"]:
                    explanation = await self.get_concept_explanation("data_structures")
                    if "error" not in explanation:
                        recommendations.append(explanation)
            
            return recommendations[:5]  # Limit to 5 recommendations
        except Exception as e:
            return [{"error": f"Failed to get recommendations: {str(e)}"}]

# Create global instance
enhanced_tutor_service = EnhancedTutorService()
'''
    
    # Save enhanced tutor service
    service_path = os.path.join(os.path.dirname(__file__), 'app', 'services', 'enhanced_tutor_service.py')
    os.makedirs(os.path.dirname(service_path), exist_ok=True)
    
    with open(service_path, 'w', encoding='utf-8') as f:
        f.write(tutor_service_code)
    
    print(f"✅ Enhanced tutor service created: {service_path}")

def update_programming_qa_service():
    """Update the programming Q&A service to use new datasets."""
    
    print("\n🔧 Updating Programming Q&A Service...")
    
    # Enhanced programming Q&A service
    qa_service_code = '''
"""
Enhanced Programming Q&A Service
Integrates all datasets for comprehensive programming assistance
"""

import os
import json
from typing import Dict, List, Optional, Any
from app.services.humaneval_service import humaneval_service
from app.services.react_examples_service import react_examples_service
from app.services.gsm8k_service import gsm8k_service
from app.services.stackoverflow_service import stackoverflow_service

class EnhancedProgrammingQAService:
    def __init__(self):
        self.humaneval = humaneval_service
        self.react_examples = react_examples_service
        self.gsm8k = gsm8k_service
        self.stackoverflow = stackoverflow_service
    
    async def answer_programming_question(self, question: str, context: str = "programming") -> Dict:
        """Answer programming questions using all available datasets."""
        try:
            # Search for relevant content
            search_results = await self.search_relevant_content(question)
            
            # Get the most relevant result
            if search_results:
                best_match = search_results[0]
                return {
                    "answer": best_match.get("description", "No answer found"),
                    "source": best_match.get("source", "Unknown"),
                    "type": best_match.get("type", "general"),
                    "related_content": search_results[1:3]  # Include 2 more related items
                }
            else:
                return {
                    "answer": "I couldn't find a specific answer in my knowledge base. Please try rephrasing your question or ask about Python, React, math problems, or programming concepts.",
                    "source": "AI Fallback",
                    "type": "general",
                    "related_content": []
                }
        except Exception as e:
            return {
                "answer": f"Error processing question: {str(e)}",
                "source": "Error",
                "type": "error",
                "related_content": []
            }
    
    async def search_relevant_content(self, query: str) -> List[Dict]:
        """Search across all datasets for relevant content."""
        try:
            results = []
            
            # Search HumanEval for Python problems
            python_results = self.humaneval.search_problems(query)
            for result in python_results[:2]:
                results.append({
                    "type": "python_challenge",
                    "title": f"Python Problem: {result['task_id']}",
                    "description": result['prompt'],
                    "source": "HumanEval"
                })
            
            # Search React examples
            react_results = self.react_examples.search_examples(query)
            for result in react_results[:2]:
                results.append({
                    "type": "react_example",
                    "title": result['title'],
                    "description": result['description'],
                    "source": "React Examples"
                })
            
            # Search GSM8K for math problems
            math_results = self.gsm8k.search_problems(query)
            for result in math_results[:2]:
                results.append({
                    "type": "math_problem",
                    "title": "Math Problem",
                    "description": result['question'],
                    "source": "GSM8K"
                })
            
            # Search Stack Overflow Q&A
            qa_results = self.stackoverflow.search_qa(query)
            for result in qa_results[:2]:
                results.append({
                    "type": "concept_explanation",
                    "title": result['question'],
                    "description": result['answer'],
                    "source": "Stack Overflow Q&A"
                })
            
            return results
        except Exception as e:
            return [{"error": f"Search failed: {str(e)}"}]
    
    async def get_code_review_suggestions(self, code: str, language: str = "python") -> Dict:
        """Get code review suggestions using relevant examples."""
        try:
            if language.lower() == "python":
                # Get Python examples for comparison
                examples = self.humaneval.get_problems_by_difficulty("intermediate")
                if examples:
                    example = examples[0]
                    return {
                        "suggestions": [
                            "Consider using the pattern from this example:",
                            example['prompt'][:200] + "...",
                            "Here's a similar solution approach:",
                            example['canonical_solution'][:200] + "..."
                        ],
                        "source": "HumanEval Examples"
                    }
            
            elif language.lower() == "javascript" or language.lower() == "react":
                # Get React examples for comparison
                examples = self.react_examples.get_examples_by_topic("hooks")
                if examples:
                    example = examples[0]
                    return {
                        "suggestions": [
                            "Consider using this React pattern:",
                            example['title'],
                            "Here's a similar implementation:",
                            example['code'][:200] + "..."
                        ],
                        "source": "React Examples"
                    }
            
            return {
                "suggestions": ["Code looks good! Consider adding comments and error handling."],
                "source": "General Guidelines"
            }
        except Exception as e:
            return {
                "suggestions": [f"Error analyzing code: {str(e)}"],
                "source": "Error"
            }
    
    async def explain_concept(self, concept: str) -> Dict:
        """Explain programming concepts using Q&A database."""
        try:
            explanation = self.stackoverflow.get_explanation_for_concept(concept)
            if explanation:
                return {
                    "concept": concept,
                    "explanation": explanation['answer'],
                    "examples": explanation.get('code_examples', []),
                    "related_topics": explanation.get('tags', []),
                    "source": "Stack Overflow Q&A"
                }
            else:
                return {
                    "concept": concept,
                    "explanation": f"I don't have a specific explanation for '{concept}' in my knowledge base. Try asking about Python, React, data structures, or programming concepts.",
                    "examples": [],
                    "related_topics": [],
                    "source": "AI Fallback"
                }
        except Exception as e:
            return {
                "concept": concept,
                "explanation": f"Error explaining concept: {str(e)}",
                "examples": [],
                "related_topics": [],
                "source": "Error"
            }

# Create global instance
enhanced_qa_service = EnhancedProgrammingQAService()
'''
    
    # Save enhanced Q&A service
    service_path = os.path.join(os.path.dirname(__file__), 'app', 'services', 'enhanced_programming_qa_service.py')
    os.makedirs(os.path.dirname(service_path), exist_ok=True)
    
    with open(service_path, 'w', encoding='utf-8') as f:
        f.write(qa_service_code)
    
    print(f"✅ Enhanced Q&A service created: {service_path}")

def create_integration_script():
    """Create a script to run all dataset integrations."""
    
    print("\n📝 Creating Integration Script...")
    
    integration_script = '''
"""
Run all dataset integrations
This script loads all the new datasets and creates the enhanced services
"""

import os
import sys
import subprocess

def run_script(script_name):
    """Run a Python script and return success status."""
    try:
        result = subprocess.run([sys.executable, script_name], 
                              capture_output=True, text=True, cwd=os.path.dirname(__file__))
        if result.returncode == 0:
            print(f"✅ {script_name} completed successfully")
            return True
        else:
            print(f"❌ {script_name} failed: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ Error running {script_name}: {e}")
        return False

def main():
    """Run all dataset integrations."""
    print("🚀 Running All Dataset Integrations")
    print("=" * 60)
    
    scripts = [
        "load_humaneval_dataset.py",
        "create_react_examples_dataset.py", 
        "load_gsm8k_dataset.py",
        "create_stackoverflow_dataset.py"
    ]
    
    success_count = 0
    total_scripts = len(scripts)
    
    for script in scripts:
        print(f"\\n📦 Running {script}...")
        if run_script(script):
            success_count += 1
    
    print(f"\\n🎯 Integration Summary:")
    print(f"✅ Successful: {success_count}/{total_scripts}")
    print(f"❌ Failed: {total_scripts - success_count}/{total_scripts}")
    
    if success_count == total_scripts:
        print("\\n🎉 All datasets integrated successfully!")
        print("\\n📋 Next Steps:")
        print("1. Test the enhanced services")
        print("2. Update your API endpoints")
        print("3. Integrate with your frontend")
        print("4. Monitor performance and user feedback")
    else:
        print("\\n⚠️  Some integrations failed. Check the errors above.")

if __name__ == "__main__":
    main()
'''
    
    # Save integration script
    script_path = os.path.join(os.path.dirname(__file__), 'run_all_integrations.py')
    
    with open(script_path, 'w', encoding='utf-8') as f:
        f.write(integration_script)
    
    print(f"✅ Integration script created: {script_path}")

def main():
    """Run the complete service integration update."""
    
    print("🔧 Updating Backend Services Integration")
    print("=" * 60)
    
    # Update services
    update_tutor_service()
    update_programming_qa_service()
    create_integration_script()
    
    print("\n🎯 Summary:")
    print("✅ Enhanced tutor service created")
    print("✅ Enhanced Q&A service created")
    print("✅ Integration script created")
    
    print("\n📋 New Features Available:")
    print("1. 🐍 Python challenges from HumanEval")
    print("2. ⚛️ React examples and patterns")
    print("3. 🧮 Math problems for programming logic")
    print("4. 📚 Q&A pairs for concept explanations")
    print("5. 🔍 Cross-dataset search functionality")
    print("6. 🎯 Personalized content recommendations")
    
    print("\n🚀 Next Steps:")
    print("1. Run: python run_all_integrations.py")
    print("2. Test the enhanced services")
    print("3. Update your API endpoints")
    print("4. Integrate with your frontend")
    
    print("\n💡 Usage Examples:")
    print("""
# In your API endpoints:
from app.services.enhanced_tutor_service import enhanced_tutor_service
from app.services.enhanced_programming_qa_service import enhanced_qa_service

# Get Python challenge
challenge = await enhanced_tutor_service.get_python_challenge("intermediate")

# Get React example
example = await enhanced_tutor_service.get_react_example("hooks")

# Answer programming question
answer = await enhanced_qa_service.answer_programming_question("How do I use useState?")

# Get concept explanation
explanation = await enhanced_qa_service.explain_concept("data_structures")
    """)

if __name__ == "__main__":
    main()
