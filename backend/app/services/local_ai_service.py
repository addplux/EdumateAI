"""
Local AI Service - Uses local models like Tongyi-DeepResearch-30B-A3B
"""

try:
    import torch
    from transformers import AutoTokenizer, AutoModelForCausalLM
    TORCH_AVAILABLE = True
except ImportError:
    torch = None
    AutoTokenizer = None
    AutoModelForCausalLM = None
    TORCH_AVAILABLE = False
from typing import Dict, List, Optional, Any
import time
import logging

logger = logging.getLogger(__name__)

class LocalAIService:
    """Service for running local AI models"""
    
    def __init__(self, model_name: str = "Alibaba-NLP/Tongyi-DeepResearch-30B-A3B"):
        self.model_name = model_name
        self.tokenizer = None
        self.model = None
        self.device = None
        self.is_loaded = False
        
        if not TORCH_AVAILABLE:
            logger.warning("PyTorch not available - local AI service disabled")
            return
        
        # Initialize device
        if torch.cuda.is_available():
            self.device = torch.device("cuda")
            logger.info("Using CUDA for local AI model")
        else:
            self.device = torch.device("cpu")
            logger.info("Using CPU for local AI model")
    
    def load_model(self) -> bool:
        """Load the local AI model"""
        if not TORCH_AVAILABLE:
            logger.warning("PyTorch not available - cannot load model")
            return False
            
        try:
            logger.info(f"Loading local AI model: {self.model_name}")
            
            # Load tokenizer
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
            
            # Load model with appropriate settings
            self.model = AutoModelForCausalLM.from_pretrained(
                self.model_name,
                torch_dtype=torch.float16 if self.device.type == "cuda" else torch.float32,
                device_map="auto" if self.device.type == "cuda" else None,
                low_cpu_mem_usage=True
            )
            
            # Move to device if not using device_map
            if self.device.type == "cpu":
                self.model = self.model.to(self.device)
            
            self.is_loaded = True
            logger.info("Local AI model loaded successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to load local AI model: {e}")
            self.is_loaded = False
            return False
    
    def generate_response(
        self, 
        user_message: str, 
        system_prompt: Optional[str] = None,
        max_new_tokens: int = 100,
        temperature: float = 0.7
    ) -> Dict[str, Any]:
        """Generate response using local model"""
        
        if not self.is_loaded:
            return {
                "response": "Local AI model is not loaded. Please check the model loading process.",
                "model_used": "local_model_not_loaded",
                "tokens_used": None,
                "response_time_ms": None,
                "error": "Model not loaded"
            }
        
        try:
            start_time = time.time()
            
            # Prepare messages
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": user_message})
            
            # Apply chat template
            inputs = self.tokenizer.apply_chat_template(
                messages,
                add_generation_prompt=True,
                tokenize=True,
                return_dict=True,
                return_tensors="pt"
            ).to(self.device)
            
            # Generate response
            with torch.no_grad():
                outputs = self.model.generate(
                    **inputs,
                    max_new_tokens=max_new_tokens,
                    temperature=temperature,
                    do_sample=True,
                    pad_token_id=self.tokenizer.eos_token_id
                )
            
            # Decode response
            response = self.tokenizer.decode(
                outputs[0][inputs["input_ids"].shape[-1]:],
                skip_special_tokens=True
            )
            
            response_time = int((time.time() - start_time) * 1000)
            
            return {
                "response": response.strip(),
                "model_used": f"local_{self.model_name.split('/')[-1]}",
                "tokens_used": {
                    "prompt_tokens": inputs["input_ids"].shape[-1],
                    "completion_tokens": len(outputs[0]) - inputs["input_ids"].shape[-1],
                    "total_tokens": len(outputs[0])
                },
                "response_time_ms": response_time,
                "device": str(self.device)
            }
            
        except Exception as e:
            logger.error(f"Error generating response: {e}")
            return {
                "response": f"Error generating response: {str(e)}",
                "model_used": f"local_{self.model_name.split('/')[-1]}",
                "tokens_used": None,
                "response_time_ms": None,
                "error": str(e)
            }
    
    def generate_tutor_response(
        self, 
        user_message: str, 
        context: Optional[Dict] = None,
        subject: Optional[str] = None,
        difficulty_level: str = "beginner"
    ) -> Dict[str, Any]:
        """Generate AI tutor response using local model"""
        
        # Build system prompt for tutoring
        system_prompt = self._build_tutor_system_prompt(subject, difficulty_level, context)
        
        return self.generate_response(
            user_message=user_message,
            system_prompt=system_prompt,
            max_new_tokens=200,
            temperature=0.7
        )
    
    def _build_tutor_system_prompt(
        self, 
        subject: Optional[str], 
        difficulty_level: str, 
        context: Optional[Dict]
    ) -> str:
        """Build system prompt for AI tutor"""
        
        base_prompt = f"""You are an intelligent AI tutor designed to help students learn effectively. 
        You should be encouraging, patient, and adapt your explanations to the student's level.
        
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
        
        Guidelines:
        1. Always be encouraging and supportive
        2. Break down complex concepts into simpler parts
        3. Use examples and analogies when helpful
        4. Ask clarifying questions if needed
        5. Provide step-by-step explanations for problem-solving
        6. Encourage critical thinking
        7. If you don't know something, admit it and suggest resources
        8. Keep responses concise but comprehensive
        9. Use appropriate terminology for the difficulty level
        10. End with a question or next step to keep the conversation going
        """
        
        return base_prompt
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get information about the loaded model"""
        return {
            "model_name": self.model_name,
            "is_loaded": self.is_loaded,
            "device": str(self.device),
            "cuda_available": torch.cuda.is_available(),
            "model_size": "30B parameters" if "30B" in self.model_name else "Unknown"
        }

# Global instance
local_ai_service = LocalAIService()





