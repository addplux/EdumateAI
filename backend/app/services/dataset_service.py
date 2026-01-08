"""
Dataset Service - Manages verifiable coding problems dataset
"""

from typing import Dict, List, Optional, Any
import re
from ..data.verifiable_coding_dataset import CODING_PROBLEMS, CODING_CONCEPTS, CODING_STUDY_TIPS

class DatasetService:
    """Service for managing and querying verifiable coding problems dataset"""
    
    def __init__(self):
        self.coding_problems = CODING_PROBLEMS
        self.coding_concepts = CODING_CONCEPTS
    
    def find_coding_problem(self, question: str) -> Optional[Dict[str, Any]]:
        """Find a matching coding problem in the verifiable dataset"""
        question_lower = question.lower()
        
        # Check for specific problem patterns
        for category, problems in self.coding_problems.items():
            for problem in problems:
                if self._is_similar_question(question_lower, problem["question"].lower()):
                    return problem
        
        return None
    
    def get_coding_concept(self, topic: str) -> Optional[Dict[str, Any]]:
        """Get coding concept explanation by topic"""
        topic_lower = topic.lower().replace(" ", "_")
        return self.coding_concepts.get(topic_lower)
    
    def get_study_tips(self, subject: str) -> List[str]:
        """Get study tips for coding"""
        if subject.lower() in ["coding", "programming", "javascript", "react", "python"]:
            return CODING_STUDY_TIPS
        else:
            return ["Practice coding regularly", "Build projects to apply what you learn", "Don't be afraid to make mistakes"]
    
    def _is_similar_question(self, question1: str, question2: str) -> bool:
        """Check if two questions are similar using BERT semantic similarity or keyword matching"""
        # For exact matches (most reliable)
        if question1.strip() == question2.strip():
            return True
        
        # Try BERT semantic similarity first if available
        try:
            from app.services.bert_similarity_service import bert_similarity_service
            if bert_similarity_service and bert_similarity_service.is_loaded:
                similarity = bert_similarity_service.calculate_similarity(question1, question2)
                # Use threshold of 0.7 for question matching (high threshold for accuracy)
                if similarity >= 0.7:
                    return True
        except Exception:
            # BERT not available, fall back to keyword matching
            pass
        
        # Fallback: For coding questions, use keyword matching
        coding_keywords = [
            'javascript', 'js', 'variable', 'let', 'const', 'var',
            'function', 'arrow function', '==', '===', 'comparison',
            'react', 'component', 'jsx', 'props', 'state',
            'debug', 'console.log', 'error', 'bug', 'debugger',
            'array', 'loop', 'for', 'while', 'algorithm',
            'html', 'css', 'dom', 'browser', 'web',
            'node', 'express', 'api', 'server', 'backend',
            'python', 'java', 'c++', 'programming', 'code',
            'syntax', 'semantic', 'runtime', 'compile',
            'object', 'class', 'method', 'property',
            'callback', 'promise', 'async', 'await',
            'git', 'github', 'version control', 'repository',
            'database', 'sql', 'mongodb', 'json',
            'framework', 'library', 'npm', 'package',
            'testing', 'unit test', 'integration', 'jest',
            'sort', 'search', 'filter', 'map', 'reduce',
            'string', 'number', 'boolean', 'null', 'undefined',
            'if', 'else', 'switch', 'case', 'break',
            'try', 'catch', 'throw', 'finally',
            'import', 'export', 'module', 'require'
        ]
        
        # Check for coding keyword matches
        question1_lower = question1.lower()
        question2_lower = question2.lower()
        
        # Check coding keywords
        coding_matches = 0
        for keyword in coding_keywords:
            if keyword in question1_lower and keyword in question2_lower:
                coding_matches += 1
        
        # If we have 2+ matching keywords, consider it a match
        if coding_matches >= 2:
            return True
        
        # For coding questions, check for programming terms
        coding_terms = ['function', 'variable', 'loop', 'array', 'object', 'class', 'method', 'algorithm']
        terms1 = [term for term in coding_terms if term in question1]
        terms2 = [term for term in coding_terms if term in question2]
        
        if len(terms1) > 0 and len(terms2) > 0:
            return len(set(terms1) & set(terms2)) > 0
        
        return False
    
    def generate_ai_response(self, question: str, subject: str = "general") -> Dict[str, Any]:
        """Generate an AI response using verifiable coding dataset"""
        
        # Try to find exact match in verifiable coding dataset
        if subject.lower() in ["coding", "programming", "javascript", "react", "python"]:
            problem = self.find_coding_problem(question)
            if problem:
                return {
                    "type": "dataset_response",
                    "content": self._format_coding_response(problem),
                    "source": "verifiable_coding_dataset"
                }
        
        # Check for concept explanations
        if "what is" in question.lower() or "explain" in question.lower():
            concept = None
            if subject.lower() in ["coding", "programming", "javascript", "react", "python"]:
                concept = self._extract_coding_concept(question)
            
            if concept:
                return {
                    "type": "concept_explanation",
                    "content": concept,
                    "source": "verifiable_coding_dataset"
                }
        
        # Fallback to general AI response
        return {
            "type": "ai_response",
            "content": "I'd be happy to help you with that coding question! Let me provide a detailed explanation.",
            "source": "ai_service"
        }
    
    def _format_coding_response(self, problem: Dict[str, Any]) -> str:
        """Format a coding problem response from verifiable dataset"""
        response = f"**{problem['question']}**\n\n"
        response += "**Solution:**\n"
        
        for step in problem["solution"]["steps"]:
            response += f"• {step}\n"
        
        response += f"\n**Answer:** {problem['solution']['answer']}\n"
        response += f"**Explanation:** {problem['solution']['explanation']}\n"
        
        if "common_mistakes" in problem:
            response += "\n**Common Mistakes to Avoid:**\n"
            for mistake in problem["common_mistakes"]:
                response += f"• {mistake}\n"
        
        if "test_cases" in problem:
            response += "\n**Test Cases:**\n"
            for test_case in problem["test_cases"]:
                response += f"• Input: {test_case.get('input', 'N/A')}\n"
                response += f"  Expected Output: {test_case.get('expected_output', 'N/A')}\n"
        
        return response
    
    def _extract_coding_concept(self, question: str) -> Optional[str]:
        """Extract and return coding concept explanation"""
        question_lower = question.lower()
        
        for topic, concept in self.coding_concepts.items():
            if topic.replace("_", " ") in question_lower:
                response = f"**{topic.replace('_', ' ').title()}**\n\n"
                response += f"**Definition:** {concept['definition']}\n\n"
                response += "**Key Points:**\n"
                for point in concept["key_points"]:
                    response += f"• {point}\n"
                response += "\n**Examples:**\n"
                for example in concept["examples"]:
                    response += f"• {example}\n"
                return response
        
        return None
    
    def get_dataset_stats(self) -> Dict[str, Any]:
        """Get statistics about the loaded dataset"""
        total_problems = sum(len(problems) for problems in self.coding_problems.values())
        
        difficulty_counts = {"beginner": 0, "intermediate": 0, "advanced": 0}
        for problems in self.coding_problems.values():
            for problem in problems:
                difficulty = problem.get("difficulty", "beginner")
                if difficulty in difficulty_counts:
                    difficulty_counts[difficulty] += 1
        
        return {
            "total_problems": total_problems,
            "topics": list(self.coding_problems.keys()),
            "difficulty_distribution": difficulty_counts,
            "concepts_available": len(self.coding_concepts),
            "source": "verifiable_coding_dataset"
        }