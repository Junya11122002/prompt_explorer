from sklearn.mixture import GaussianMixture
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.cluster.hierarchy import linkage, fcluster
from sklearn.metrics.pairwise import cosine_similarity

def fuzzy_clustering_gmm(embeddings, n_clusters=5, threshold=0.2):
    """
    Perform fuzzy clustering using Gaussian Mixture Models.
    
    Parameters:
    -----------
    embeddings : array-like
        The embedding vectors to cluster
    n_clusters : int
        Number of clusters to create
    threshold : float
        Minimum probability threshold for assigning a prompt to a cluster
        
    Returns:
    --------
    tuple
        (hard_clusters, probabilities, cluster_assignments, metrics)
    """
    print(f"Performing fuzzy clustering with GMM ({n_clusters} clusters)...")
    
    # Fit GMM
    gmm = GaussianMixture(
        n_components=n_clusters, 
        covariance_type='full',
        random_state=42,
        n_init=3,
        max_iter=100
    )
    gmm.fit(embeddings)
    
    # Get probabilities for each sample
    probabilities = gmm.predict_proba(embeddings)
    
    # For evaluation with standard metrics, convert to hard clustering by taking argmax
    hard_clusters = probabilities.argmax(axis=1)
    
    # Calculate metrics for the hard clustering
    metrics = {}
    metrics['silhouette'] = silhouette_score(embeddings, hard_clusters) if len(set(hard_clusters)) > 1 else 0
    
    # Create multi-label assignments based on threshold
    cluster_assignments = []
    for i, probs in enumerate(probabilities):
        # Get clusters where probability exceeds threshold
        assigned_clusters = [j for j, p in enumerate(probs) if p >= threshold]
        if not assigned_clusters:  # If no cluster meets threshold, assign to max prob
            assigned_clusters = [probs.argmax()]
        cluster_assignments.append(assigned_clusters)
    
    print(f"GMM Fuzzy Clustering Silhouette Score (hard assignments): {metrics['silhouette']:.4f}")
    
    # Print statistics on fuzzy assignments
    cluster_counts = [len(clusters) for clusters in cluster_assignments]
    print(f"Average number of clusters per prompt: {np.mean(cluster_counts):.2f}")
    print(f"Prompts with multiple cluster assignments: {sum(count > 1 for count in cluster_counts)} ({sum(count > 1 for count in cluster_counts)/len(cluster_counts)*100:.1f}%)")
    
    return hard_clusters, probabilities, cluster_assignments, metrics

def fuzzy_clustering_kmeans(embeddings, n_clusters=5, threshold=0.25):
    """
    Perform fuzzy clustering using K-means and cosine similarity.
    
    This is an alternative approach to GMM that uses:
    1. KMeans to find centroids
    2. Cosine similarity to calculate membership scores
    3. Threshold-based assignment for fuzzy membership
    
    Parameters:
    -----------
    embeddings : array-like
        The embedding vectors to cluster
    n_clusters : int
        Number of clusters to create
    threshold : float
        Similarity threshold (relative to max similarity) for assigning a prompt to a cluster
        
    Returns:
    --------
    tuple
        (hard_clusters, similarities, cluster_assignments, metrics)
    """
    print(f"Performing fuzzy clustering with KMeans+Similarity ({n_clusters} clusters)...")
    
    # Run KMeans to get centroids
    kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    hard_clusters = kmeans.fit_predict(embeddings)
    centroids = kmeans.cluster_centers_
    
    # Calculate similarity between each point and each centroid
    similarities = cosine_similarity(embeddings, centroids)
    
    # Calculate metrics for the hard clustering
    metrics = {}
    metrics['silhouette'] = silhouette_score(embeddings, hard_clusters) if len(set(hard_clusters)) > 1 else 0
    
    # Create fuzzy assignments based on similarity threshold
    cluster_assignments = []
    for i, sims in enumerate(similarities):
        # Get maximum similarity
        max_sim = sims.max()
        # Get clusters where similarity is at least threshold * max_sim
        assigned_clusters = [j for j, sim in enumerate(sims) if sim >= threshold * max_sim]
        cluster_assignments.append(assigned_clusters)
    
    print(f"KMeans Fuzzy Clustering Silhouette Score (hard assignments): {metrics['silhouette']:.4f}")
    
    # Print statistics on fuzzy assignments
    cluster_counts = [len(clusters) for clusters in cluster_assignments]
    print(f"Average number of clusters per prompt: {np.mean(cluster_counts):.2f}")
    print(f"Prompts with multiple cluster assignments: {sum(count > 1 for count in cluster_counts)} ({sum(count > 1 for count in cluster_counts)/len(cluster_counts)*100:.1f}%)")
    
    return hard_clusters, similarities, cluster_assignments, metrics

def visualize_fuzzy_clustering(embeddings, cluster_assignments, probabilities=None, method="GMM"):
    """
    Visualize the results of fuzzy clustering.
    
    Parameters:
    -----------
    embeddings : array-like
        The embedding vectors
    cluster_assignments : list of lists
        Fuzzy cluster assignments for each point
    probabilities : array-like, optional
        Membership probabilities from GMM
    method : str
        Method name for the plot title
    """
    # Use t-SNE for visualization
    from sklearn.manifold import TSNE
    tsne = TSNE(n_components=2, random_state=42, perplexity=30)
    reduced = tsne.fit_transform(embeddings)
    
    # Create a dataframe for the base plot
    df = pd.DataFrame({
        'x': reduced[:, 0],
        'y': reduced[:, 1],
        'num_clusters': [len(clusters) for clusters in cluster_assignments]
    })
    
    # Plot based on number of assigned clusters
    plt.figure(figsize=(12, 10))
    
    # Create categorical color map
    from matplotlib.colors import ListedColormap
    colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd']
    cmap = ListedColormap(colors[:max(df['num_clusters'])])
    
    # Plot points
    scatter = plt.scatter(
        df['x'], df['y'],
        c=df['num_clusters'],
        cmap=cmap,
        s=50,
        alpha=0.7
    )
    
    plt.title(f'Fuzzy Clustering Visualization - {method}', fontsize=15)
    legend1 = plt.legend(*scatter.legend_elements(),
                         title="Number of Clusters")
    plt.gca().add_artist(legend1)
    plt.xlabel('t-SNE dimension 1')
    plt.ylabel('t-SNE dimension 2')
    plt.savefig(f'fuzzy_clustering_visualization_{method}.png')
    
    # If we have probabilities, create a more detailed visualization
    if probabilities is not None and method == "GMM":
        # Find the top two clusters for each point and their probabilities
        top_indices = np.argsort(-probabilities, axis=1)[:, :2]
        top_probs = np.take_along_axis(probabilities, top_indices, axis=1)
        
        # Calculate certainty as the difference between top two probabilities
        certainty = np.zeros(len(top_probs))
        for i, (p1, p2) in enumerate(top_probs):
            certainty[i] = p1 - p2
        
        # Create a new plot showing certainty
        plt.figure(figsize=(12, 10))
        scatter = plt.scatter(
            df['x'], df['y'],
            c=certainty,
            cmap='viridis',
            s=50,
            alpha=0.7,
            vmin=0,
            vmax=1
        )
        
        plt.colorbar(scatter, label='Assignment Certainty')
        plt.title(f'Fuzzy Clustering Certainty - {method}', fontsize=15)
        plt.xlabel('t-SNE dimension 1')
        plt.ylabel('t-SNE dimension 2')
        plt.savefig(f'fuzzy_clustering_certainty_{method}.png')

def analyze_fuzzy_clusters(prompts, cluster_assignments, probabilities=None, n_examples=3):
    """
    Analyze the contents of fuzzy clusters, focusing on overlaps.
    
    Parameters:
    -----------
    prompts : list
        The text prompts
    cluster_assignments : list of lists
        Fuzzy cluster assignments for each point
    probabilities : array-like, optional
        Membership probabilities from GMM
    n_examples : int
        Number of examples to show for each cluster pattern
    """
    import random
    from collections import Counter
    
    # Count occurrences of each cluster assignment pattern
    pattern_counts = Counter(tuple(sorted(clusters)) for clusters in cluster_assignments)
    
    print("\nFuzzy Cluster Assignment Patterns:")
    for pattern, count in pattern_counts.most_common(10):
        pattern_str = ', '.join(f"Cluster {c}" for c in pattern)
        print(f"Pattern [{pattern_str}]: {count} prompts ({count/len(cluster_assignments)*100:.1f}%)")
        
        # Get examples of this pattern
        examples = []
        for i, clusters in enumerate(cluster_assignments):
            if tuple(sorted(clusters)) == pattern:
                if probabilities is not None:
                    # Add probabilities for GMM
                    probs_str = ', '.join(f"{c}:{probabilities[i][c]:.2f}" for c in pattern)
                    examples.append((i, f"{prompts[i]} [Probs: {probs_str}]"))
                else:
                    examples.append((i, prompts[i]))
        
        # Show a few examples
        if examples:
            sample = random.sample(examples, min(n_examples, len(examples)))
            for idx, example in sample:
                print(f"  - {example}")
        print()
    
    # Calculate overlap matrix between clusters
    n_clusters = max(max(clusters) for clusters in cluster_assignments if clusters) + 1
    overlap_matrix = np.zeros((n_clusters, n_clusters))
    
    for clusters in cluster_assignments:
        for c1 in clusters:
            for c2 in clusters:
                if c1 != c2:
                    overlap_matrix[c1, c2] += 1
    
    # Normalize by cluster sizes
    cluster_sizes = np.zeros(n_clusters)
    for clusters in cluster_assignments:
        for c in clusters:
            cluster_sizes[c] += 1
    
    for i in range(n_clusters):
        for j in range(n_clusters):
            if i != j and cluster_sizes[i] > 0:
                overlap_matrix[i, j] = overlap_matrix[i, j] / cluster_sizes[i]
    
    # Visualize overlap matrix
    plt.figure(figsize=(10, 8))
    sns.heatmap(overlap_matrix, annot=True, cmap='YlGnBu', fmt='.2f')
    plt.title('Cluster Overlap Matrix (% of cluster i also in cluster j)')
    plt.xlabel('Cluster j')
    plt.ylabel('Cluster i')
    plt.savefig('fuzzy_cluster_overlap_matrix.png')
    
    return pattern_counts, overlap_matrix