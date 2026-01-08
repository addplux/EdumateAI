"""
Programming Q&A Service using Google Gemini for AI-powered programming assistance.
This service provides intelligent responses to programming questions.
"""

import os
import json
from typing import Dict, Any, Optional
import logging
from datetime import datetime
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

class ProgrammingQAService:
    """Service for handling programming Q&A using Langflow workflows."""
    
    def __init__(self):
        self.model = None
        self.client = None
        self.model_name = None
        self.api_key = None
        self.use_new_api = NEW_GENAI_AVAILABLE
        self.flow = None
        self._initialize_gemini()
        self._create_programming_flow()
    
    def _initialize_gemini(self):
        """Initialize the Gemini model using the new google-genai SDK."""
        try:
            if not google_genai:
                logger.error("❌ google-genai package not available")
                self.client = None
                self.model = None
                self.model_name = None
                return
            
            # Try environment variable first, then settings
            api_key = os.getenv("GEMINI_API_KEY") or getattr(settings, 'GEMINI_API_KEY', None)
            self.api_key = api_key
            
            # Check if API key is valid (not placeholder)
            if not api_key or api_key in ["your_gemini_api_key_here", "placeholder", ""]:
                logger.warning("⚠️ GEMINI_API_KEY not configured or is placeholder, programming QA service will use fallback responses")
                self.client = None
                self.model = None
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
                    
                    logger.info(f"✅ Gemini programming QA client initialized with model: {self.model_name} (2.5 ONLY, NO gemini-pro)")
                    
                except Exception as e:
                    logger.error(f"❌ Failed to initialize new Gemini API: {e}")
                    logger.error(f"   Error type: {type(e).__name__}")
                    logger.error(f"   Error details: {str(e)}")
                    # Don't fall back to old API here - let it fail and use fallback responses
                    self.client = None
                    self.model = None
                    self.model_name = None
            else:
                # Fallback to old API - but STILL use 2.5 models
                logger.warning("⚠️ Using old google.generativeai API (google-genai not available)")
                google_genai.configure(api_key=api_key)
                # Try 2.5 models first, fall back to 1.5 only if 2.5 doesn't work
                try:
                    logger.info("🔄 Trying gemini-2.5-flash with old API...")
                    self.model = google_genai.GenerativeModel('gemini-2.5-flash')
                    self.model_name = 'gemini-2.5-flash'
                    logger.info(f"✅ Gemini programming QA model initialized (old API, 2.5): {self.model_name}")
                except Exception as e1:
                    logger.warning(f"⚠️ gemini-2.5-flash failed: {e1}")
                    try:
                        logger.info("🔄 Trying gemini-2.5-pro with old API...")
                        self.model = google_genai.GenerativeModel('gemini-2.5-pro')
                        self.model_name = 'gemini-2.5-pro'
                        logger.info(f"✅ Gemini programming QA model initialized (old API, 2.5-pro): {self.model_name}")
                    except Exception as e2:
                        logger.warning(f"⚠️ gemini-2.5-pro failed: {e2}")
                        # Last resort: 1.5 flash (but NOT pro)
                        try:
                            self.model = google_genai.GenerativeModel('gemini-1.5-flash')
                            self.model_name = 'gemini-1.5-flash'
                            logger.warning(f"⚠️ Using gemini-1.5-flash as last resort (2.5 models not available)")
                        except Exception as e3:
                            logger.error(f"❌ All models failed: {e3}")
                            self.model = None
                            self.model_name = None
                
        except Exception as e:
            logger.error(f"❌ Failed to initialize Gemini model: {e}")
            self.client = None
            self.model = None
            self.model_name = None
    
    def _create_programming_flow(self):
        """Create a programming Q&A flow configuration."""
        # This is a simplified flow configuration for programming Q&A
        self.flow_config = {
            "nodes": [
                {
                    "id": "input_node",
                    "type": "TextInput",
                    "data": {
                        "label": "Programming Question",
                        "value": ""
                    }
                },
                {
                    "id": "system_prompt",
                    "type": "TextInput", 
                    "data": {
                        "label": "System Prompt",
                        "value": """You are an expert programming tutor and code reviewer. 
                        You help students understand programming concepts, debug code, 
                        explain algorithms, and provide best practices. 
                        
                        When answering:
                        1. Be clear and educational
                        2. Provide code examples when relevant
                        3. Explain the reasoning behind solutions
                        4. Suggest improvements or alternatives
                        5. Ask clarifying questions if needed
                        
                        Focus on helping the student learn, not just giving answers."""
                    }
                },
                {
                    "id": "llm_node",
                    "type": "ChatOpenAI",
                    "data": {
                        "model_name": "gpt-3.5-turbo",
                        "temperature": 0.7,
                        "max_tokens": 1000
                    }
                },
                {
                    "id": "output_node",
                    "type": "TextOutput",
                    "data": {
                        "label": "Programming Answer"
                    }
                }
            ],
            "edges": [
                {"source": "input_node", "target": "llm_node"},
                {"source": "system_prompt", "target": "llm_node"},
                {"source": "llm_node", "target": "output_node"}
            ]
        }
    
    async def ask_programming_question(self, question: str, context: Optional[str] = None) -> Dict[str, Any]:
        """
        Process a programming question and return an AI-generated response.
        
        Args:
            question: The programming question from the user
            context: Optional context about the user's current code or situation
            
        Returns:
            Dictionary containing the response and metadata
        """
        try:
            # Safety check: If somehow gemini-pro is set, reject it immediately
            if self.model_name == 'gemini-pro':
                logger.error("❌ CRITICAL: gemini-pro detected! Reinitializing model...")
                self.client = None
                self.model = None
                self.model_name = None
                self._initialize_gemini()
            
            # Check if client (new API) or model (old API) is available
            if not self.client and not self.model:
                # Provide helpful fallback when model is not available
                return {
                    "response": self._get_fallback_programming_response(question, context),
                    "question": question,
                    "context": context,
                    "model": "fallback",
                    "timestamp": datetime.now().isoformat(),
                    "fallback": True
                }
            
            # Prepare the system prompt with programming context
            system_prompt = f"""You are an expert programming tutor specializing in Python and React.
            You help students build full-stack applications using Python backends and React frontends.
            
            CRITICAL FORMATTING RULES:
            - NEVER use asterisks (*) for formatting - use headers, bold text, or plain text instead
            - Use emojis liberally to make responses fun and engaging (🐍 ⚛️ 🚀 💡 ✅ 🎯 🎉 🔥 💪 🌟)
            - Make your responses entertaining while still being educational
            - Use exciting language, analogies, and storytelling to explain concepts
            - Add personality and enthusiasm to your explanations
            
            Your Specializations:
            🐍 Python - FastAPI, Flask, Django, data structures, algorithms, scripting
            ⚛️ React - Components, hooks, state management, React Native, modern patterns
            
            When answering:
            1. Be clear, educational, AND entertaining
            2. Provide code examples in Python or React/JavaScript when relevant with enthusiasm
            3. Explain the reasoning behind solutions in an engaging way
            4. Show best practices for Python and React development with excitement
            5. Connect backend (Python) and frontend (React) concepts when applicable with cool examples
            6. Ask clarifying questions if needed in a friendly, engaging way
            7. Use stories, analogies, and exciting language to make concepts memorable
            8. Celebrate learning moments and make coding feel like an adventure
            
            Focus on helping the student learn Python and React in a fun, engaging way that makes them excited to code!
            
            {f"Context: {context}" if context else ""}
            
            User Question: {question}"""
            
            # Get response from Gemini
            response = None
            try:
                if self.use_new_api and NEW_GENAI_AVAILABLE and self.client:
                    # Use new API: client.models.generate_content
                    response = self.client.models.generate_content(
                        model=self.model_name or "gemini-2.5-flash",
                        contents=system_prompt
                    )
                else:
                    # Use old API: model.generate_content
                    response = self.model.generate_content(system_prompt)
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
                            if self.use_new_api and NEW_GENAI_AVAILABLE and self.client:
                                response = self.client.models.generate_content(
                                    model=alt_model_name,
                                    contents=system_prompt
                                )
                            else:
                                if not self.use_new_api:
                                    alt_model = google_genai.GenerativeModel(alt_model_name)
                                    response = alt_model.generate_content(system_prompt)
                                    self.model = alt_model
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
            
            # Extract the response text
            if response:
                try:
                    response_text = response.text if hasattr(response, 'text') and response.text else str(response)
                except Exception:
                    response_text = str(response) if response else "No response generated"
                
                if not response_text or response_text == "None":
                    response_text = "No response generated"
                
                # Remove asterisks from the response (clean formatting)
                response_text = self._clean_response_text(response_text)
                
                return {
                    "response": response_text,
                    "question": question,
                    "context": context,
                    "model": self.model_name,
                    "timestamp": datetime.now().isoformat()
                }
            
        except Exception as e:
            error_msg = str(e)
            logger.error(f"Error processing programming question: {error_msg}")
            
            # Handle specific error types
            if "404" in error_msg and ("model" in error_msg.lower() or "not found" in error_msg.lower()):
                # Model not found
                return {
                    "response": self._get_fallback_programming_response(question, context),
                    "question": question,
                    "context": context,
                    "model": "fallback",
                    "timestamp": datetime.now().isoformat(),
                    "error": "Model not available",
                    "fallback": True
                }
            elif "429" in error_msg or "quota" in error_msg.lower() or "Quota exceeded" in error_msg:
                # Quota exceeded
                return {
                    "response": self._get_quota_exceeded_programming_response(question, context),
                    "question": question,
                    "context": context,
                    "model": "fallback",
                    "timestamp": datetime.now().isoformat(),
                    "error": "API quota exceeded",
                    "fallback": True
                }
            elif "API key" in error_msg or "authentication" in error_msg.lower():
                # API key issue
                return {
                    "response": "I'm sorry, there's a configuration issue with the AI service. Please contact support.",
                    "question": question,
                    "context": context,
                    "model": "fallback",
                    "timestamp": datetime.now().isoformat(),
                    "error": "API authentication failed",
                    "fallback": True
                }
            else:
                # Other errors
                return {
                    "response": self._get_fallback_programming_response(question, context),
                    "question": question,
                    "context": context,
                    "model": "fallback",
                    "timestamp": datetime.now().isoformat(),
                    "error": error_msg[:100],
                    "fallback": True
                }
    
    def _get_fallback_programming_response(self, question: str, context: Optional[str]) -> str:
        """Get a fallback response when AI service is unavailable."""
        context_text = f"\n\n**Context:** {context}" if context else ""
        
        return f"""Hello! I'm here to help with your programming question.

**Your Question:** {question}{context_text}

**I'm currently experiencing a temporary issue, but here's how I can help:**

1. **Check Documentation** - Official docs are your best resource:
   - Python: https://docs.python.org/3/
   - React: https://react.dev/
   - FastAPI: https://fastapi.tiangolo.com/

2. **Search Stack Overflow** - Many questions have been answered there

3. **Break Down the Problem** - Try to identify:
   - What are you trying to achieve?
   - What have you tried so far?
   - What error messages are you seeing?

4. **Try Simple Examples** - Start with basic code and build up

5. **Use Online Resources**:
   - Python: Real Python, Python.org tutorials
   - React: React documentation, React tutorials
   - Full-stack: MDN Web Docs, FreeCodeCamp

**Quick Tips:**
- Read error messages carefully - they often tell you what's wrong
- Use print statements or console.log to debug
- Test code in small chunks
- Use version control (Git) to track changes

Please try asking your question again in a moment, or try rephrasing it!

*If this issue persists, please contact support.*"""
    
    def _get_quota_exceeded_programming_response(self, question: str, context: Optional[str]) -> str:
        """Get a response when API quota is exceeded."""
        context_text = f"\n\n**Context:** {context}" if context else ""
        
        return f"""Hello! I'm here to help with your programming question.

**Your Question:** {question}{context_text}

**I'm currently experiencing high demand, but here's what I can tell you:**

**For Programming Questions:**

1. **Understand the Problem** - Break it down into smaller parts
2. **Check Syntax** - Make sure your code syntax is correct
3. **Test Incrementally** - Test each part of your code separately
4. **Read Error Messages** - They often point to the exact issue
5. **Use Debugging Tools** - Print statements, debuggers, browser dev tools

**Recommended Resources:**
- **Python**: Official Python docs, Real Python, Python Tutor
- **React**: React docs, React.dev, React tutorials
- **General**: Stack Overflow, GitHub, MDN Web Docs

**Quick Debugging Steps:**
1. Check for typos and syntax errors
2. Verify your imports are correct
3. Test with simple examples first
4. Check variable names and scope
5. Review data types and structures

**Try This:**
- Rephrase your question to be more specific
- Include error messages if you're getting errors
- Show what you've tried so far
- Specify which language/framework you're using

Please try again in a few minutes, or contact support if you need immediate assistance!

*Note: The AI service is currently at capacity. Please try again shortly.*"""
    
    async def get_programming_suggestions(self, code_snippet: str, language: str = "python") -> Dict[str, Any]:
        """
        Get programming suggestions for a code snippet.
        
        Args:
            code_snippet: The code to analyze
            language: Programming language of the code
            
        Returns:
            Dictionary containing suggestions and improvements
        """
        try:
            # Safety check: If somehow gemini-pro is set, reject it immediately
            if self.model_name == 'gemini-pro':
                logger.error("❌ CRITICAL: gemini-pro detected! Reinitializing model...")
                self.client = None
                self.model = None
                self.model_name = None
                self._initialize_gemini()
            
            # Check if client (new API) or model (old API) is available
            if not self.client and not self.model:
                return {
                    "response": self._get_fallback_code_review_response(code_snippet, language),
                    "code_snippet": code_snippet,
                    "language": language,
                    "model": "fallback",
                    "timestamp": datetime.now().isoformat(),
                    "fallback": True
                }
            
            prompt = f"""You are an expert code reviewer specializing in Python and React.
            
CRITICAL FORMATTING RULES:
- NEVER use asterisks (*) for formatting - use headers, bold text, or plain text instead
- Use emojis liberally to make responses fun and engaging (🐍 ⚛️ 🚀 💡 ✅ 🎯 🎉 🔥 💪 🌟)
- Make your responses entertaining while still being educational
- Use exciting language and enthusiasm in your feedback

Code to Review ({language}):
```{language}
{code_snippet}
```

Please provide a comprehensive code review with:
1. ✅ What's done well (celebrate the good parts!)
2. 💡 Potential improvements (suggest exciting enhancements)
3. 🎯 Best practices (Python/React specific) with enthusiasm
4. 🐛 Any bugs or issues (help fix them in a friendly way)
5. ⚡ Performance optimization tips (make it faster and better!)
6. 🔒 Security considerations (if applicable) - keep it safe!
7. 🌐 How this connects to full-stack development (if relevant) - show the big picture!

Focus on Python backend or React frontend best practices based on the language.
Be specific, educational, AND entertaining in your feedback. Make code review fun!"""
            
            response = None
            try:
                if self.use_new_api and NEW_GENAI_AVAILABLE and self.client:
                    # Use new API: client.models.generate_content
                    response = self.client.models.generate_content(
                        model=self.model_name or "gemini-2.5-flash",
                        contents=prompt
                    )
                else:
                    # Use old API: model.generate_content
                    response = self.model.generate_content(prompt)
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
                            if self.use_new_api and NEW_GENAI_AVAILABLE and self.client:
                                response = self.client.models.generate_content(
                                    model=alt_model_name,
                                    contents=prompt
                                )
                            else:
                                if not self.use_new_api:
                                    alt_model = google_genai.GenerativeModel(alt_model_name)
                                    response = alt_model.generate_content(prompt)
                                    self.model = alt_model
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
            
            if response:
                try:
                    response_text = response.text if hasattr(response, 'text') and response.text else str(response)
                except Exception:
                    response_text = str(response) if response else "No response generated"
                
                if not response_text or response_text == "None":
                    response_text = "No response generated"
                
                # Remove asterisks from the response (clean formatting)
                response_text = self._clean_response_text(response_text)
                
                return {
                    "response": response_text,
                    "code_snippet": code_snippet,
                    "language": language,
                    "model": self.model_name,
                    "timestamp": datetime.now().isoformat()
                }
            
        except Exception as e:
            error_msg = str(e)
            logger.error(f"Error getting programming suggestions: {error_msg}")
            
            # Handle specific error types
            if "404" in error_msg and ("model" in error_msg.lower() or "not found" in error_msg.lower()):
                # Model not found
                return {
                    "response": self._get_fallback_code_review_response(code_snippet, language),
                    "code_snippet": code_snippet,
                    "language": language,
                    "model": "fallback",
                    "timestamp": datetime.now().isoformat(),
                    "error": "Model not available",
                    "fallback": True
                }
            elif "429" in error_msg or "quota" in error_msg.lower():
                # Quota exceeded
                return {
                    "response": self._get_fallback_code_review_response(code_snippet, language, quota_exceeded=True),
                    "code_snippet": code_snippet,
                    "language": language,
                    "model": "fallback",
                    "timestamp": datetime.now().isoformat(),
                    "error": "API quota exceeded",
                    "fallback": True
                }
            else:
                return {
                    "response": self._get_fallback_code_review_response(code_snippet, language),
                    "code_snippet": code_snippet,
                    "language": language,
                    "model": "fallback",
                    "timestamp": datetime.now().isoformat(),
                    "error": error_msg[:100],
                    "fallback": True
                }
    
    def _get_fallback_code_review_response(self, code_snippet: str, language: str, quota_exceeded: bool = False) -> str:
        """Get a fallback response for code review."""
        quota_note = "\n\n*Note: The AI service is currently at capacity. Please try again in a few minutes.*" if quota_exceeded else ""
        
        return f"""**Code Review for {language} Code**

**Your Code:**
```{language}
{code_snippet}
```

**General Code Review Checklist:**

1. **✅ Code Structure**
   - Is the code well-organized?
   - Are functions/classes doing one thing?
   - Is the code readable and maintainable?

2. **💡 Best Practices**
   - {'Python: Follow PEP 8 style guide, use type hints, handle exceptions' if 'python' in language.lower() else 'React: Use functional components, proper hooks, clean JSX'}
   - Use meaningful variable names
   - Add comments where necessary
   - Follow DRY (Don't Repeat Yourself) principle

3. **🐛 Common Issues to Check**
   - Syntax errors
   - Logic errors
   - Off-by-one errors
   - Null/undefined handling
   - Error handling

4. **⚡ Performance**
   - Avoid unnecessary computations
   - Use efficient data structures
   - Consider caching if applicable
   - Optimize loops and iterations

5. **🔒 Security**
   - Validate user input
   - Avoid SQL injection (if using databases)
   - Sanitize data
   - Use secure authentication

6. **📚 Resources**
   - {'Python: PEP 8, Python docs, Real Python' if 'python' in language.lower() else 'React: React docs, React best practices'}
   - Code review tools: ESLint, Pylint, Black
   - Testing: Write unit tests
   - Version control: Use Git properly

**Quick Tips:**
- Run your code and test it thoroughly
- Check for edge cases
- Review error handling
- Ensure code follows style guidelines
- Consider refactoring for clarity

{quota_note}

*For detailed code review, please try again in a few minutes or contact support.*"""
    
    async def explain_concept(self, concept: str, language: str = "python") -> Dict[str, Any]:
        """
        Explain a programming concept with examples.
        
        Args:
            concept: The programming concept to explain
            language: Programming language context
            
        Returns:
            Dictionary containing the explanation
        """
        try:
            # Safety check: If somehow gemini-pro is set, reject it immediately
            if self.model_name == 'gemini-pro':
                logger.error("❌ CRITICAL: gemini-pro detected! Reinitializing model...")
                self.client = None
                self.model = None
                self.model_name = None
                self._initialize_gemini()
            
            # Check if client (new API) or model (old API) is available
            if not self.client and not self.model:
                return {
                    "response": self._get_fallback_concept_explanation(concept, language),
                    "concept": concept,
                    "language": language,
                    "model": "fallback",
                    "timestamp": datetime.now().isoformat(),
                    "fallback": True
                }
            
            prompt = f"""You are an expert programming tutor specializing in Python and React.
            Explain the concept of '{concept}' in {language} programming.
            
            CRITICAL FORMATTING RULES:
            - NEVER use asterisks (*) for formatting - use headers, bold text, or plain text instead
            - Use emojis liberally to make responses fun and engaging (🐍 ⚛️ 🚀 💡 ✅ 🎯 🎉 🔥 💪 🌟)
            - Make your responses entertaining while still being educational
            - Use exciting language, analogies, and storytelling to explain concepts
            - Add personality and enthusiasm to your explanations
            
            Please include:
            1. 📚 Clear definition and explanation (make it exciting!)
            2. 💻 Practical code examples with comments ({'Python' if 'python' in language.lower() else 'React/JavaScript'}) - make them engaging!
            3. 🎯 When and why to use it in real applications (show the awesome use cases!)
            4. ⚠️ Common mistakes to avoid (help them learn from others' experiences)
            5. 🔗 Related concepts in {'Python backend development' if 'python' in language.lower() else 'React frontend development'} (connect the dots!)
            6. 🌉 How it connects to full-stack development (Python + React) - show the big picture!
            7. 🎓 Practice exercises or mini-challenges (make learning fun!)
            
            Focus on practical examples relevant to building modern web applications with Python backends and React frontends.
            Make it educational, easy to understand, AND super entertaining! Use stories, analogies, and exciting language to make concepts memorable."""
            
            response = None
            try:
                if self.use_new_api and NEW_GENAI_AVAILABLE and self.client:
                    # Use new API: client.models.generate_content
                    response = self.client.models.generate_content(
                        model=self.model_name or "gemini-2.5-flash",
                        contents=prompt
                    )
                else:
                    # Use old API: model.generate_content
                    response = self.model.generate_content(prompt)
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
                            if self.use_new_api and NEW_GENAI_AVAILABLE and self.client:
                                response = self.client.models.generate_content(
                                    model=alt_model_name,
                                    contents=prompt
                                )
                            else:
                                if not self.use_new_api:
                                    alt_model = google_genai.GenerativeModel(alt_model_name)
                                    response = alt_model.generate_content(prompt)
                                    self.model = alt_model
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
            
            if response:
                try:
                    response_text = response.text if hasattr(response, 'text') and response.text else str(response)
                except Exception:
                    response_text = str(response) if response else "No response generated"
                
                if not response_text or response_text == "None":
                    response_text = "No response generated"
                
                # Remove asterisks from the response (clean formatting)
                response_text = self._clean_response_text(response_text)
                
                return {
                    "response": response_text,
                    "concept": concept,
                    "language": language,
                    "model": self.model_name,
                    "timestamp": datetime.now().isoformat()
                }
            
        except Exception as e:
            error_msg = str(e)
            logger.error(f"Error explaining concept: {error_msg}")
            
            # Handle specific error types
            if "404" in error_msg and ("model" in error_msg.lower() or "not found" in error_msg.lower()):
                # Model not found
                return {
                    "response": self._get_fallback_concept_explanation(concept, language),
                    "concept": concept,
                    "language": language,
                    "model": "fallback",
                    "timestamp": datetime.now().isoformat(),
                    "error": "Model not available",
                    "fallback": True
                }
            elif "429" in error_msg or "quota" in error_msg.lower():
                # Quota exceeded
                return {
                    "response": self._get_fallback_concept_explanation(concept, language, quota_exceeded=True),
                    "concept": concept,
                    "language": language,
                    "model": "fallback",
                    "timestamp": datetime.now().isoformat(),
                    "error": "API quota exceeded",
                    "fallback": True
                }
            else:
                return {
                    "response": self._get_fallback_concept_explanation(concept, language),
                    "concept": concept,
                    "language": language,
                    "model": "fallback",
                    "timestamp": datetime.now().isoformat(),
                    "error": error_msg[:100],
                    "fallback": True
                }
    
    def _get_fallback_concept_explanation(self, concept: str, language: str, quota_exceeded: bool = False) -> str:
        """Get a fallback explanation for a programming concept."""
        quota_note = "\n\n*Note: The AI service is currently at capacity. Please try again in a few minutes.*" if quota_exceeded else ""
        lang_name = "Python" if "python" in language.lower() else "React/JavaScript"
        
        return f"""**Explanation of '{concept}' in {lang_name}**

**What is {concept}?**
{concept} is a programming concept in {lang_name}. While I'm experiencing a temporary issue providing a detailed explanation, here's how you can learn about it:

**Resources to Learn About {concept}:**

1. **Official Documentation**
   - {'Python: https://docs.python.org/3/' if 'python' in language.lower() else 'React: https://react.dev/'}
   - Search for "{concept}" in the documentation

2. **Online Tutorials**
   - {'Real Python, Python.org tutorials' if 'python' in language.lower() else 'React documentation, React tutorials'}
   - MDN Web Docs for web development concepts
   - FreeCodeCamp for comprehensive tutorials

3. **Practice**
   - Try implementing {concept} in a small project
   - Start with simple examples
   - Build up to more complex uses

4. **Community Resources**
   - Stack Overflow - Search for questions about {concept}
   - GitHub - Look for code examples
   - Reddit - r/learnpython or r/reactjs communities

**Quick Tips:**
- Read the official documentation
- Try coding examples yourself
- Experiment with different use cases
- Ask specific questions in programming communities
- Break down the concept into smaller parts

{quota_note}

*For a detailed explanation, please try again in a few minutes or check the resources above.*"""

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

# Global instance
programming_qa_service = ProgrammingQAService()
