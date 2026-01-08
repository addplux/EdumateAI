"""
Python Dataset Service - Uses Kaggle Python instruction dataset
Provides real Python coding exercises and examples
"""

import pandas as pd
import os
import logging
import random
from typing import Dict, List, Optional, Any

logger = logging.getLogger(__name__)

class PythonDatasetService:
    """Service for accessing Python coding instruction dataset"""
    
    def __init__(self):
        self.df = None
        self.dataset_path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)), 
            'data', 
            'python_instructions.csv'
        )
        self._load_dataset()
    
    def _load_dataset(self):
        """Load the Python instruction dataset"""
        try:
            if os.path.exists(self.dataset_path):
                self.df = pd.read_csv(self.dataset_path)
                logger.info(f"✅ Python dataset loaded: {len(self.df)} instructions")
            else:
                logger.warning(f"⚠️  Python dataset not found at {self.dataset_path}")
                logger.info("💡 Run 'python load_kaggle_dataset.py' to download the dataset")
        except Exception as e:
            logger.error(f"❌ Error loading Python dataset: {e}")
    
    def get_random_instruction(self, topic: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """
        Get a random Python coding instruction.
        
        Args:
            topic: Optional topic to filter by
            
        Returns:
            Dict with instruction details
        """
        if self.df is None or len(self.df) == 0:
            return None
        
        try:
            # Filter by topic if provided
            if topic:
                # Try to find instructions related to the topic
                filtered = self.df[
                    self.df.apply(
                        lambda row: topic.lower() in str(row).lower(), 
                        axis=1
                    )
                ]
                
                if len(filtered) > 0:
                    instruction = filtered.sample(1).iloc[0]
                else:
                    # Fallback to random instruction
                    instruction = self.df.sample(1).iloc[0]
            else:
                instruction = self.df.sample(1).iloc[0]
            
            return instruction.to_dict()
            
        except Exception as e:
            logger.error(f"Error getting random instruction: {e}")
            return None
    
    def get_instructions_by_difficulty(
        self, 
        difficulty: str = "beginner", 
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Get Python instructions filtered by difficulty.
        
        Args:
            difficulty: beginner, intermediate, or advanced
            limit: Number of instructions to return
            
        Returns:
            List of instruction dictionaries
        """
        if self.df is None or len(self.df) == 0:
            return []
        
        try:
            # Try to filter by difficulty if the column exists
            if 'difficulty' in self.df.columns:
                filtered = self.df[
                    self.df['difficulty'].str.lower() == difficulty.lower()
                ]
            else:
                # If no difficulty column, return random sample
                filtered = self.df
            
            if len(filtered) == 0:
                filtered = self.df
            
            # Get random sample
            sample_size = min(limit, len(filtered))
            samples = filtered.sample(sample_size)
            
            return [row.to_dict() for _, row in samples.iterrows()]
            
        except Exception as e:
            logger.error(f"Error getting instructions by difficulty: {e}")
            return []
    
    def search_instructions(
        self, 
        query: str, 
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Search for Python instructions matching a query.
        
        Args:
            query: Search term
            limit: Maximum number of results
            
        Returns:
            List of matching instructions
        """
        if self.df is None or len(self.df) == 0:
            return []
        
        try:
            # Search across all text columns
            query_lower = query.lower()
            
            matches = self.df[
                self.df.apply(
                    lambda row: query_lower in str(row).lower(), 
                    axis=1
                )
            ]
            
            if len(matches) == 0:
                return []
            
            # Get top matches
            sample_size = min(limit, len(matches))
            results = matches.head(sample_size)
            
            return [row.to_dict() for _, row in results.iterrows()]
            
        except Exception as e:
            logger.error(f"Error searching instructions: {e}")
            return []
    
    def get_practice_challenge(
        self, 
        topic: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Get a Python practice challenge for students.
        
        Args:
            topic: Optional topic (e.g., 'loops', 'functions', 'classes')
            
        Returns:
            Challenge with instruction, code, and explanation
        """
        instruction = self.get_random_instruction(topic)
        
        if instruction:
            return {
                "challenge": instruction,
                "type": "python_practice",
                "source": "kaggle_dataset"
            }
        
        return None
    
    def get_code_example(
        self, 
        concept: str
    ) -> Optional[Dict[str, Any]]:
        """
        Get a real Python code example for a concept.
        
        Args:
            concept: Programming concept (e.g., 'list comprehension')
            
        Returns:
            Code example with explanation
        """
        examples = self.search_instructions(concept, limit=1)
        
        if examples:
            return {
                "concept": concept,
                "example": examples[0],
                "source": "kaggle_dataset"
            }
        
        return None
    
    def get_dataset_stats(self) -> Dict[str, Any]:
        """Get statistics about the loaded dataset"""
        if self.df is None:
            return {
                "loaded": False,
                "message": "Dataset not loaded"
            }
        
        return {
            "loaded": True,
            "total_instructions": len(self.df),
            "columns": list(self.df.columns),
            "memory_mb": round(self.df.memory_usage().sum() / 1024 / 1024, 2),
            "sample_count": min(5, len(self.df))
        }

# Create singleton instance
python_dataset_service = PythonDatasetService()

