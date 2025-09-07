import numpy as np
from typing import List, Dict
from sklearn.cluster import DBSCAN, KMeans
from sentence_transformers import SentenceTransformer




def embed_text_segments(segments: List[str]) -> np.ndarray:
    """
    Create semantic embeddings for a list of text segments.
    
    Args:
        segments: List of text segments to embed
        
    Returns:
        Array of embeddings
    """
    # Load sentence transformer model
    model = SentenceTransformer('all-mpnet-base-v2')  # More powerful model for semantic understanding
    
    # Generate embeddings
    embeddings = model.encode(segments, show_progress_bar=False)
    return embeddings

def cluster_segments(segment_embeddings: np.ndarray, 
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
            n_clusters = min(max(2, len(segments) // 10), 20)
        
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
        cluster_id = label if label >= 0 else max(max(labels), 0) + 1
        if cluster_id not in clusters:
            clusters[cluster_id] = []
        clusters[cluster_id].append(segments[i])
    
    return {
        'clusters': clusters,
        'labels': labels
    }