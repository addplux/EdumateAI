"""
BERT Semantic Similarity Service
Uses BERT models for semantic text similarity, question matching, and content search
"""

import logging
from typing import Dict, List, Optional, Any, Tuple
import numpy as np

logger = logging.getLogger(__name__)

# Try to import sklearn for cosine similarity, fallback to manual calculation
try:
    from sklearn.metrics.pairwise import cosine_similarity
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False
    # Manual cosine similarity implementation
    def cosine_similarity(a, b):
        """Manual cosine similarity calculation"""
        a = np.array(a).flatten()
        b = np.array(b).flatten()
        dot_product = np.dot(a, b)
        norm_a = np.linalg.norm(a)
        norm_b = np.linalg.norm(b)
        if norm_a == 0 or norm_b == 0:
            return 0.0
        return dot_product / (norm_a * norm_b)

# Try to import sentence-transformers (recommended for semantic similarity)
try:
    from sentence_transformers import SentenceTransformer
    import torch
    SENTENCE_TRANSFORMERS_AVAILABLE = True
    TORCH_AVAILABLE = True
except ImportError:
    SENTENCE_TRANSFORMERS_AVAILABLE = False
    SentenceTransformer = None
    # Fallback to transformers if sentence-transformers not available
    try:
        from transformers import AutoTokenizer, AutoModel
        import torch
        TORCH_AVAILABLE = True
        AutoTokenizer = AutoTokenizer
        AutoModel = AutoModel
    except ImportError:
        TORCH_AVAILABLE = False
        AutoTokenizer = None
        AutoModel = None
        torch = None


class BERTSimilarityService:
    """
    BERT-based semantic similarity service
    Uses BERT embeddings to calculate semantic similarity between texts
    """
    
    def __init__(self, model_name: str = None):
        """
        Initialize BERT similarity service
        
        Args:
            model_name: HuggingFace model name for sentence embeddings
                       Using sentence-transformers for better semantic similarity
                       Default: "sentence-transformers/all-MiniLM-L6-v2"
        """
        # Get model name from config or use default
        if model_name is None:
            try:
                from app.core.config import settings
                self.model_name = getattr(settings, 'BERT_MODEL', "sentence-transformers/all-MiniLM-L6-v2")
                self.enabled = getattr(settings, 'ENABLE_BERT', True)
            except Exception:
                self.model_name = "sentence-transformers/all-MiniLM-L6-v2"
                self.enabled = True
        else:
            self.model_name = model_name
            self.enabled = True
        
        self.model = None
        self.device = None
        self.is_loaded = False
        
        if not self.enabled:
            logger.info("BERT service disabled in configuration")
            return
        
        if not SENTENCE_TRANSFORMERS_AVAILABLE and not TORCH_AVAILABLE:
            logger.warning("sentence-transformers/PyTorch not available - BERT service disabled")
            return
        
        # Initialize device
        if torch and torch.cuda.is_available():
            self.device = torch.device("cuda")
            logger.info("Using CUDA for BERT model")
        elif torch:
            self.device = torch.device("cpu")
            logger.info("Using CPU for BERT model")
        
        # Don't load model at init (lazy loading - only when needed)
        # Model will load on first use to avoid slowing down startup
    
    def _load_model(self) -> bool:
        """Load BERT model (sentence-transformers or transformers)"""
        if not self.enabled:
            return False
        
        if SENTENCE_TRANSFORMERS_AVAILABLE:
            # Use sentence-transformers (recommended - optimized for similarity)
            try:
                logger.info(f"Loading BERT model (sentence-transformers): {self.model_name}")
                self.model = SentenceTransformer(self.model_name, device=str(self.device) if self.device else 'cpu')
                self.is_loaded = True
                logger.info("BERT model loaded successfully (sentence-transformers)")
                return True
            except Exception as e:
                logger.error(f"Error loading sentence-transformers model: {e}")
                self.is_loaded = False
                return False
        elif TORCH_AVAILABLE:
            # Fallback to transformers (raw BERT)
            try:
                logger.info(f"Loading BERT model (transformers): {self.model_name}")
                from transformers import AutoTokenizer, AutoModel
                self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
                self.model = AutoModel.from_pretrained(self.model_name)
                
                if self.device:
                    self.model.to(self.device)
                
                self.model.eval()
                self.is_loaded = True
                logger.info("BERT model loaded successfully (transformers)")
                return True
            except Exception as e:
                logger.error(f"Error loading transformers model: {e}")
                self.is_loaded = False
                return False
        else:
            logger.warning("No BERT library available")
            return False
    
    def get_embedding(self, text: str) -> Optional[np.ndarray]:
        """
        Get BERT embedding for a text
        
        Args:
            text: Input text to encode
            
        Returns:
            Embedding vector as numpy array, or None if model not loaded
        """
        # Lazy load model if not loaded yet
        if not self.is_loaded:
            if not self.enabled:
                return None
            if not self._load_model():
                return None
        
        if not self.is_loaded or not self.model:
            return None
        
        try:
            if SENTENCE_TRANSFORMERS_AVAILABLE and isinstance(self.model, SentenceTransformer):
                # Use sentence-transformers (simpler and faster)
                embedding = self.model.encode(text, convert_to_numpy=True)
                return embedding
            else:
                # Use raw transformers (fallback)
                if not hasattr(self, 'tokenizer') or not self.tokenizer:
                    return None
                
                # Tokenize text
                inputs = self.tokenizer(
                    text,
                    padding=True,
                    truncation=True,
                    max_length=512,
                    return_tensors="pt"
                )
                
                # Move inputs to device
                if self.device:
                    inputs = {k: v.to(self.device) for k, v in inputs.items()}
                
                # Get embeddings
                with torch.no_grad():
                    outputs = self.model(**inputs)
                    # Use mean pooling of last hidden state
                    embeddings = outputs.last_hidden_state.mean(dim=1).squeeze()
                
                # Convert to numpy
                if self.device and self.device.type == "cuda":
                    embeddings = embeddings.cpu().numpy()
                else:
                    embeddings = embeddings.numpy()
                
                return embeddings
            
        except Exception as e:
            logger.error(f"Error getting BERT embedding: {e}")
            return None
    
    def calculate_similarity(self, text1: str, text2: str) -> float:
        """
        Calculate semantic similarity between two texts
        
        Args:
            text1: First text
            text2: Second text
            
        Returns:
            Similarity score (0-1), where 1 is most similar
        """
        if not self.is_loaded:
            return 0.0
        
        try:
            # Get embeddings
            emb1 = self.get_embedding(text1)
            emb2 = self.get_embedding(text2)
            
            if emb1 is None or emb2 is None:
                return 0.0
            
            # Calculate cosine similarity
            if SKLEARN_AVAILABLE:
                emb1_reshaped = emb1.reshape(1, -1)
                emb2_reshaped = emb2.reshape(1, -1)
                similarity = cosine_similarity(emb1_reshaped, emb2_reshaped)[0][0]
            else:
                # Manual cosine similarity
                similarity = cosine_similarity(emb1, emb2)
            
            # Normalize to 0-1 range (cosine similarity is already -1 to 1, but typically 0 to 1)
            similarity = max(0.0, min(1.0, float(similarity)))
            
            return similarity
            
        except Exception as e:
            logger.error(f"Error calculating similarity: {e}")
            return 0.0
    
    def find_most_similar(
        self,
        query: str,
        texts: List[str],
        top_k: int = 5,
        threshold: float = 0.3
    ) -> List[Tuple[str, float, int]]:
        """
        Find most similar texts to a query
        
        Args:
            query: Query text
            texts: List of texts to search
            top_k: Number of top results to return
            threshold: Minimum similarity threshold
            
        Returns:
            List of (text, similarity_score, index) tuples, sorted by similarity
        """
        if not self.is_loaded:
            return []
        
        try:
            # Get query embedding
            query_emb = self.get_embedding(query)
            if query_emb is None:
                return []
            
            query_emb_reshaped = query_emb.reshape(1, -1)
            
            # Calculate similarities
            similarities = []
            for idx, text in enumerate(texts):
                text_emb = self.get_embedding(text)
                if text_emb is None:
                    continue
                
                text_emb_reshaped = text_emb.reshape(1, -1)
                
                if SKLEARN_AVAILABLE:
                    similarity = cosine_similarity(query_emb_reshaped, text_emb_reshaped)[0][0]
                else:
                    similarity = cosine_similarity(query_emb, text_emb)
                
                similarity = max(0.0, min(1.0, float(similarity)))
                
                if similarity >= threshold:
                    similarities.append((text, similarity, idx))
            
            # Sort by similarity (descending)
            similarities.sort(key=lambda x: x[1], reverse=True)
            
            return similarities[:top_k]
            
        except Exception as e:
            logger.error(f"Error finding similar texts: {e}")
            return []
    
    def batch_calculate_similarities(
        self,
        query: str,
        texts: List[str]
    ) -> List[float]:
        """
        Calculate similarities between query and multiple texts (batch processing)
        
        Args:
            query: Query text
            texts: List of texts to compare
            
        Returns:
            List of similarity scores
        """
        if not self.is_loaded:
            return [0.0] * len(texts)
        
        try:
            # Get query embedding
            query_emb = self.get_embedding(query)
            if query_emb is None:
                return [0.0] * len(texts)
            
            query_emb_reshaped = query_emb.reshape(1, -1)
            
            # Calculate similarities
            similarities = []
            for text in texts:
                text_emb = self.get_embedding(text)
                if text_emb is None:
                    similarities.append(0.0)
                    continue
                
                text_emb_reshaped = text_emb.reshape(1, -1)
                
                if SKLEARN_AVAILABLE:
                    similarity = cosine_similarity(query_emb_reshaped, text_emb_reshaped)[0][0]
                else:
                    similarity = cosine_similarity(query_emb, text_emb)
                
                similarity = max(0.0, min(1.0, float(similarity)))
                similarities.append(similarity)
            
            return similarities
            
        except Exception as e:
            logger.error(f"Error in batch similarity calculation: {e}")
            return [0.0] * len(texts)
    
    def calculate_mistake_similarity(
        self,
        mistake_texts: List[str],
        course_keywords: str
    ) -> float:
        """
        Calculate similarity between user mistakes and course content.
        Used to recommend content that addresses specific mistakes.
        
        Args:
            mistake_texts: List of text descriptions of user mistakes
            course_keywords: Course description or keywords
            
        Returns:
            Similarity score (0-1)
        """
        if not self.is_loaded or not mistake_texts:
            return 0.0
            
        try:
            # Calculate similarity for each mistake
            max_similarity = 0.0
            
            # Batch calculate if possible for efficiency
            course_emb = self.get_embedding(course_keywords)
            if course_emb is None:
                return 0.0
                
            for mistake in mistake_texts:
                mistake_emb = self.get_embedding(mistake)
                if mistake_emb is None:
                    continue
                    
                if SKLEARN_AVAILABLE:
                    sim = cosine_similarity(mistake_emb.reshape(1, -1), course_emb.reshape(1, -1))[0][0]
                else:
                    sim = cosine_similarity(mistake_emb, course_emb)
                    
                max_similarity = max(max_similarity, float(sim))
                
            return max_similarity
            
        except Exception as e:
            logger.error(f"Error calculating mistake similarity: {e}")
            return 0.0

    def enhance_content_similarity(
        self,
        user_profile_text: str,
        course_description: str,
        course_tags: List[str] = None
    ) -> float:
        """
        Calculate enhanced semantic similarity for content filtering
        
        Args:
            user_profile_text: User interests/preferences as text
            course_description: Course description
            course_tags: List of course tags
            
        Returns:
            Enhanced similarity score (0-1)
        """
        if not self.is_loaded:
            return 0.0
        
        try:
            # Combine course tags with description
            course_text = course_description
            if course_tags:
                course_text += " " + " ".join(course_tags)
            
            # Calculate semantic similarity
            similarity = self.calculate_similarity(user_profile_text, course_text)
            
            return similarity
            
        except Exception as e:
            logger.error(f"Error enhancing content similarity: {e}")
            return 0.0
    
    def match_questions(
        self,
        user_question: str,
        existing_questions: List[str],
        top_k: int = 3,
        threshold: float = 0.6
    ) -> List[Tuple[str, float, int]]:
        """
        Match user question to existing questions using semantic similarity
        
        Args:
            user_question: User's question
            existing_questions: List of existing questions
            top_k: Number of top matches to return
            threshold: Minimum similarity threshold
            
        Returns:
            List of (question, similarity_score, index) tuples
        """
        return self.find_most_similar(user_question, existing_questions, top_k, threshold)
    
    def semantic_search(
        self,
        query: str,
        documents: List[Dict[str, Any]],
        text_field: str = "description",
        top_k: int = 5,
        threshold: float = 0.3
    ) -> List[Tuple[Dict[str, Any], float]]:
        """
        Perform semantic search on documents
        
        Args:
            query: Search query
            documents: List of document dictionaries
            text_field: Field name containing text to search
            top_k: Number of top results
            threshold: Minimum similarity threshold
            
        Returns:
            List of (document, similarity_score) tuples
        """
        if not self.is_loaded:
            return []
        
        try:
            # Extract texts from documents
            texts = [doc.get(text_field, "") for doc in documents]
            
            # Find similar texts
            similar_texts = self.find_most_similar(query, texts, top_k, threshold)
            
            # Map back to documents
            results = []
            for text, similarity, idx in similar_texts:
                if idx < len(documents):
                    results.append((documents[idx], similarity))
            
            return results
            
        except Exception as e:
            logger.error(f"Error in semantic search: {e}")
            return []


# Create global instance (lazy loading - model loads when first used)
bert_similarity_service = BERTSimilarityService()

