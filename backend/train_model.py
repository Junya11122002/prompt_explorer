# train_model.py
import pandas as pd
import os
import random
from simple_recommender import SimpleRecommender

def train_recommender(sample_size=10000, save_path='models/recommender_model.pkl'):
    try:
        print("Loading dataset...")
        df = pd.read_csv('processed_prompt.csv')
        print(f"Loaded dataset with {df.shape[0]} rows and {df.shape[1]} columns")
        
        primary_prompts = df['primary_prompt'].dropna().unique().tolist()
        total_prompts = len(primary_prompts)
        print(f"Found {total_prompts} unique primary prompts")
        
        if total_prompts > sample_size:
            print(f"Sampling {sample_size} prompts for training (out of {total_prompts})")
            prompts_sample = random.sample(primary_prompts, sample_size)
        else:
            print(f"Using all {total_prompts} prompts for training")
            prompts_sample = primary_prompts
        
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        
        print("Initializing recommender...")
        recommender = SimpleRecommender()
        
        print(f"Training on {len(prompts_sample)} prompts...")
        recommender.train(prompts_sample, save_path=save_path)
        
        print(f"Model successfully trained and saved to {save_path}")
        return True
    except Exception as e:
        import traceback
        print(f"Error training model: {str(e)}")
        print(traceback.format_exc())
        return False

if __name__ == "__main__":
    train_recommender(sample_size=10000)