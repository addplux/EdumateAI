import requests
import json
import time
from typing import Dict, List, Optional, Any
from app.core.config import settings
from .dataset_service import DatasetService
from .local_ai_service import local_ai_service
from .tutor_service import tutor_service

try:
    import spacy  # type: ignore
except Exception:  # pragma: no cover
    spacy = None

try:
    from transformers import pipeline  # type: ignore
except Exception:  # pragma: no cover
    pipeline = None

class AIService:
    def __init__(self):
        self.api_key = settings.OPENAI_API_KEY
        self.nlp_provider = settings.NLP_PROVIDER
        self.dataset_service = DatasetService()  # Initialize dataset service
        
        # Initialize OpenRouter client only if API key is valid
        if self.api_key and not self.api_key.startswith("sk-placeholder"):
            self.client = "openrouter"  # Flag to indicate OpenRouter is available
            self.openrouter_url = "https://openrouter.ai/api/v1/chat/completions"
        else:
            self.client = None
            
        self._init_local_nlp()

    def _init_local_nlp(self) -> None:
        if self.nlp_provider == "spacy" and spacy is not None:
            try:
                # Expect the env to have the model installed, e.g., en_core_web_sm
                self.spacy_model = spacy.load("en_core_web_sm")
            except Exception:
                self.spacy_model = None
        elif self.nlp_provider == "transformers" and pipeline is not None:
            try:
                self.hf_pipeline = pipeline("text-generation", model=settings.TRANSFORMERS_MODEL)
            except Exception:
                self.hf_pipeline = None
        else:
            self.spacy_model = None
            self.hf_pipeline = None
    
    async def generate_tutor_response(
        self, 
        user_message: str, 
        context: Optional[Dict] = None,
        subject: Optional[str] = None,
        difficulty_level: str = "beginner"
    ) -> Dict[str, Any]:
        """Generate AI tutor response based on user message and context"""
        
        # Try Gemini tutor service first (our new AI-powered tutor!)
        try:
            gemini_response = await tutor_service.generate_tutor_response(
                user_message=user_message,
                context=context,
                subject=subject,
                difficulty_level=difficulty_level
            )
            
            # If Gemini works, return its response
            if "error" not in gemini_response:
                return gemini_response
        except Exception as e:
            print(f"Gemini tutor unavailable, falling back: {e}")
        
        # Fallback: try to find answer in datasets
        dataset_response = self.dataset_service.generate_ai_response(user_message, subject or "general")
        
        if dataset_response["type"] == "dataset_response":
            return {
                "response": dataset_response["content"],
                "model_used": f"dataset_{dataset_response['source']}",
                "tokens_used": None,
                "response_time_ms": 0,
                "source": "dataset"
            }
        elif dataset_response["type"] == "concept_explanation":
            return {
                "response": dataset_response["content"],
                "model_used": f"dataset_{dataset_response['source']}",
                "tokens_used": None,
                "response_time_ms": 0,
                "source": "dataset"
            }
        
        # If no dataset match, use legacy AI service
        system_prompt = self._build_tutor_system_prompt(subject, difficulty_level, context)
        
        try:
            # Try local AI service first if available
            if local_ai_service.is_loaded:
                local_response = local_ai_service.generate_tutor_response(
                    user_message=user_message,
                    context=context,
                    subject=subject,
                    difficulty_level=difficulty_level
                )
                return local_response
            
            # Fallback to OpenRouter API
            if not self.client:
                return {
                    "response": "I'm CodeMate, your AI coding tutor! I'm here to help you learn programming. What would you like to learn about today?",
                    "model_used": "gemini-fallback",
                    "tokens_used": None,
                    "response_time_ms": None
                }
            
            start_time = time.time()
            
            # Use OpenRouter API
            response = requests.post(
                url=self.openrouter_url,
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                    "HTTP-Referer": "http://localhost:8000",
                    "X-Title": "Learning App Backend"
                },
                data=json.dumps({
                    "model": "openai/gpt-3.5-turbo",
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_message}
                    ],
                    "max_tokens": 500,
                    "temperature": 0.7
                })
            )
            
            response_time = int((time.time() - start_time) * 1000)
            
            if response.status_code == 200:
                data = response.json()
                return {
                    "response": data["choices"][0]["message"]["content"],
                    "model_used": "gpt-3.5-turbo",
                    "tokens_used": {
                        "prompt_tokens": data.get("usage", {}).get("prompt_tokens", 0),
                        "completion_tokens": data.get("usage", {}).get("completion_tokens", 0),
                        "total_tokens": data.get("usage", {}).get("total_tokens", 0)
                    },
                    "response_time_ms": response_time
                }
            else:
                raise Exception(f"OpenRouter API error: {response.status_code} - {response.text}")
            
        except Exception as e:
            # Fallback to local NLP if configured
            if self.nlp_provider in ("spacy", "transformers"):
                local_resp = self._local_nlp_answer(user_message)
                return {
                    "response": local_resp or "Sorry, I couldn't process that right now.",
                    "error": str(e),
                    "model_used": self.nlp_provider,
                    "tokens_used": None,
                    "response_time_ms": None
                }
            return {
                "response": "I apologize, but I'm having trouble processing your request right now. Please try again later.",
                "error": str(e),
                "model_used": "gpt-3.5-turbo",
                "tokens_used": None,
                "response_time_ms": None
            }

    def _local_nlp_answer(self, question: str) -> Optional[str]:
        if self.nlp_provider == "spacy" and getattr(self, "spacy_model", None):
            doc = self.spacy_model(question)
            ents = ", ".join([f"{ent.text}({ent.label_})" for ent in doc.ents])
            return f"I parsed your question. Key entities: {ents if ents else 'none detected'}. Here's a concise explanation is currently limited without OpenAI."
        if self.nlp_provider == "transformers" and getattr(self, "hf_pipeline", None):
            out = self.hf_pipeline(question, max_new_tokens=80)
            text = out[0]["generated_text"] if out and isinstance(out, list) else ""
            return text
        return None
    
    def _build_tutor_system_prompt(
        self, 
        subject: Optional[str], 
        difficulty_level: str, 
        context: Optional[Dict]
    ) -> str:
        """Build system prompt for AI tutor"""
        
        base_prompt = f"""You are CodeMate, an intelligent AI coding tutor designed to help students learn programming effectively. 
        You specialize in JavaScript, React, Python, and other programming languages. You have access to a comprehensive database of verifiable coding problems and solutions.
        You should be encouraging, patient, and adapt your explanations to the student's coding level.
        
        Difficulty Level: {difficulty_level}
        """
        
        if subject:
            base_prompt += f"Subject Focus: {subject}\n"
        
        if context:
            if context.get("course_title"):
                base_prompt += f"Current Course: {context['course_title']}\n"
            if context.get("lesson_title"):
                base_prompt += f"Current Lesson: {context['lesson_title']}\n"
            if context.get("learning_goals"):
                base_prompt += f"Student's Learning Goals: {context['learning_goals']}\n"
        
        base_prompt += """
        
        Coding Tutor Guidelines:
        1. Always be encouraging and supportive - coding can be challenging!
        2. Break down complex programming concepts into simpler parts
        3. Provide code examples and explain each line
        4. Help debug errors and explain what went wrong
        5. Teach best practices and clean code principles
        6. Encourage hands-on practice and experimentation
        7. Explain the "why" behind programming concepts, not just the "how"
        8. Use real-world examples and projects when possible
        9. Help students think like programmers and problem-solve
        10. Suggest next steps and coding challenges to practice
        11. Always format code properly with syntax highlighting
        12. End with a coding challenge or next learning step
        """
        
        return base_prompt
    
    async def generate_quiz_questions(
        self, 
        topic: str, 
        difficulty: str = "beginner",
        num_questions: int = 5,
        question_types: List[str] = ["multiple_choice"]
    ) -> List[Dict[str, Any]]:
        """Generate quiz questions for a given topic"""
        
        system_prompt = f"""Generate {num_questions} coding quiz questions about {topic} at {difficulty} level.
        Focus on programming concepts, syntax, debugging, and best practices.
        Include a mix of question types: {', '.join(question_types)}.
        
        For each question, provide:
        1. Question text (programming-focused)
        2. Question type (multiple_choice, true_false, code_completion)
        3. Options (for multiple choice)
        4. Correct answer
        5. Explanation with code examples
        6. Points (1-5 based on difficulty)
        
        Return as JSON array.
        """
        
        try:
            if not self.client:
                return []
            
            # Use OpenRouter API
            response = requests.post(
                url=self.openrouter_url,
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                    "HTTP-Referer": "http://localhost:8000",
                    "X-Title": "Learning App Backend"
                },
                data=json.dumps({
                    "model": "openai/gpt-3.5-turbo",
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": f"Generate quiz questions for: {topic}"}
                    ],
                    "max_tokens": 1000,
                    "temperature": 0.7
                })
            )
            
            if response.status_code == 200:
                data = response.json()
                # Parse JSON response
                try:
                    questions_data = json.loads(data["choices"][0]["message"]["content"])
                    return questions_data
                except json.JSONDecodeError:
                    # If JSON parsing fails, return a simple format
                    content = data["choices"][0]["message"]["content"]
                    return [
                        {
                            "question": f"Question about {topic}",
                            "question_type": "multiple_choice",
                            "options": ["Option A", "Option B", "Option C", "Option D"],
                            "correct_answer": 0,
                            "explanation": content[:200] + "...",
                            "points": 1
                        }
                    ]
            else:
                raise Exception(f"OpenRouter API error: {response.status_code} - {response.text}")
            
        except Exception as e:
            return []
    
    async def generate_lesson_content(
        self, 
        topic: str, 
        difficulty: str = "beginner",
        content_type: str = "explanation"
    ) -> Dict[str, Any]:
        """Generate lesson content for a given topic"""
        
        system_prompt = f"""Create coding educational content about {topic} at {difficulty} level.
        Content type: {content_type}
        
        Provide:
        1. Clear explanation of the programming concept
        2. Key points to remember
        3. Code examples with explanations
        4. Common coding mistakes to avoid
        5. Hands-on practice suggestions
        6. Real-world applications
        7. Summary with next steps
        
        Make it engaging and practical for learning to code.
        """
        
        try:
            if not self.client:
                return {
                    "content": f"Unable to generate content for {topic} at this time.",
                    "error": "AI service not configured"
                }
            
            # Use OpenRouter API
            response = requests.post(
                url=self.openrouter_url,
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                    "HTTP-Referer": "http://localhost:8000",
                    "X-Title": "Learning App Backend"
                },
                data=json.dumps({
                    "model": "openai/gpt-3.5-turbo",
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": f"Create content about: {topic}"}
                    ],
                    "max_tokens": 800,
                    "temperature": 0.7
                })
            )
            
            if response.status_code == 200:
                data = response.json()
                return {
                    "content": data["choices"][0]["message"]["content"],
                    "topic": topic,
                    "difficulty": difficulty,
                    "content_type": content_type
                }
            else:
                raise Exception(f"OpenRouter API error: {response.status_code} - {response.text}")
            
        except Exception as e:
            return {
                "content": f"Unable to generate content for {topic} at this time.",
                "error": str(e)
            }
    
    async def analyze_learning_progress(
        self, 
        user_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Analyze user's learning progress and provide insights"""
        
        system_prompt = """Analyze the user's coding learning progress and provide insights and recommendations.
        
        Consider:
        1. Coding practice patterns and consistency
        2. Programming language strengths and weaknesses
        3. Problem-solving skills development
        4. Project completion and complexity
        5. Debugging skills improvement
        6. Code quality and best practices
        7. Recommendations for next programming challenges
        
        Provide actionable coding advice and encouragement.
        """
        
        try:
            user_context = f"""
            User Coding Learning Data:
            - Total coding time: {user_data.get('total_study_time', 0)} minutes
            - Current coding streak: {user_data.get('streak_days', 0)} days
            - Completed coding projects: {user_data.get('completed_courses', 0)}
            - Average coding quiz score: {user_data.get('avg_quiz_score', 0)}%
            - Programming goals: {user_data.get('learning_goals', 'Not set')}
            - Coding difficulty level: {user_data.get('difficulty_level', 'beginner')}
            """
            
            if not self.client:
                return {
                    "analysis": "Unable to analyze progress at this time.",
                    "recommendations": [],
                    "error": "AI service not configured"
                }
            
            # Use OpenRouter API
            response = requests.post(
                url=self.openrouter_url,
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                    "HTTP-Referer": "http://localhost:8000",
                    "X-Title": "Learning App Backend"
                },
                data=json.dumps({
                    "model": "openai/gpt-3.5-turbo",
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_context}
                    ],
                    "max_tokens": 400,
                    "temperature": 0.7
                })
            )
            
            if response.status_code == 200:
                data = response.json()
                return {
                    "analysis": data["choices"][0]["message"]["content"],
                    "recommendations": self._extract_recommendations(data["choices"][0]["message"]["content"])
                }
            else:
                raise Exception(f"OpenRouter API error: {response.status_code} - {response.text}")
            
        except Exception as e:
            return {
                "analysis": "Unable to analyze progress at this time.",
                "recommendations": [],
                "error": str(e)
            }
    
    def _extract_recommendations(self, analysis_text: str) -> List[str]:
        """Extract recommendations from analysis text"""
        # Simple extraction - in production, you might use more sophisticated NLP
        recommendations = []
        lines = analysis_text.split('\n')
        
        for line in lines:
            if any(keyword in line.lower() for keyword in ['recommend', 'suggest', 'try', 'consider', 'practice', 'learn', 'build', 'code']):
                recommendations.append(line.strip())
        
        return recommendations[:5]  # Return top 5 recommendations

# Global instance
ai_service = AIService()




