# prompt_recommender/recommendation.py
from typing import List, Dict
import numpy as np
import pickle
import os
from sklearn.metrics.pairwise import cosine_similarity
from sentence_transformers import SentenceTransformer
from .segmentation import segment_prompt_advanced
from .embedding import embed_text_segments, cluster_segments

def select_cluster_representatives(cluster_data: Dict, segment_embeddings: np.ndarray, segments: List[str]) -> Dict:
    """
    Select representative examples from each cluster based on centrality.
    
    Args:
        cluster_data: Cluster information from cluster_segments
        segment_embeddings: Embeddings of all segments
        segments: Original text segments
        
    Returns:
        Dictionary with representative examples for each cluster
    """
    representatives = {}
    
    for cluster_id, cluster_segments in cluster_data['clusters'].items():
        if not cluster_segments:
            continue
            
        # Get indices of segments in this cluster
        cluster_indices = [i for i, label in enumerate(cluster_data['labels']) 
                           if label == cluster_id or (label == -1 and segments[i] in cluster_segments)]
        
        if not cluster_indices:
            continue
            
        # Get embeddings for just this cluster
        cluster_embeddings = segment_embeddings[cluster_indices]
        
        # Calculate similarity matrix within the cluster
        sim_matrix = cosine_similarity(cluster_embeddings)
        
        # Calculate centrality as average similarity to all other points
        centrality_scores = np.mean(sim_matrix, axis=1)
        
        # Get top 3 most central examples (or fewer if cluster is smaller)
        top_k = min(3, len(cluster_indices))
        central_example_indices = np.argsort(-centrality_scores)[:top_k]
        
        # Map back to original indices
        representative_indices = [cluster_indices[i] for i in central_example_indices]
        representative_examples = [segments[i] for i in representative_indices]
        
        representatives[cluster_id] = representative_examples
    
    return representatives

def create_hierarchical_prompt_organization(prompts: List[str]) -> Dict:
    """
    Create a hierarchical organization of prompts with primary and complementary parts.
    
    Args:
        prompts: List of prompt strings
        
    Returns:
        Hierarchical organization of prompts
    """
    # Segment all prompts
    segmented_prompts = [segment_prompt_advanced(prompt) for prompt in prompts]
    
    # Extract primary parts
    primary_parts = [seg[0] for seg in segmented_prompts]
    
    # Embed and cluster primary parts
    primary_embeddings = embed_text_segments(primary_parts)
    primary_clusters = cluster_segments(
        primary_embeddings, 
        primary_parts,
        min_samples=3,
        eps=0.35,
        use_kmeans=len(primary_parts) > 100,  # Use KMeans for larger datasets
        n_clusters=min(30, len(primary_parts) // 5)
    )
    
    # Select representatives for primary clusters
    primary_representatives = select_cluster_representatives(
        primary_clusters, 
        primary_embeddings, 
        primary_parts
    )
    
    # Now organize complementary parts by primary cluster
    complementary_by_primary = {}
    
    for cluster_id in primary_clusters['clusters'].keys():
        # Get all complementary parts for prompts in this primary cluster
        cluster_complementary = []
        cluster_indices = [i for i, label in enumerate(primary_clusters['labels']) if label == cluster_id]
        
        for idx in cluster_indices:
            _, comp_parts = segmented_prompts[idx]
            cluster_complementary.extend(comp_parts)
        
        if not cluster_complementary:
            continue
            
        # Embed and cluster complementary parts
        comp_embeddings = embed_text_segments(cluster_complementary)
        comp_clusters = cluster_segments(
            comp_embeddings,
            cluster_complementary,
            min_samples=2,
            eps=0.4
        )
        
        # Select representatives for complementary clusters
        comp_representatives = select_cluster_representatives(
            comp_clusters,
            comp_embeddings,
            cluster_complementary
        )
        
        # Store in our hierarchical structure
        complementary_by_primary[cluster_id] = {
            'clusters': comp_clusters,
            'representatives': comp_representatives
        }
    
    return {
        'primary': {
            'clusters': primary_clusters,
            'representatives': primary_representatives
        },
        'complementary': complementary_by_primary,
        'segmented_prompts': segmented_prompts
    }

def generate_recommendations(user_input: str, prompt_data: Dict, top_k: int = 5) -> List[str]:
    """
    Generate prompt recommendations based on user input.
    
    Args:
        user_input: The text input from the user
        prompt_data: Hierarchical prompt data from create_hierarchical_prompt_organization
        top_k: Number of recommendations to return
        
    Returns:
        List of recommended prompts
    """
    # Your existing implementation...
    # (Keep the implementation you already have)
    
    # Segment the user input
    primary_part, comp_parts = segment_prompt_advanced(user_input)
    
    # Get embedding for the primary part
    model = SentenceTransformer('all-mpnet-base-v2')
    primary_embedding = model.encode([primary_part])[0].reshape(1, -1)
    
    # Get representatives for all primary clusters
    all_representatives = []
    for cluster_id, reps in prompt_data['primary']['representatives'].items():
        all_representatives.extend(reps)
    
    # If we have too few representatives, add more prompts
    if len(all_representatives) < 20:
        # Flatten the clusters and add more examples
        for cluster in prompt_data['primary']['clusters']['clusters'].values():
            all_representatives.extend(cluster[:min(3, len(cluster))])
        
        # Remove duplicates
        all_representatives = list(set(all_representatives))
    
    # Get embeddings for all representatives
    rep_embeddings = model.encode(all_representatives)
    
    # Calculate similarity with user input
    similarities = cosine_similarity(primary_embedding, rep_embeddings)[0]
    
    # Get indices of top-k most similar representatives
    top_indices = np.argsort(-similarities)[:min(top_k * 2, len(similarities))]
    
    # Generate full recommendations by combining with complementary parts
    recommendations = []
    
    for idx in top_indices:
        rep = all_representatives[idx]
        
        # Find which primary cluster this representative belongs to
        rep_cluster_id = None
        for cluster_id, reps in prompt_data['primary']['representatives'].items():
            if rep in reps:
                rep_cluster_id = cluster_id
                break
        
        if rep_cluster_id is None:
            # Find the cluster by checking all clusters
            for cluster_id, cluster in prompt_data['primary']['clusters']['clusters'].items():
                if rep in cluster:
                    rep_cluster_id = cluster_id
                    break
        
        if rep_cluster_id is None:
            # Fallback: just use the representative as is
            recommendations.append(rep)
            continue
        
        # Check if we have complementary parts for this cluster
        if rep_cluster_id in prompt_data['complementary']:
            # Get complementary representatives
            comp_reps = []
            for comp_cluster in prompt_data['complementary'][rep_cluster_id]['representatives'].values():
                comp_reps.extend(comp_cluster)
            
            if comp_reps:
                # Randomly select one complementary part
                comp = np.random.choice(comp_reps)
                recommendations.append(f"{rep}, {comp}")
                continue
        
        # If no complementary parts or couldn't find cluster, just use the primary
        recommendations.append(rep)
    
    # Ensure we have diverse recommendations by removing near-duplicates
    final_recommendations = []
    for rec in recommendations:
        # Check if this is too similar to already selected recommendations
        rec_embedding = model.encode([rec])[0].reshape(1, -1)
        
        too_similar = False
        for selected in final_recommendations:
            selected_embedding = model.encode([selected])[0].reshape(1, -1)
            similarity = cosine_similarity(rec_embedding, selected_embedding)[0][0]
            if similarity > 0.85:  # Threshold for similarity
                too_similar = True
                break
        
        if not too_similar:
            final_recommendations.append(rec)
            if len(final_recommendations) >= top_k:
                break
    
    return final_recommendations

class PromptRecommender:
    def __init__(self, model_path: str = None):
        """
        Initialize the prompt recommender.
        
        Args:
            model_path: Path to a saved model file, if available
        """
        self.prompt_data = None
        self.embedding_model = None
        
        # Load model if path is provided
        if model_path and os.path.exists(model_path):
            try:
                with open(model_path, 'rb') as f:
                    self.prompt_data = pickle.load(f)
                
                # Initialize embedding model
                self.embedding_model = SentenceTransformer('all-mpnet-base-v2')
                print(f"Successfully loaded model from {model_path}")
            except Exception as e:
                print(f"Error loading model: {str(e)}")
                self.prompt_data = None
    
def train(self, prompts: List[str], save_path: str = None):

    print(f"Training on {len(prompts)} prompts...")
    
    # For efficiency with larger lists, use a progress indicator
    from tqdm import tqdm
    
    # Process in batches for memory efficiency
    batch_size = 1000  # Adjust based on available memory
    
    print("Segmenting prompts...")
    segmented_prompts = []
    for i in tqdm(range(0, len(prompts), batch_size)):
        batch = prompts[i:i+batch_size]
        batch_segmented = [self.segment_prompt(prompt) for prompt in batch]
        segmented_prompts.extend(batch_segmented)
    
    # Extract primary parts
    print("Extracting primary parts...")
    primary_parts = [seg[0] for seg in segmented_prompts]
    
    # Generate embeddings in batches
    print("Generating embeddings...")
    primary_embeddings = []
    for i in tqdm(range(0, len(primary_parts), batch_size)):
        batch = primary_parts[i:i+batch_size]
        batch_embeddings = self.embed_text_segments(batch)
        primary_embeddings.extend(batch_embeddings)
    
    primary_embeddings = np.array(primary_embeddings)
    
    # Cluster prompts
    print("Clustering prompts...")
    primary_clusters = self.cluster_segments(
        primary_embeddings, 
        primary_parts,
        min_samples=3,
        eps=0.35,
        use_kmeans=True,  # Force KMeans for large datasets
        n_clusters=min(30, len(primary_parts) // 100)
    )
    
    def recommend(self, user_input: str, top_k: int = 5) -> List[str]:
        """
        Generate prompt recommendations based on user input.
        
        Args:
            user_input: The text input from the user
            top_k: Number of recommendations to return
            
        Returns:
            List of recommended prompts
        """
        if self.prompt_data is None:
            raise ValueError("Recommender not trained. Call train() first.")
        
        return generate_recommendations(user_input, self.prompt_data, top_k)

    def add_prompts(self, new_prompts: List[str], save_path: str = None):
        """
        Add new prompts to the existing model.
        
        Args:
            new_prompts: List of new prompt strings
            save_path: Path to save the updated model
        """
        if self.prompt_data is None:
            # If no existing data, just train from scratch
            return self.train(new_prompts, save_path)
        
        # Get original prompts
        original_prompts = []
        for primary_cluster in self.prompt_data['primary']['clusters']['clusters'].values():
            for primary in primary_cluster:
                # Find any matching segmented prompts with this primary
                matching = [p for p, c in self.prompt_data['segmented_prompts'] if p == primary]
                if matching:
                    original_prompts.append(f"{primary}, {' '.join(matching[0][1])}")
                else:
                    original_prompts.append(primary)
        
        # Combine with new prompts and retrain
        all_prompts = original_prompts + new_prompts
        return self.train(all_prompts, save_path)