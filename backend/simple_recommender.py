# simple_recommender.py
import os
import pickle
import random
import re
from typing import List, Dict

class SimpleRecommender:
    """
    A lightweight prompt recommender that doesn't rely on complex ML libraries.
    """
    
    def __init__(self, model_path: str = None):
        """Initialize the simple recommender."""
        self.prompts = []
        self.categories = {}
        
        if model_path and os.path.exists(model_path):
            try:
                with open(model_path, 'rb') as f:
                    data = pickle.load(f)
                    self.prompts = data.get('prompts', [])
                    self.categories = data.get('categories', {})
                print(f"Loaded {len(self.prompts)} prompts from {model_path}")
            except Exception as e:
                print(f"Error loading model: {str(e)}")
    
    def train(self, prompts: List[str], save_path: str = None):
        """
        Train the recommender with a list of prompts.
        
        Args:
            prompts: List of prompt strings
            save_path: Path to save the model
        """
        self.prompts = prompts
        
        # Categorize prompts
        categories = {}
        for prompt in prompts:
            category = self._categorize_prompt(prompt)
            if category not in categories:
                categories[category] = []
            categories[category].append(prompt)
        
        self.categories = categories
        
        # Save if path provided
        if save_path:
            os.makedirs(os.path.dirname(save_path), exist_ok=True)
            with open(save_path, 'wb') as f:
                pickle.dump({
                    'prompts': self.prompts,
                    'categories': self.categories
                }, f)
            print(f"Saved model to {save_path}")
    
    def _categorize_prompt(self, prompt: str) -> str:
        """Categorize a prompt based on keywords."""
        prompt_lower = prompt.lower()
        
        if re.search(r'\b(portrait|painting|art)\b', prompt_lower):
            return 'Art & Portraits'
        elif re.search(r'\b(concept|design)\b', prompt_lower):
            return 'Concept Design'
        elif re.search(r'\b(fantasy|magical|dragon)\b', prompt_lower):
            return 'Fantasy'
        elif re.search(r'\b(landscape|nature|scenery)\b', prompt_lower):
            return 'Landscapes'
        elif re.search(r'\b(animal|creature)\b', prompt_lower):
            return 'Animals'
        else:
            return 'Other'
    
    def recommend(self, user_input: str, top_k: int = 5, category: str = None) -> List[str]:
        """
        Generate prompt recommendations based on keyword matching.
        
        Args:
            user_input: The user's input text
            top_k: Number of recommendations to return
            category: Optional category filter
            
        Returns:
            List of recommended prompts
        """
        if not self.prompts:
            raise ValueError("Recommender not trained. Call train() first.")
        
        user_input_lower = user_input.lower()
        input_words = set(re.findall(r'\b\w+\b', user_input_lower))
        
        # Score prompts based on word overlap
        scored_prompts = []
        
        # Filter by category if provided
        prompt_pool = self.categories.get(category, []) if category else self.prompts
        
        # If no prompts in the category, use all prompts
        if not prompt_pool:
            prompt_pool = self.prompts
        
        # Limit to 5000 prompts for performance
        if len(prompt_pool) > 5000:
            prompt_pool = random.sample(prompt_pool, 5000)
        
        for prompt in prompt_pool:
            prompt_lower = prompt.lower()
            
            # Skip exact matches
            if prompt_lower == user_input_lower:
                continue
            
            # Calculate simple word overlap score
            prompt_words = set(re.findall(r'\b\w+\b', prompt_lower))
            common_words = len(input_words.intersection(prompt_words))
            
            if common_words > 0:
                score = common_words / len(prompt_words) if prompt_words else 0
                scored_prompts.append((prompt, score))
        
        # Sort by score and take top_k
        scored_prompts.sort(key=lambda x: x[1], reverse=True)
        
        # Take top_k results, or fallback to random samples if no matches
        if scored_prompts:
            return [p[0] for p in scored_prompts[:top_k]]
        else:
            # Fallback to random samples from the same category or all prompts
            category = self._categorize_prompt(user_input)
            pool = self.categories.get(category, []) or self.prompts
            return random.sample(pool, min(top_k, len(pool)))