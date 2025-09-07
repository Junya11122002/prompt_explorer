import numpy as np
import pickle
import os
from typing import List, Dict, Tuple, Any, Optional
from sentence_transformers import SentenceTransformer
from sklearn.cluster import KMeans, DBSCAN
from sklearn.metrics.pairwise import cosine_similarity
import re

class PromptRecommender:
    """
    A class for generating prompt recommendations based on semantic similarity.
    """
    
    def __init__(self, model_path: str = None, embedding_model_name: str = 'all-MiniLM-L6-v2'):
        """
        Initialize the prompt recommender.
        
        Args:
            model_path: Path to a saved model file, if available
            embedding_model_name: Name of the sentence transformer model to use
        """
        self.prompt_data = None
        self.embedding_model = None
        self.embedding_model_name = embedding_model_name
        
        # Load model if path is provided
        if model_path and os.path.exists(model_path):
            try:
                with open(model_path, 'rb') as f:
                    self.prompt_data = pickle.load(f)
                
                # Initialize embedding model
                self.embedding_model = SentenceTransformer(embedding_model_name)
                print(f"Successfully loaded model from {model_path}")
            except Exception as e:
                print(f"Error loading model: {str(e)}")
                self.prompt_data = None
    
    def segment_prompt(self, prompt: str) -> Tuple[str, List[str]]:
        """
        Segment a prompt into primary and complementary parts based on linguistic patterns.
        
        Args:
            prompt: The input prompt text
            
        Returns:
            A tuple of (primary_part, complementary_parts)
        """
        # Simple segmentation based on punctuation and conjunctions
        parts = re.split(r'[,;:-]|\s+with\s+|\s+using\s+|\s+and\s+', prompt, 1)
        
        if len(parts) > 1:
            return parts[0].strip(), [parts[1].strip()]
        else:
            return prompt.strip(), []
    
    def embed_text_segments(self, segments: List[str]) -> np.ndarray:
        """
        Create semantic embeddings for a list of text segments.
        
        Args:
            segments: List of text segments to embed
            
        Returns:
            Array of embeddings
        """
        if self.embedding_model is None:
            self.embedding_model = SentenceTransformer(self.embedding_model_name)
        
        # Generate embeddings
        embeddings = self.embedding_model.encode(segments, show_progress_bar=False)
        return embeddings
    
    def cluster_segments(self, 
                         segment_embeddings: np.ndarray, 
                         segments: List[str], 
                         min_samples: int = 5, 
                         eps: float = 0.3,
                         use_kmeans: bool = False,
                         n_clusters: int = None) -> Dict:
        """
        Cluster text segments based on their embeddings.
        
        Args:
            segment_embeddings: Embeddings of the segments
            segments: Original text segments
            min_samples: Minimum number of samples in a cluster for DBSCAN
            eps: Maximum distance between samples for DBSCAN
            use_kmeans: Whether to use KMeans instead of DBSCAN
            n_clusters: Number of clusters for KMeans
            
        Returns:
            Dictionary with cluster information
        """
        if len(segments) < min_samples:
            # Not enough samples for meaningful clustering
            return {
                'clusters': {0: segments},
                'labels': [0] * len(segments)
            }
        
        if use_kmeans:
            # Use KMeans when we want a specific number of clusters
            if n_clusters is None:
                # Estimate number of clusters if not provided
                n_clusters = min(max(2, len(segments) // 100), 50)
            
            clusterer = KMeans(n_clusters=n_clusters, random_state=42)
            labels = clusterer.fit_predict(segment_embeddings)
        else:
            # Use DBSCAN for more organic clustering
            clusterer = DBSCAN(eps=eps, min_samples=min_samples)
            labels = clusterer.fit_predict(segment_embeddings)
        
        # Organize segments by cluster
        clusters = {}
        for i, label in enumerate(labels):
            # Handle outliers (label -1 in DBSCAN)
            cluster_id = label if label >= 0 else max(max(labels) if len(labels) > 0 and max(labels) >= 0 else 0, 0) + 1
            if cluster_id not in clusters:
                clusters[cluster_id] = []
            clusters[cluster_id].append(segments[i])
        
        return {
            'clusters': clusters,
            'labels': labels
        }
    
    def select_cluster_representatives(self, cluster_data: Dict, segment_embeddings: np.ndarray, segments: List[str]) -> Dict:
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
    
    def train(self, prompts: List[str], save_path: str = None):
        """
        Train the recommender on a dataset of prompts.
        
        Args:
            prompts: List of prompt strings
            save_path: Path to save the trained model
        """
        print(f"Training on {len(prompts)} prompts...")
        
        try:
            # For efficiency with larger lists, use a progress indicator
            try:
                from tqdm import tqdm
                progress = tqdm
            except ImportError:
                # If tqdm is not available, use a simple replacement
                def progress(iterable, *args, **kwargs):
                    return iterable
            
            # Process in batches for memory efficiency
            batch_size = min(1000, len(prompts))  # Adjust based on available memory
            
            print("Segmenting prompts...")
            segmented_prompts = []
            for i in range(0, len(prompts), batch_size):
                batch = prompts[i:i+batch_size]
                batch_segmented = [self.segment_prompt(prompt) for prompt in batch]
                segmented_prompts.extend(batch_segmented)
                if i % (batch_size * 10) == 0 and i > 0:
                    print(f"Processed {i}/{len(prompts)} prompts")
            
            # Extract primary parts
            print("Extracting primary parts...")
            primary_parts = [seg[0] for seg in segmented_prompts]
            
            # Initialize embedding model if needed
            if self.embedding_model is None:
                self.embedding_model = SentenceTransformer(self.embedding_model_name)
            
            # Generate embeddings in batches
            print("Generating embeddings...")
            primary_embeddings_list = []
            for i in range(0, len(primary_parts), batch_size):
                batch = primary_parts[i:i+batch_size]
                batch_embeddings = self.embed_text_segments(batch)
                primary_embeddings_list.append(batch_embeddings)
                if i % (batch_size * 10) == 0 and i > 0:
                    print(f"Embedded {i}/{len(primary_parts)} prompts")
            
            primary_embeddings = np.vstack(primary_embeddings_list) if len(primary_embeddings_list) > 1 else primary_embeddings_list[0]
            
            # Cluster prompts
            print("Clustering prompts...")
            use_kmeans = len(primary_parts) > 500  # Use KMeans for larger datasets
            n_clusters = min(50, max(5, len(primary_parts) // 100))
            
            primary_clusters = self.cluster_segments(
                primary_embeddings, 
                primary_parts,
                min_samples=3,
                eps=0.35,
                use_kmeans=use_kmeans,
                n_clusters=n_clusters
            )
            
            # Select representatives for primary clusters
            print("Selecting cluster representatives...")
            primary_representatives = self.select_cluster_representatives(
                primary_clusters, 
                primary_embeddings, 
                primary_parts
            )
            
            # Now organize complementary parts by primary cluster
            print("Organizing complementary parts...")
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
                comp_embeddings = self.embed_text_segments(cluster_complementary)
                comp_clusters = self.cluster_segments(
                    comp_embeddings,
                    cluster_complementary,
                    min_samples=2,
                    eps=0.4
                )
                
                # Select representatives for complementary clusters
                comp_representatives = self.select_cluster_representatives(
                    comp_clusters,
                    comp_embeddings,
                    cluster_complementary
                )
                
                # Store in our hierarchical structure
                complementary_by_primary[cluster_id] = {
                    'clusters': comp_clusters,
                    'representatives': comp_representatives
                }
            
            # Create the final hierarchical structure
            self.prompt_data = {
                'primary': {
                    'clusters': primary_clusters,
                    'representatives': primary_representatives
                },
                'complementary': complementary_by_primary,
                'segmented_prompts': segmented_prompts
            }
            
            # Save model if path is provided
            if save_path:
                os.makedirs(os.path.dirname(save_path), exist_ok=True)
                
                with open(save_path, 'wb') as f:
                    pickle.dump(self.prompt_data, f)
                print(f"Model saved to {save_path}")
            
            print("Training completed successfully")
        
        except Exception as e:
            import traceback
            print(f"Error during training: {str(e)}")
            print(traceback.format_exc())
            raise
    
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
        
        # Segment the user input
        primary_part, comp_parts = self.segment_prompt(user_input)
        
        # Get embedding for the primary part
        if self.embedding_model is None:
            self.embedding_model = SentenceTransformer(self.embedding_model_name)
            
        primary_embedding = self.embedding_model.encode([primary_part])[0].reshape(1, -1)
        
        # Get representatives for all primary clusters
        all_representatives = []
        for cluster_id, reps in self.prompt_data['primary']['representatives'].items():
            all_representatives.extend(reps)
        
        # If we have too few representatives, add more prompts
        if len(all_representatives) < 20:
            # Flatten the clusters and add more examples
            for cluster in self.prompt_data['primary']['clusters']['clusters'].values():
                all_representatives.extend(cluster[:min(3, len(cluster))])
            
            # Remove duplicates
            all_representatives = list(set(all_representatives))
        
        # Get embeddings for all representatives
        rep_embeddings = self.embedding_model.encode(all_representatives)
        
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
            for cluster_id, reps in self.prompt_data['primary']['representatives'].items():
                if rep in reps:
                    rep_cluster_id = cluster_id
                    break
            
            if rep_cluster_id is None:
                # Find the cluster by checking all clusters
                for cluster_id, cluster in self.prompt_data['primary']['clusters']['clusters'].items():
                    if rep in cluster:
                        rep_cluster_id = cluster_id
                        break
            
            if rep_cluster_id is None:
                # Fallback: just use the representative as is
                recommendations.append(rep)
                continue
            
            # Check if we have complementary parts for this cluster
            if rep_cluster_id in self.prompt_data['complementary']:
                # Get complementary representatives
                comp_reps = []
                for comp_cluster in self.prompt_data['complementary'][rep_cluster_id]['representatives'].values():
                    comp_reps.extend(comp_cluster)
                
                if comp_reps:
                    # Randomly select one complementary part
                    import random
                    comp = random.choice(comp_reps)
                    recommendations.append(f"{rep}, {comp}")
                    continue
            
            # If no complementary parts or couldn't find cluster, just use the primary
            recommendations.append(rep)
        
        # Ensure we have diverse recommendations by removing near-duplicates
        final_recommendations = []
        for rec in recommendations:
            # Check if this is too similar to already selected recommendations
            if not final_recommendations:
                final_recommendations.append(rec)
                continue
                
            rec_embedding = self.embedding_model.encode([rec])[0].reshape(1, -1)
            
            too_similar = False
            for selected in final_recommendations:
                selected_embedding = self.embedding_model.encode([selected])[0].reshape(1, -1)
                similarity = cosine_similarity(rec_embedding, selected_embedding)[0][0]
                if similarity > 0.85:  # Threshold for similarity
                    too_similar = True
                    break
            
            if not too_similar:
                final_recommendations.append(rec)
                if len(final_recommendations) >= top_k:
                    break
        
        return final_recommendations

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