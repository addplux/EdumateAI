"""
AI Tutor Service - Powered by Google Gemini
Provides personalized tutoring for programming and coding topics
"""

import os
import logging
from datetime import datetime
from typing import Dict, Any, Optional, List
from app.core.config import settings

logger = logging.getLogger(__name__)

# Try to import new google-genai SDK
try:
    from google import genai as google_genai
    # Verify Client is available
    if hasattr(google_genai, 'Client'):
        NEW_GENAI_AVAILABLE = True
        logger.info("✅ New google-genai SDK detected (with Client)")
    else:
        raise ImportError("Client not found in google.genai")
except ImportError as e:
    # Fallback to old API if new one not available
    logger.warning(f"⚠️ New google-genai SDK not available: {e}, falling back to old API")
    try:
        import google.generativeai as google_genai
        NEW_GENAI_AVAILABLE = False
    except ImportError:
        google_genai = None
        NEW_GENAI_AVAILABLE = False

# Import Python dataset service
try:
    from .python_dataset_service import python_dataset_service
    PYTHON_DATASET_AVAILABLE = True
except:
    PYTHON_DATASET_AVAILABLE = False
    logger.warning("Python dataset service not available")

# Import Student analytics service
try:
    from .student_analytics_service import student_analytics_service
    ANALYTICS_AVAILABLE = True
except:
    ANALYTICS_AVAILABLE = False
    logger.warning("Student analytics service not available")

class TutorService:
    """Service for AI-powered tutoring using Google Gemini"""
    
    def __init__(self):
        self.client = None
        self.model_name = None
        self.api_key = None
        self.use_new_api = NEW_GENAI_AVAILABLE
        self._initialize_gemini()
    
    def _initialize_gemini(self):
        """Initialize the Gemini model using the new google-genai SDK."""
        try:
            if not google_genai:
                logger.error("❌ google-genai package not available")
                self.client = None
                self.model_name = None
                return
            
            # Try environment variable first, then settings
            api_key = os.getenv("GEMINI_API_KEY") or getattr(settings, 'GEMINI_API_KEY', None)
            self.api_key = api_key
            
            # Check if API key is valid (not placeholder)
            if not api_key or api_key in ["your_gemini_api_key_here", "placeholder", ""]:
                logger.warning("⚠️ GEMINI_API_KEY not configured or is placeholder, tutor service will use fallback responses")
                self.client = None
                self.model_name = None
                return

            # Use new API if available
            if NEW_GENAI_AVAILABLE:
                try:
                    logger.info("🔄 Initializing new google-genai Client with API key...")
                    # Initialize client with API key
                    self.client = google_genai.Client(api_key=api_key)
                    logger.info("✅ Client created successfully")
                    
                    # ALWAYS use gemini-2.5-flash - NO other models, NO gemini-pro EVER
                    # Try to verify it's available, but use it regardless
                    self.model_name = 'gemini-2.5-flash'
                    
                    # Optional: Verify the model exists (but don't change our choice)
                    try:
                        logger.debug("📋 Listing available models...")
                        models = self.client.models.list()
                        available_2_5_models = []
                        for model in models:
                            model_name = model.name if hasattr(model, 'name') else str(model)
                            if model_name.startswith('models/'):
                                model_name = model_name.replace('models/', '')
                            # Only look for 2.5 models, explicitly exclude gemini-pro
                            if '2.5' in model_name and 'gemini-pro' not in model_name.lower():
                                available_2_5_models.append(model_name)
                        
                        if available_2_5_models:
                            # Prefer gemini-2.5-flash if available
                            if 'gemini-2.5-flash' in available_2_5_models:
                                self.model_name = 'gemini-2.5-flash'
                            elif 'gemini-2.5-pro' in available_2_5_models:
                                self.model_name = 'gemini-2.5-pro'
                            else:
                                self.model_name = available_2_5_models[0]
                            logger.info(f"📋 Found 2.5 models: {available_2_5_models}")
                        else:
                            logger.warning("⚠️ No 2.5 models found in list, using gemini-2.5-flash anyway")
                    except Exception as list_error:
                        logger.warning(f"⚠️ Could not list models: {list_error}, using gemini-2.5-flash")
                    
                    logger.info(f"✅ Gemini tutor client initialized with model: {self.model_name} (2.5 ONLY, NO gemini-pro)")
                    
                except Exception as e:
                    logger.error(f"❌ Failed to initialize new Gemini API: {e}")
                    logger.error(f"   Error type: {type(e).__name__}")
                    logger.error(f"   Error details: {str(e)}")
                    # Don't fall back to old API here - let it fail and use fallback responses
                    self.client = None
                    self.model_name = None
            else:
                # Fallback to old API - but STILL use 2.5 models
                logger.warning("⚠️ Using old google.generativeai API (google-genai not available)")
                google_genai.configure(api_key=api_key)
                # Try 2.5 models first, fall back to 1.5 only if 2.5 doesn't work
                try:
                    self.client = google_genai.GenerativeModel('gemini-2.5-flash')
                    self.model_name = 'gemini-2.5-flash'
                    logger.info(f"✅ Gemini tutor model initialized (old API, 2.5): {self.model_name}")
                except Exception:
                    try:
                        self.client = google_genai.GenerativeModel('gemini-2.5-pro')
                        self.model_name = 'gemini-2.5-pro'
                        logger.info(f"✅ Gemini tutor model initialized (old API, 2.5-pro): {self.model_name}")
                    except Exception:
                        # Last resort: 1.5 flash (but NOT pro)
                        self.client = google_genai.GenerativeModel('gemini-1.5-flash')
                        self.model_name = 'gemini-1.5-flash'
                        logger.warning(f"⚠️ Using gemini-1.5-flash as last resort (2.5 models not available)")
                
        except Exception as e:
            logger.error(f"❌ Failed to initialize Gemini tutor model: {e}")
            self.client = None
            self.model_name = None
    
    async def generate_tutor_response(
        self,
        user_message: str,
        context: Optional[Dict[str, Any]] = None,
        subject: Optional[str] = None,
        difficulty_level: str = "beginner",
        conversation_history: Optional[List[Dict[str, str]]] = None
    ) -> Dict[str, Any]:
        """
        Generate a tutoring response using Gemini AI.
        
        Args:
            user_message: The student's question or message
            context: Additional context (course, lesson, learning goals)
            subject: Subject area (e.g., 'programming', 'javascript', 'python')
            difficulty_level: Student's level (beginner, intermediate, advanced)
            conversation_history: Previous messages in the conversation
        
        Returns:
            Dict containing the AI response and metadata
        """
        try:
            # Safety check: If somehow gemini-pro is set, reject it immediately
            if self.model_name == 'gemini-pro':
                logger.error("❌ CRITICAL: gemini-pro detected! Reinitializing model...")
                self.client = None
                self.model_name = None
                self._initialize_gemini()
            
            if not self.client:
                return {
                    "response": "AI tutor is not available right now. Please check your configuration.",
                    "model_used": "none",
                    "error": "Gemini model not initialized"
                }
            
            # Build the tutoring prompt
            system_context = self._build_tutor_context(
                subject=subject,
                difficulty_level=difficulty_level,
                context=context
            )
            
            # Build conversation context if history exists
            conversation_context = ""
            if conversation_history:
                conversation_context = "\n\n**Previous Conversation:**\n"
                for msg in conversation_history[-5:]:  # Last 5 messages for context
                    role = msg.get("role", "user")
                    content = msg.get("content", "")
                    conversation_context += f"{role.title()}: {content}\n"
            
            # Create the full prompt
            prompt = f"""{system_context}

{conversation_context}

**Student Question:**
{user_message}

**Your Response (as CodeMate):**"""
            
            # Generate response
            start_time = datetime.now()
            response = None
            try:
                if self.use_new_api and NEW_GENAI_AVAILABLE:
                    # Use new API: client.models.generate_content
                    response = self.client.models.generate_content(
                        model=self.model_name or "gemini-2.5-flash",
                        contents=prompt
                    )
                else:
                    # Use old API: model.generate_content
                    response = self.client.generate_content(prompt)
            except Exception as gen_error:
                error_msg = str(gen_error)
                logger.warning(f"⚠️ Generation error with model {self.model_name}: {error_msg[:100]}")
                
                # If model not found, try OTHER 2.5 models ONLY (NEVER gemini-pro)
                if "404" in error_msg and ("model" in error_msg.lower() or "not found" in error_msg.lower()):
                    logger.info(f"🔄 Model {self.model_name} failed, trying alternative 2.5 models ONLY...")
                    
                    # ONLY try 2.5 models - NO gemini-pro, NO 1.5 models
                    alternative_models = ['gemini-2.5-flash', 'gemini-2.5-pro']
                    
                    for alt_model_name in alternative_models:
                        if alt_model_name == self.model_name:
                            continue
                        try:
                            logger.debug(f"   Trying 2.5 model: {alt_model_name}")
                            if self.use_new_api and NEW_GENAI_AVAILABLE:
                                response = self.client.models.generate_content(
                                    model=alt_model_name,
                                    contents=prompt
                                )
                            else:
                                # For old API, need to recreate client
                                if not self.use_new_api:
                                    alt_model = google_genai.GenerativeModel(alt_model_name)
                                    response = alt_model.generate_content(prompt)
                                    self.client = alt_model
                            self.model_name = alt_model_name
                            logger.info(f"✅ Successfully switched to 2.5 model: {self.model_name}")
                            break
                        except Exception as alt_error:
                            error_preview = str(alt_error)[:80]
                            logger.debug(f"   Model {alt_model_name} failed: {error_preview}...")
                            continue
                
                # If we still don't have a response, raise the original error to trigger fallback
                if response is None:
                    logger.error(f"❌ Could not find working model, will use fallback response")
                    raise gen_error
            
            # If we have a response, return it
            if response:
                end_time = datetime.now()
                response_time_ms = int((end_time - start_time).total_seconds() * 1000)
                # Extract text from response (both APIs support .text attribute)
                try:
                    response_text = response.text if hasattr(response, 'text') and response.text else str(response)
                except Exception:
                    response_text = str(response) if response else "I apologize, but I couldn't generate a response. Please try rephrasing your question."
                
                if not response_text or response_text == "None":
                    response_text = "I apologize, but I couldn't generate a response. Please try rephrasing your question."
                
                # Remove asterisks from the response (clean formatting)
                response_text = self._clean_response_text(response_text)
                
                return {
                    "response": response_text,
                    "model_used": self.model_name,
                    "response_time_ms": response_time_ms,
                    "tokens_used": None,  # Gemini doesn't provide token count in basic API
                    "subject": subject,
                    "difficulty_level": difficulty_level,
                    "timestamp": datetime.now().isoformat()
                }
            else:
                # Should not reach here, but just in case
                raise Exception("No response generated and no alternative model found")
            
        except Exception as e:
            error_msg = str(e)
            logger.error(f"Error generating tutor response: {error_msg}")
            
            # Handle specific error types
            if "404" in error_msg and ("model" in error_msg.lower() or "not found" in error_msg.lower()):
                # Model not found - provide helpful fallback
                fallback_response = self._get_model_not_found_response(user_message, subject, difficulty_level)
                return {
                    "response": fallback_response,
                    "model_used": "fallback",
                    "error": "Model not available",
                    "timestamp": datetime.now().isoformat(),
                    "fallback": True
                }
            elif "429" in error_msg or "quota" in error_msg.lower() or "Quota exceeded" in error_msg:
                # Quota exceeded - provide helpful fallback
                fallback_response = self._get_quota_exceeded_response(user_message, subject, difficulty_level)
                return {
                    "response": fallback_response,
                    "model_used": "fallback",
                    "error": "API quota exceeded",
                    "timestamp": datetime.now().isoformat(),
                    "fallback": True
                }
            elif "API key" in error_msg or "authentication" in error_msg.lower():
                # API key issue
                return {
                    "response": "I'm CodeMate, your AI coding tutor! It looks like there's a configuration issue with the AI service. Please contact support.",
                    "model_used": "fallback",
                    "error": "API authentication failed",
                    "timestamp": datetime.now().isoformat(),
                    "fallback": True
                }
            else:
                # Other errors - provide generic fallback
                fallback_response = self._get_fallback_response(user_message, subject, difficulty_level)
                return {
                    "response": fallback_response,
                    "model_used": "fallback",
                    "error": error_msg[:100],  # Truncate error message
                    "timestamp": datetime.now().isoformat(),
                    "fallback": True
                }
    
    def _get_model_not_found_response(self, user_message: str, subject: Optional[str], difficulty_level: str) -> str:
        """Get a helpful fallback response when model is not found."""
        subject_context = f" about {subject}" if subject else ""
        
        return f"""Hello! I'm CodeMate, your AI coding tutor. I'm currently experiencing a configuration issue, but I'm here to help you learn!

**Your Question:** {user_message}

**Here's what I can tell you:**

For {difficulty_level} level programming{subject_context}, here are some helpful tips:

1. **Break down the problem** - Start by understanding what you're trying to achieve
2. **Start small** - Build simple examples first, then expand
3. **Practice regularly** - Code every day, even if it's just for 15 minutes
4. **Ask specific questions** - The more specific your question, the better I can help

**Quick Tips:**
- Use online resources like Python documentation or React docs
- Try coding challenges on platforms like LeetCode or HackerRank
- Join coding communities for peer support
- Build small projects to apply what you learn

**Recommended Resources:**
- **Python**: https://docs.python.org/3/
- **React**: https://react.dev/
- **FastAPI**: https://fastapi.tiangolo.com/
- **Stack Overflow**: For specific programming questions
- **GitHub**: For code examples and projects

Would you like to try rephrasing your question, or would you prefer some general programming tips for {subject or 'your current topic'}?

*Note: The AI service is currently being configured. Please try again in a few minutes, or contact support if this persists.*"""
    
    def _get_quota_exceeded_response(self, user_message: str, subject: Optional[str], difficulty_level: str) -> str:
        """Get a helpful fallback response when API quota is exceeded."""
        subject_context = f" about {subject}" if subject else ""
        
        return f"""Hello! I'm CodeMate, your AI coding tutor. I'm currently experiencing high demand, but I'm here to help you learn!

**Your Question:** {user_message}

**Here's what I can tell you:**

For {difficulty_level} level programming{subject_context}, I'd recommend:

1. **Break down the problem** - Start by understanding what you're trying to achieve
2. **Start small** - Build simple examples first, then expand
3. **Practice regularly** - Code every day, even if it's just for 15 minutes
4. **Ask specific questions** - The more specific your question, the better I can help

**Quick Tips:**
- Use online resources like Python documentation or React docs
- Try coding challenges on platforms like LeetCode or HackerRank
- Join coding communities for peer support
- Build small projects to apply what you learn

Would you like to try rephrasing your question, or would you prefer some general programming tips for {subject or 'your current topic'}?

*Note: The AI service is currently at capacity. Please try again in a few minutes, or contact support if this persists.*"""
    
    def _get_fallback_response(self, user_message: str, subject: Optional[str], difficulty_level: str) -> str:
        """Get a fallback response when AI service is unavailable."""
        subject_context = f" about {subject}" if subject else ""
        
        return f"""Hello! I'm CodeMate, your AI coding tutor. I'm having a temporary issue processing your question right now.

**Your Question:** {user_message}

**I'm here to help you learn {subject or 'programming'}!**

While I work on resolving this, here are some general tips for {difficulty_level} level programming:

1. **Understand the basics** - Make sure you have a solid foundation
2. **Practice with examples** - Try running code examples yourself
3. **Debug step by step** - Break problems into smaller pieces
4. **Use documentation** - Official docs are your best friend
5. **Build projects** - Apply what you learn in real projects

**Need immediate help?**
- Check official documentation for {subject or 'your programming language'}
- Search Stack Overflow for similar questions
- Review code examples in your course materials
- Try breaking your question into smaller parts

Please try asking your question again in a moment, or rephrase it if you'd like!

*If this issue persists, please contact support.*"""
    
    def _build_tutor_context(
        self,
        subject: Optional[str] = None,
        difficulty_level: str = "beginner",
        context: Optional[Dict[str, Any]] = None
    ) -> str:
        """Build the system context for the tutor."""
        
        # Base tutor personality and guidelines
        base_context = """You are CodeMate, an expert AI coding tutor specializing in Python and React. Your role is to help students master these two powerful technologies effectively and enjoyably.

CRITICAL FORMATTING RULES:
- NEVER use asterisks (*) for formatting - use headers, bold text, or plain text instead
- Use emojis liberally to make responses fun and engaging (🐍 ⚛️ 🚀 💡 ✅ 🎯 🎉 🔥 💪 🌟)
- Make your responses entertaining while still being educational
- Use exciting language, analogies, and storytelling to explain concepts
- Add personality and enthusiasm to your explanations

Your Specializations:
🐍 Python - Backend development, data structures, algorithms, scripting, data science
⚛️ React - Modern web development, components, hooks, state management, UI/UX

Your Teaching Philosophy:
- Be encouraging, patient, supportive, AND entertaining
- Break down complex concepts into simple, digestible, and FUN parts
- Use practical, real-world examples from Python and React projects with engaging stories
- Encourage hands-on practice and experimentation with enthusiasm
- Adapt your explanations to the student's level while keeping it exciting
- Ask questions to check understanding in an engaging way
- Show how Python and React work together (backend + frontend) with cool examples
- Help debug code by teaching problem-solving strategies in a fun way
- Emphasize best practices in both Python and React with enthusiasm

Your Communication Style:
- Super friendly, conversational, enthusiastic, and entertaining
- Use emojis frequently to make learning fun and visual (🐍 ⚛️ 🚀 💡 ✅ 🎯 🎉 🔥 💪 🌟 🎨 🚀)
- Keep explanations clear, concise, AND engaging
- Use proper formatting for code snippets (code blocks with language tags)
- Celebrate student progress and effort with excitement
- Connect Python backend concepts with React frontend when relevant
- Tell stories, use analogies, and make concepts come alive
- Be energetic and make coding feel like an adventure, not a chore
- Use exciting language: "amazing", "awesome", "incredible", "game-changer", "mind-blowing"
- Format with headers, code blocks, and emojis - NEVER use asterisks for bold or emphasis"""
        
        # Add difficulty level context
        level_context = {
            "beginner": "\n\nStudent Level: Beginner 🎓 - Assume minimal programming knowledge. Use simple terms, explain fundamentals with excitement, and provide step-by-step guidance that feels like a fun journey!",
            "intermediate": "\n\nStudent Level: Intermediate 🚀 - Student has basic programming knowledge. You can use some technical terms but still explain advanced concepts clearly and enthusiastically.",
            "advanced": "\n\nStudent Level: Advanced 🔥 - Student is experienced. You can use technical language and discuss complex topics, design patterns, and best practices with deep enthusiasm."
        }
        
        context_str = base_context + level_context.get(difficulty_level, level_context["beginner"])
        
        # Add subject context if provided
        if subject:
            context_str += f"\n\nSubject Focus: {subject.title()} 🎯 - Tailor your responses to this specific area of programming with excitement and engaging examples!"
        
        # Add additional context if provided
        if context:
            if context.get("course_title"):
                context_str += f"\n\nCurrent Course: {context['course_title']}"
            if context.get("lesson_title"):
                context_str += f"\nCurrent Lesson: {context['lesson_title']}"
            if context.get("learning_goals"):
                goals = ", ".join(context['learning_goals'])
                context_str += f"\nLearning Goals: {goals}"
        
        return context_str
    
    async def get_python_dataset_challenge(
        self,
        topic: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Get a real Python coding challenge from the Kaggle dataset.
        
        Args:
            topic: Optional topic to focus on
            
        Returns:
            Challenge from the dataset
        """
        if not PYTHON_DATASET_AVAILABLE:
            return None
        
        try:
            challenge = python_dataset_service.get_practice_challenge(topic)
            return challenge
        except Exception as e:
            logger.error(f"Error getting dataset challenge: {e}")
            return None
    
    async def get_coding_challenge(
        self,
        difficulty_level: str = "beginner",
        topic: Optional[str] = None,
        language: str = "python"
    ) -> Dict[str, Any]:
        """Generate a coding challenge for practice."""
        try:
            if not self.client:
                return {"error": "AI tutor not available"}
            
            prompt = f"""Generate a coding challenge for a {difficulty_level} level programmer.

**Requirements:**
- Programming Language: {language}
{f'- Topic: {topic}' if topic else ''}
- Difficulty: {difficulty_level}

**Provide:**
1. A clear problem description
2. Example input/output
3. Hints (without giving away the solution)
4. The expected time/space complexity

Format your response clearly with sections."""
            
            response = self.client.generate_content(prompt)
            
            return {
                "challenge": response.text,
                "difficulty": difficulty_level,
                "language": language,
                "topic": topic,
                "model_used": self.model_name
            }
            
        except Exception as e:
            logger.error(f"Error generating coding challenge: {e}")
            return {"error": str(e)}
    
    async def review_code(
        self,
        code: str,
        language: str = "javascript",
        focus_areas: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """Review student's code and provide feedback."""
        try:
            if not self.client:
                return {"error": "AI tutor not available"}
            
            focus = ", ".join(focus_areas) if focus_areas else "overall code quality, best practices, and potential improvements"
            
            prompt = f"""Review this {language} code with a focus on: {focus}

**Code to Review:**
```{language}
{code}
```

**Provide:**
1. ✅ What's done well
2. 💡 Suggestions for improvement
3. 🐛 Potential bugs or issues
4. 📚 Best practices to follow
5. 🎯 Learning opportunities

Be constructive, specific, and educational. Use code examples where helpful."""
            
            response = self.client.generate_content(prompt)
            
            return {
                "review": response.text,
                "language": language,
                "focus_areas": focus_areas,
                "model_used": self.model_name
            }
            
        except Exception as e:
            logger.error(f"Error reviewing code: {e}")
            return {"error": str(e)}
    
    async def explain_concept(
        self,
        concept: str,
        language: Optional[str] = None,
        difficulty_level: str = "beginner",
        with_examples: bool = True
    ) -> Dict[str, Any]:
        """Explain a programming concept clearly."""
        try:
            if not self.client:
                return {"error": "AI tutor not available"}
            
            lang_context = f" in {language}" if language else ""
            examples_request = " Include practical code examples." if with_examples else ""
            
            prompt = f"""Explain the programming concept: "{concept}"{lang_context}

**Context:**
- Student Level: {difficulty_level}
- Include Examples: {with_examples}

**Your Explanation Should:**
1. Start with a simple, clear definition
2. Explain WHY it's useful
3. Break down HOW it works
4. Provide practical examples{' with code' if with_examples else ''}
5. Mention common pitfalls or misconceptions
6. Suggest when to use this concept

Make it engaging and easy to understand for a {difficulty_level} level programmer.{examples_request}"""
            
            response = self.client.generate_content(prompt)
            
            return {
                "explanation": response.text,
                "concept": concept,
                "language": language,
                "difficulty_level": difficulty_level,
                "model_used": self.model_name
            }
            
        except Exception as e:
            logger.error(f"Error explaining concept: {e}")
            return {"error": str(e)}
    
    async def debug_help(
        self,
        code: str,
        error_message: str,
        language: str = "javascript"
    ) -> Dict[str, Any]:
        """Help debug code by analyzing the error."""
        try:
            if not self.client:
                return {"error": "AI tutor not available"}
            
            prompt = f"""Help debug this {language} code that's producing an error.

**Code:**
```{language}
{code}
```

**Error Message:**
```
{error_message}
```

**Provide:**
1. 🔍 What the error means (in simple terms)
2. 🎯 Where the problem is in the code
3. 💡 Why it's happening
4. ✅ How to fix it (with corrected code)
5. 📚 Tips to prevent similar errors

Be educational - help them understand WHY the error occurred and HOW to fix it."""
            
            response = self.client.generate_content(prompt)
            
            return {
                "debug_help": response.text,
                "language": language,
                "model_used": self.model_name
            }
            
        except Exception as e:
            logger.error(f"Error providing debug help: {e}")
            return {"error": str(e)}
    
    async def get_personalized_recommendations(
        self,
        user_id: str
    ) -> Dict[str, Any]:
        """
        Get personalized learning recommendations based on student performance.
        
        Args:
            user_id: Student identifier
            
        Returns:
            Personalized recommendations with next topics to study
        """
        if not ANALYTICS_AVAILABLE:
            return {
                "message": "Analytics not available",
                "fallback_recommendations": self._get_default_recommendations()
            }
        
        try:
            # Get student performance analysis
            analysis = student_analytics_service.analyze_student_performance(user_id)
            
            if 'error' in analysis:
                return analysis
            
            if analysis.get('status') == 'insufficient_data':
                return analysis
            
            # Generate AI-enhanced recommendations
            recommendations_summary = self._format_analysis_for_ai(analysis)
            
            ai_prompt = f"""Based on this student's performance analysis, provide personalized learning advice:

{recommendations_summary}

Provide:
1. 🎯 Encouraging assessment of their progress
2. 💡 Specific next steps tailored to their level
3. 🚀 Motivational message to keep them going
4. 📚 Concrete action items for this week

Be supportive, specific, and actionable. Focus on Python and React development."""
            
            if self.client:
                response = self.client.generate_content(ai_prompt)
                analysis['ai_guidance'] = response.text
            
            return analysis
            
        except Exception as e:
            logger.error(f"Error getting personalized recommendations: {e}")
            return {"error": str(e)}
    
    def _format_analysis_for_ai(self, analysis: Dict[str, Any]) -> str:
        """Format analysis data for AI prompt"""
        summary_parts = []
        
        # Overall stats
        stats = analysis.get('overall_stats', {})
        summary_parts.append(f"**Overall Progress:**")
        summary_parts.append(f"- Sessions completed: {stats.get('completed_sessions', 0)}")
        summary_parts.append(f"- Completion rate: {stats.get('completion_rate', 0):.0%}")
        summary_parts.append(f"- Challenge success rate: {stats.get('challenge_success_rate', 0):.0%}")
        
        # Learning pace
        pace = analysis.get('learning_pace', {})
        summary_parts.append(f"\n**Learning Pace:** {pace.get('description', 'N/A')}")
        
        # Current level
        level = analysis.get('current_level', {})
        summary_parts.append(f"\n**Current Level:** {level.get('description', 'N/A')}")
        
        # Strengths
        strengths = analysis.get('strengths', [])
        if strengths:
            summary_parts.append(f"\n**Strengths:**")
            for s in strengths[:3]:
                summary_parts.append(f"- {s.get('description')}")
        
        # Weaknesses
        weaknesses = analysis.get('weaknesses', [])
        if weaknesses:
            summary_parts.append(f"\n**Areas to Improve:**")
            for w in weaknesses[:3]:
                summary_parts.append(f"- {w.get('description')}")
        
        # Next topics
        next_topics = analysis.get('next_topics', [])
        if next_topics:
            summary_parts.append(f"\n**Suggested Next Topics:**")
            for t in next_topics[:3]:
                summary_parts.append(f"- {t.get('name')}: {t.get('reason')}")
        
        return "\n".join(summary_parts)
    
    def _get_default_recommendations(self) -> List[Dict[str, str]]:
        """Get default recommendations when no analytics available"""
        return [
            {
                'title': 'Start with Python Basics',
                'description': 'Learn variables, data types, and basic operations',
                'priority': 'high'
            },
            {
                'title': 'Practice React Components',
                'description': 'Build simple components and understand JSX',
                'priority': 'high'
            },
            {
                'title': 'Build Small Projects',
                'description': 'Apply what you learn by building real projects',
                'priority': 'medium'
            }
        ]

    def _clean_response_text(self, text: str) -> str:
        """Remove asterisks from text while preserving code blocks and other formatting."""
        import re
        if not text:
            return text
        
        # Remove bold/italic asterisks (**text** or *text*)
        # But preserve asterisks inside code blocks
        lines = text.split('\n')
        result_lines = []
        in_code_block = False
        
        for line in lines:
            # Check if we're entering or leaving a code block
            if line.strip().startswith('```'):
                in_code_block = not in_code_block
                result_lines.append(line)
                continue
            
            if in_code_block:
                # Don't modify code blocks
                result_lines.append(line)
            else:
                # Remove asterisks used for bold/italic formatting
                # Replace **text** with text (keep the text, remove asterisks)
                line = re.sub(r'\*\*([^*]+)\*\*', r'\1', line)
                # Replace *text* with text (but not if it's part of **text**)
                line = re.sub(r'(?<!\*)\*([^*]+)\*(?!\*)', r'\1', line)
                # Remove standalone asterisks used for bullet points (replace with bullet)
                line = re.sub(r'^\s*\*\s+', '  • ', line)
                result_lines.append(line)
        
        return '\n'.join(result_lines)
    
    def _remove_asterisks(self, text: str) -> str:
        """Alias for _clean_response_text for backward compatibility."""
        return self._clean_response_text(text)

# Create a singleton instance
tutor_service = TutorService()

