import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import KMeans, DBSCAN, SpectralClustering
from sklearn.metrics import silhouette_score
from scipy.cluster.hierarchy import dendrogram, linkage
from sentence_transformers import SentenceTransformer
import re
import random
from sklearn.manifold import TSNE
import seaborn as sns
from sklearn.cluster import AgglomerativeClustering, Birch

from sklearn.mixture import GaussianMixture
from sklearn.cluster import MeanShift, estimate_bandwidth, MiniBatchKMeans
from hdbscan import HDBSCAN  # Note: requires 'pip install hdbscan'
from sklearn.metrics import silhouette_score, calinski_harabasz_score, davies_bouldin_score
from fuzzy_clustering import fuzzy_clustering_gmm, fuzzy_clustering_kmeans
from fuzzy_clustering import visualize_fuzzy_clustering, analyze_fuzzy_clusters



# Load and prepare dataset
def load_dataset(file_path, num_samples=1000):
    """Load the dataset and prepare for clustering."""
    # Load the CSV file
    df = pd.read_csv(file_path)
    
    # Take a sample of rows
    if len(df) > num_samples:
        df = df.sample(n=num_samples, random_state=42)
    
    # Get primary prompts
    primary_prompts = df['primary_prompt'].dropna().tolist()
    
    # Get satellite prompts (for reference)
    satellite_cols = [col for col in df.columns if col.startswith('satellite_')]
    satellite_prompts = {}
    
    for i, row in df.iterrows():
        satellites = [row[col] for col in satellite_cols if pd.notna(row[col])]
        satellite_prompts[row['primary_prompt']] = satellites
    
    return primary_prompts, satellite_prompts, df

def preprocess_text(prompts):
    """Preprocess text to improve clustering quality."""
    import re
    from nltk.stem import WordNetLemmatizer
    
    lemmatizer = WordNetLemmatizer()
    processed_prompts = []
    
    for prompt in prompts:
        # Convert to lowercase
        text = prompt.lower()
        # Remove special characters and digits
        text = re.sub(r'[^a-zA-Z\s]', '', text)
        # Tokenize and lemmatize
        words = text.split()
        lemmatized = [lemmatizer.lemmatize(word) for word in words]
        processed_prompts.append(' '.join(lemmatized))
    
    return processed_prompts


def create_embeddings_enhanced(prompts):
    """
    Create high-quality embeddings for clustering using the best available method.
    Tries multiple approaches in order of effectiveness.
    """
    print("Creating embeddings...")
    
    # Preprocess the text
    processed_prompts = []
    for prompt in prompts:
        # Convert to lowercase
        text = prompt.lower()
        # Remove special characters and digits
        text = re.sub(r'[^a-zA-Z\s]', '', text)
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        processed_prompts.append(text)
    
    # Try using sentence-transformers with a powerful model
    try:
        print("Attempting to use Sentence-Transformers (paraphrase-mpnet-base-v2)...")
        from sentence_transformers import SentenceTransformer
        model = SentenceTransformer('paraphrase-mpnet-base-v2')
        embeddings = model.encode(processed_prompts, show_progress_bar=True)
        print(f"Created embeddings with shape: {embeddings.shape}")
        return embeddings
    except Exception as e:
        print(f"Sentence-Transformers failed: {str(e)}")
        print("Falling back to TF-IDF...")
    
    # If that fails, use TF-IDF with SVD dimensionality reduction
    try:
        print("Using TF-IDF with SVD dimensionality reduction...")
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.decomposition import TruncatedSVD
        
        # Create TF-IDF vectors
        vectorizer = TfidfVectorizer(
            max_features=1000,
            ngram_range=(1, 2),
            stop_words='english',
            min_df=2
        )
        tfidf_matrix = vectorizer.fit_transform(processed_prompts)
        print(f"TF-IDF matrix shape: {tfidf_matrix.shape}")
        
        # Reduce dimensions with SVD
        svd = TruncatedSVD(n_components=min(300, tfidf_matrix.shape[1]-1))
        embeddings = svd.fit_transform(tfidf_matrix)
        print(f"Reduced embeddings shape: {embeddings.shape}")
        print(f"Explained variance ratio: {sum(svd.explained_variance_ratio_):.4f}")
        
        return embeddings
    except Exception as e:
        print(f"TF-IDF with SVD failed: {str(e)}")
        print("Falling back to basic TF-IDF...")
    
    # Basic TF-IDF as final fallback
    vectorizer = TfidfVectorizer(max_features=512)
    embeddings = vectorizer.fit_transform(processed_prompts).toarray()
    print(f"Created basic TF-IDF embeddings with shape: {embeddings.shape}")
    
    return embeddings

def evaluate_clusters(embeddings, clusters):
    """
    Evaluate clustering using the three main internal metrics:
    1. Silhouette Score: Higher is better (range -1 to 1)
    2. Calinski-Harabasz Index: Higher is better
    3. Davies-Bouldin Index: Lower is better
    
    Parameters:
    -----------
    embeddings : array-like
        The embedding vectors used for clustering
    clusters : array-like
        The cluster assignments for each data point
        
    Returns:
    --------
    dict
        Dictionary containing the three metrics
    """
    metrics = {}
    
    unique_clusters = set(clusters)
    n_clusters = len(unique_clusters)
    
    # Check if we have at least 2 clusters and no noise points (-1)
    valid_clustering = n_clusters > 1 and -1 not in unique_clusters
    
    # Handle case with noise points (like in DBSCAN/HDBSCAN)
    if -1 in unique_clusters:
        # Get indices of non-noise points
        non_noise_indices = [i for i, label in enumerate(clusters) if label != -1]
        
        # Check if we can calculate metrics on non-noise points
        if len(non_noise_indices) > 1 and len(set(clusters[non_noise_indices])) > 1:
            print("Calculating metrics excluding noise points...")
            valid_clustering_no_noise = True
            non_noise_embeddings = embeddings[non_noise_indices]
            non_noise_clusters = clusters[non_noise_indices]
        else:
            valid_clustering_no_noise = False
    else:
        valid_clustering_no_noise = False
    
    # 1. Silhouette Score (higher is better, range -1 to 1)
    if valid_clustering:
        try:
            metrics['silhouette'] = silhouette_score(embeddings, clusters)
        except:
            metrics['silhouette'] = 0
            print("Error calculating Silhouette Score")
    elif valid_clustering_no_noise:
        try:
            metrics['silhouette'] = silhouette_score(non_noise_embeddings, non_noise_clusters)
            print(f"Silhouette Score (excluding noise): {metrics['silhouette']:.4f}")
        except:
            metrics['silhouette'] = 0
            print("Error calculating Silhouette Score even without noise points")
    else:
        metrics['silhouette'] = 0
        print("Cannot calculate Silhouette Score: need at least 2 clusters and 2 samples per cluster")
    
    # 2. Calinski-Harabasz Index (higher is better)
    if valid_clustering:
        try:
            metrics['calinski_harabasz'] = calinski_harabasz_score(embeddings, clusters)
        except:
            metrics['calinski_harabasz'] = 0
            print("Error calculating Calinski-Harabasz Index")
    elif valid_clustering_no_noise:
        try:
            metrics['calinski_harabasz'] = calinski_harabasz_score(non_noise_embeddings, non_noise_clusters)
            print(f"Calinski-Harabasz Index (excluding noise): {metrics['calinski_harabasz']:.4f}")
        except:
            metrics['calinski_harabasz'] = 0
            print("Error calculating Calinski-Harabasz Index even without noise points")
    else:
        metrics['calinski_harabasz'] = 0
        print("Cannot calculate Calinski-Harabasz Index: need at least 2 clusters")
    
    # 3. Davies-Bouldin Index (lower is better)
    if valid_clustering:
        try:
            metrics['davies_bouldin'] = davies_bouldin_score(embeddings, clusters)
        except:
            metrics['davies_bouldin'] = float('inf')
            print("Error calculating Davies-Bouldin Index")
    elif valid_clustering_no_noise:
        try:
            metrics['davies_bouldin'] = davies_bouldin_score(non_noise_embeddings, non_noise_clusters)
            print(f"Davies-Bouldin Index (excluding noise): {metrics['davies_bouldin']:.4f}")
        except:
            metrics['davies_bouldin'] = float('inf')
            print("Error calculating Davies-Bouldin Index even without noise points")
    else:
        metrics['davies_bouldin'] = float('inf')
        print("Cannot calculate Davies-Bouldin Index: need at least 2 clusters")
    
    # Print all metrics
    print("\nClustering Evaluation Metrics:")
    print(f"Silhouette Score: {metrics['silhouette']:.4f} (higher is better, range: -1 to 1)")
    print(f"Calinski-Harabasz Index: {metrics['calinski_harabasz']:.2f} (higher is better)")
    print(f"Davies-Bouldin Index: {metrics['davies_bouldin']:.4f} (lower is better)")
    
    return metrics

# To integrate this with your existing code, modify the clustering functions
# to call evaluate_clusters and return all metrics, for example:

def kmeans_clustering_with_metrics(embeddings, n_clusters=5):
    """Perform KMeans clustering with multiple evaluation metrics."""
    print(f"Performing KMeans clustering with {n_clusters} clusters...")
    kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    clusters = kmeans.fit_predict(embeddings)
    
    # Evaluate using all metrics
    metrics = evaluate_clusters(embeddings, clusters)
    
    return clusters, metrics

def kmeans_clustering(embeddings, n_clusters=5):
    """Perform KMeans clustering."""
    print(f"Performing KMeans clustering with {n_clusters} clusters...")
    kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    clusters = kmeans.fit_predict(embeddings)
    
    # Calculate silhouette score
    silhouette = silhouette_score(embeddings, clusters) if len(set(clusters)) > 1 else 0
    print(f"KMeans Silhouette Score: {silhouette:.4f}")
    
    return clusters, silhouette

def dbscan_clustering(embeddings, eps=0.5, min_samples=5):
    """Perform DBSCAN clustering."""
    print(f"Performing DBSCAN clustering with eps={eps}, min_samples={min_samples}...")
    dbscan = DBSCAN(eps=eps, min_samples=min_samples, metric='cosine')
    clusters = dbscan.fit_predict(embeddings)
    
    # Count clusters (excluding noise points labeled as -1)
    n_clusters = len(set(clusters)) - (1 if -1 in clusters else 0)
    print(f"DBSCAN found {n_clusters} clusters and {list(clusters).count(-1)} noise points")
    
    # Calculate silhouette score if more than one cluster is found
    if n_clusters > 1 and -1 not in clusters:
        silhouette = silhouette_score(embeddings, clusters)
        print(f"DBSCAN Silhouette Score: {silhouette:.4f}")
    else:
        silhouette = 0
        print("Can't calculate silhouette score: insufficient clusters or presence of noise points")
    
    return clusters, silhouette

def spectral_clustering(embeddings, n_clusters=5):
    """Perform Spectral clustering."""
    print(f"Performing Spectral clustering with {n_clusters} clusters...")
    spectral = SpectralClustering(n_clusters=n_clusters, random_state=42, affinity='nearest_neighbors')
    clusters = spectral.fit_predict(embeddings)
    
    # Calculate silhouette score
    silhouette = silhouette_score(embeddings, clusters) if len(set(clusters)) > 1 else 0
    print(f"Spectral Clustering Silhouette Score: {silhouette:.4f}")
    
    return clusters, silhouette

def hierarchical_clustering(embeddings, n_clusters=5):
    """Perform Hierarchical clustering."""
    print("Performing Hierarchical clustering...")
    # Calculate the linkage matrix
    Z = linkage(embeddings, method='ward')
    
    # Plot dendrogram to show hierarchical structure (limited to 30 leaves for visibility)
    plt.figure(figsize=(10, 7))
    plt.title('Hierarchical Clustering Dendrogram (limited to 30 leaves)')
    dendrogram(
        Z,
        truncate_mode='lastp',  # show only the last p merged clusters
        p=30,  # show only the last p merged clusters
        leaf_rotation=90.,
        leaf_font_size=12.,
        show_contracted=True,  # to get a distribution impression in truncated branches
    )
    plt.savefig('hierarchical_dendrogram.png')
    
    # Extract clusters
    from scipy.cluster.hierarchy import fcluster
    clusters = fcluster(Z, n_clusters, criterion='maxclust')
    
    # Adjust cluster labels to start from 0 (for consistency with other methods)
    clusters = clusters - 1
    
    # Calculate silhouette score
    silhouette = silhouette_score(embeddings, clusters) if len(set(clusters)) > 1 else 0
    print(f"Hierarchical Clustering Silhouette Score: {silhouette:.4f}")
    
    return clusters, silhouette

def birch_clustering(embeddings, n_clusters=5):
    """Perform BIRCH clustering."""
    birch = Birch(n_clusters=n_clusters)
    clusters = birch.fit_predict(embeddings)
    silhouette = silhouette_score(embeddings, clusters) if len(set(clusters)) > 1 else 0
    return clusters, silhouette

def gaussian_mixture(embeddings, n_components=5):
    """Perform Gaussian Mixture Model clustering."""
    print(f"Performing Gaussian Mixture clustering with {n_components} components...")
    gmm = GaussianMixture(n_components=n_components, random_state=42)
    clusters = gmm.fit_predict(embeddings)
    silhouette = silhouette_score(embeddings, clusters) if len(set(clusters)) > 1 else 0
    print(f"GMM Silhouette Score: {silhouette:.4f}")
    return clusters, silhouette

def meanshift_clustering(embeddings):
    """Perform MeanShift clustering with bandwidth estimation."""
    print("Estimating bandwidth for MeanShift...")
    # Estimate bandwidth (or use a fixed value if this is too slow)
    bandwidth = estimate_bandwidth(embeddings, quantile=0.2, n_samples=500)
    print(f"Using bandwidth: {bandwidth}")
    
    meanshift = MeanShift(bandwidth=bandwidth, bin_seeding=True)
    clusters = meanshift.fit_predict(embeddings)
    n_clusters = len(set(clusters))
    print(f"MeanShift found {n_clusters} clusters")
    
    silhouette = silhouette_score(embeddings, clusters) if n_clusters > 1 else 0
    print(f"MeanShift Silhouette Score: {silhouette:.4f}")
    return clusters, silhouette

def hdbscan_clustering(embeddings, min_cluster_size=5):
    """Perform HDBSCAN clustering."""
    print(f"Performing HDBSCAN clustering with min_cluster_size={min_cluster_size}...")
    hdbscan = HDBSCAN(min_cluster_size=min_cluster_size, 
                      min_samples=1,
                      metric='euclidean',
                      cluster_selection_method='eom')
    clusters = hdbscan.fit_predict(embeddings)
    
    n_clusters = len(set(clusters)) - (1 if -1 in clusters else 0)
    print(f"HDBSCAN found {n_clusters} clusters and {list(clusters).count(-1)} noise points")
    
    # Calculate silhouette score if possible
    if n_clusters > 1 and -1 not in clusters:
        silhouette = silhouette_score(embeddings, clusters)
        print(f"HDBSCAN Silhouette Score: {silhouette:.4f}")
    else:
        # Try to calculate silhouette score without noise points
        non_noise_indices = [i for i, label in enumerate(clusters) if label != -1]
        if len(non_noise_indices) > 1 and len(set(clusters[non_noise_indices])) > 1:
            silhouette = silhouette_score(embeddings[non_noise_indices], clusters[non_noise_indices])
            print(f"HDBSCAN Silhouette Score (excluding noise): {silhouette:.4f}")
        else:
            silhouette = 0
            print("Can't calculate silhouette score for HDBSCAN")
    
    return clusters, silhouette


def create_embeddings_with_dim_reduction(prompts):
    """
    Create embeddings with dimensionality reduction.
    This function:
    1. Creates high-quality embeddings 
    2. Applies UMAP dimensionality reduction
    3. Returns both the original and reduced embeddings
    """
    import numpy as np
    from sentence_transformers import SentenceTransformer
    import umap  # You'll need to pip install umap-learn
    import re
    
    print("Creating embeddings with dimensionality reduction...")
    
    # Preprocess the text
    processed_prompts = []
    for prompt in prompts:
        # Convert to lowercase
        text = prompt.lower()
        # Remove special characters and digits
        text = re.sub(r'[^a-zA-Z\s]', '', text)
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        processed_prompts.append(text)
    
    # Create sentence embeddings
    try:
        print("Using Sentence-Transformers (paraphrase-mpnet-base-v2)...")
        model = SentenceTransformer('paraphrase-mpnet-base-v2')
        original_embeddings = model.encode(processed_prompts, show_progress_bar=True)
        print(f"Created embeddings with shape: {original_embeddings.shape}")
    except Exception as e:
        print(f"Sentence-Transformers failed: {str(e)}")
        # Fallback to TF-IDF with SVD
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.decomposition import TruncatedSVD
        
        vectorizer = TfidfVectorizer(max_features=1000, ngram_range=(1, 2), stop_words='english')
        tfidf_matrix = vectorizer.fit_transform(processed_prompts)
        
        svd = TruncatedSVD(n_components=min(300, tfidf_matrix.shape[1]-1))
        original_embeddings = svd.fit_transform(tfidf_matrix)
        print(f"Created TF-IDF+SVD embeddings with shape: {original_embeddings.shape}")
    
    # Apply UMAP dimensionality reduction
    try:
        print("Applying UMAP dimensionality reduction...")
        reducer = umap.UMAP(
            n_components=50,          # Final dimensionality
            n_neighbors=15,           # Local neighborhood size
            min_dist=0.1,             # Minimum distance between points
            metric='cosine',          # Distance metric
            random_state=42
        )
        
        reduced_embeddings = reducer.fit_transform(original_embeddings)
        print(f"Reduced embedding shape: {reduced_embeddings.shape}")
        
        return original_embeddings, reduced_embeddings, reducer
    except Exception as e:
        print(f"UMAP reduction failed: {str(e)}")
        return original_embeddings, original_embeddings, None

def hdbscan_with_umap(embeddings, prompts, min_cluster_size=5, min_samples=1):
    """
    Perform HDBSCAN clustering with UMAP dimensionality reduction.
    
    Parameters:
    -----------
    embeddings : array-like
        The original embeddings
    prompts : list
        Original text prompts
    min_cluster_size : int
        Minimum number of points to form a cluster
    min_samples : int
        Number of samples in a neighborhood for a point to be a core point
        
    Returns:
    --------
    tuple
        (clusters, metrics)
    """
    import umap
    from hdbscan import HDBSCAN
    
    print("\n=== HDBSCAN with UMAP Dimensionality Reduction ===")
    
    try:
        # Apply UMAP for dimensionality reduction
        print("Applying UMAP dimensionality reduction before HDBSCAN...")
        reducer = umap.UMAP(
            n_components=50,
            n_neighbors=15,
            min_dist=0.1,
            metric='cosine',
            random_state=42
        )
        reduced_embeddings = reducer.fit_transform(embeddings)
        print(f"Reduced embedding shape: {reduced_embeddings.shape}")
        
        # Apply HDBSCAN on the reduced space
        print(f"Performing HDBSCAN clustering with min_cluster_size={min_cluster_size}, min_samples={min_samples}...")
        hdbscan = HDBSCAN(
            min_cluster_size=min_cluster_size,
            min_samples=min_samples,
            metric='euclidean',
            cluster_selection_method='eom'
        )
        clusters = hdbscan.fit_predict(reduced_embeddings)
        
        n_clusters = len(set(clusters)) - (1 if -1 in clusters else 0)
        print(f"HDBSCAN found {n_clusters} clusters and {list(clusters).count(-1)} noise points")
        
        # Calculate metrics
        metrics = evaluate_clusters(embeddings, clusters)
        
        # Visualize and analyze clusters
        visualize_clusters(reduced_embeddings, clusters, "HDBSCAN+UMAP")
        analyze_clusters(prompts, clusters, "HDBSCAN+UMAP")
        
        return clusters, metrics, reduced_embeddings
    except Exception as e:
        print(f"HDBSCAN with UMAP failed: {str(e)}")
        return None, None, None

def optimized_hdbscan(embeddings, prompts, min_sizes=[5, 10, 15], min_samples=[1, 2, 5]):
    """
    Find optimal HDBSCAN parameters by testing different combinations.
    
    Parameters:
    -----------
    embeddings : array-like
        The embedding vectors to cluster
    prompts : list
        Original text prompts
    min_sizes : list
        List of min_cluster_size values to try
    min_samples : list
        List of min_samples values to try
        
    Returns:
    --------
    tuple
        (best_clusters, best_metrics, best_params)
    """
    from hdbscan import HDBSCAN
    import numpy as np
    
    print("\n=== Optimizing HDBSCAN Parameters ===")
    
    best_score = -1
    best_clusters = None
    best_metrics = None
    best_params = None
    
    for min_cluster_size in min_sizes:
        for min_sample in min_samples:
            print(f"Testing HDBSCAN with min_cluster_size={min_cluster_size}, min_samples={min_sample}...")
            
            hdbscan = HDBSCAN(
                min_cluster_size=min_cluster_size,
                min_samples=min_sample,
                metric='euclidean',
                cluster_selection_method='eom',
                cluster_selection_epsilon=0.0,
                alpha=1.0
            )
            
            clusters = hdbscan.fit_predict(embeddings)
            
            # Get counts
            n_clusters = len(set(clusters)) - (1 if -1 in clusters else 0)
            n_noise = list(clusters).count(-1)
            
            print(f"Found {n_clusters} clusters and {n_noise} noise points")
            
            # Skip if only noise points or a single cluster
            if n_clusters <= 1:
                print("Skipping: insufficient clusters")
                continue
                
            # Calculate metrics
            metrics = evaluate_clusters(embeddings, clusters)
            
            # Use silhouette score as the primary metric
            score = metrics['silhouette']
            
            print(f"Silhouette Score: {score:.4f}")
            
            if score > best_score:
                best_score = score
                best_clusters = clusters
                best_metrics = metrics
                best_params = (min_cluster_size, min_sample)
    
    if best_params:
        print(f"\nBest HDBSCAN parameters: min_cluster_size={best_params[0]}, min_samples={best_params[1]}")
        print(f"Best silhouette score: {best_score:.4f}")
        
        # Visualize and analyze the best clustering
        visualize_clusters(embeddings, best_clusters, f"HDBSCAN (optimized)")
        analyze_clusters(prompts, best_clusters, f"HDBSCAN (optimized)")
    else:
        print("Could not find a good parameter combination for HDBSCAN")
    
    return best_clusters, best_metrics, best_params

def two_stage_clustering(embeddings, prompts):
    """
    Perform two-stage clustering:
    1. Use HDBSCAN to find core clusters and identify noise points
    2. Use GMM to assign noise points to clusters
    
    Parameters:
    -----------
    embeddings : array-like
        The embedding vectors to cluster
    prompts : list
        The original text prompts
        
    Returns:
    --------
    tuple
        (clusters, metrics)
    """
    from hdbscan import HDBSCAN
    from sklearn.mixture import GaussianMixture
    import numpy as np
    
    print("\n=== Two-Stage Clustering (HDBSCAN + GMM) ===")
    
    # Stage 1: Use HDBSCAN to identify core clusters and noise
    print("Stage 1: HDBSCAN clustering...")
    hdbscan = HDBSCAN(
        min_cluster_size=10,
        min_samples=2,
        metric='euclidean',
        cluster_selection_method='eom'
    )
    hdbscan_clusters = hdbscan.fit_predict(embeddings)
    
    n_clusters = len(set(hdbscan_clusters)) - (1 if -1 in hdbscan_clusters else 0)
    n_noise = list(hdbscan_clusters).count(-1)
    
    print(f"HDBSCAN found {n_clusters} clusters and {n_noise} noise points")
    
    # If HDBSCAN didn't find any noise points or clusters, return as is
    if n_noise == 0 or n_clusters == 0:
        print("No noise points or no clusters found. Skipping stage 2.")
        metrics = evaluate_clusters(embeddings, hdbscan_clusters)
        return hdbscan_clusters, metrics
    
    # Create a copy of the clusters
    clusters = np.copy(hdbscan_clusters)
    
    # Stage 2: For noise points, use GMM to assign them to clusters
    print("Stage 2: Assigning noise points using GMM...")
    
    # Get indices of noise points
    noise_indices = np.where(clusters == -1)[0]
    
    # Get the noise point embeddings
    noise_embeddings = embeddings[noise_indices]
    
    # Fit GMM to assign noise points
    gmm = GaussianMixture(n_components=n_clusters, random_state=42)
    noise_clusters = gmm.fit_predict(noise_embeddings)
    
    # Assign new cluster IDs to noise points
    for i, idx in enumerate(noise_indices):
        clusters[idx] = noise_clusters[i]
    
    # Calculate metrics for the combined clustering
    metrics = evaluate_clusters(embeddings, clusters)
    
    # Visualize and analyze the results
    visualize_clusters(embeddings, clusters, "Two-Stage (HDBSCAN+GMM)")
    analyze_clusters(prompts, clusters, "Two-Stage (HDBSCAN+GMM)")
    
    return clusters, metrics



def visualize_clusters(embeddings, clusters, method_name):
    """Visualize clusters using t-SNE."""
    # Reduce dimensionality for visualization
    tsne = TSNE(n_components=2, random_state=42, perplexity=30)
    reduced_embeddings = tsne.fit_transform(embeddings)
    
    # Create a DataFrame for plotting
    df_plot = pd.DataFrame({
        'x': reduced_embeddings[:, 0],
        'y': reduced_embeddings[:, 1],
        'cluster': clusters
    })
    
    # Plot
    plt.figure(figsize=(10, 8))
    
    # Handle potential noise points (-1) in DBSCAN
    if -1 in clusters:
        noise_points = df_plot[df_plot['cluster'] == -1]
        plt.scatter(noise_points['x'], noise_points['y'], c='black', marker='x', s=50, label='Noise')
        
    # Plot clusters
    non_noise = df_plot[df_plot['cluster'] != -1]
    scatter = plt.scatter(
        non_noise['x'], 
        non_noise['y'],
        c=non_noise['cluster'], 
        cmap='viridis', 
        s=50, 
        alpha=0.8
    )
    
    plt.title(f'Cluster Visualization - {method_name}', fontsize=15)
    plt.legend(*scatter.legend_elements(), title="Clusters")
    plt.xlabel('t-SNE dimension 1')
    plt.ylabel('t-SNE dimension 2')
    plt.savefig(f'cluster_visualization_{method_name}.png')

def analyze_clusters(prompts, clusters, method_name, n_examples=3):
    """Analyze cluster contents."""
    # Count number of clusters
    unique_clusters = set(clusters)
    n_clusters = len(unique_clusters)
    
    print(f"\n{method_name} - Analysis of {n_clusters} clusters:")
    
    results = {}
    
    for cluster_id in sorted(unique_clusters):
        # Get prompts in this cluster
        cluster_prompts = [prompts[i] for i in range(len(prompts)) if clusters[i] == cluster_id]
        
        # Get sample prompts from this cluster
        sample_size = min(n_examples, len(cluster_prompts))
        samples = random.sample(cluster_prompts, sample_size)
        
        # Identify common words or patterns (simple approach)
        all_words = []
        for prompt in cluster_prompts:
            words = re.findall(r'\b\w+\b', prompt.lower())
            all_words.extend(words)
        
        # Count word frequencies
        from collections import Counter
        word_counts = Counter(all_words)
        
        # Filter out common words/stopwords (simple approach)
        stopwords = {'a', 'an', 'the', 'in', 'on', 'at', 'by', 'for', 'of', 'to', 'and', 'with'}
        common_words = [word for word, count in word_counts.most_common(10) if word not in stopwords]
        
        # Store results
        results[cluster_id] = {
            'size': len(cluster_prompts),
            'samples': samples,
            'common_words': common_words[:5]  # Top 5 common words
        }
        
        # Print cluster info
        label = "Noise" if cluster_id == -1 else f"Cluster {cluster_id}"
        print(f"\n{label} - {len(cluster_prompts)} prompts")
        print(f"Common words: {', '.join(common_words[:5])}")
        print("Examples:")
        for i, sample in enumerate(samples, 1):
            print(f"  {i}. {sample}")
    
    return results

def evaluate_clustering_methods(embeddings, prompts):
    """Evaluate different clustering methods and their parameters using multiple metrics."""
    results = {}
    
    # Try different KMeans cluster counts
    kmeans_results = {}
    for n_clusters in [3, 5, 7, 10]:
        print(f"\n--- KMeans with {n_clusters} clusters ---")
        kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
        clusters = kmeans.fit_predict(embeddings)
        metrics = evaluate_clusters(embeddings, clusters)
        kmeans_results[n_clusters] = {
            'clusters': clusters, 
            'metrics': metrics
        }
    
    # Get best KMeans result based on silhouette score
    best_kmeans_n = max(kmeans_results.keys(), key=lambda x: kmeans_results[x]['metrics']['silhouette'])
    best_kmeans = kmeans_results[best_kmeans_n]
    print(f"\nBest KMeans model has {best_kmeans_n} clusters")
    visualize_clusters(embeddings, best_kmeans['clusters'], f"KMeans (k={best_kmeans_n})")
    analyze_clusters(prompts, best_kmeans['clusters'], f"KMeans (k={best_kmeans_n})")
    results['kmeans'] = best_kmeans
    
    # Try Spectral clustering
    print("\n--- Spectral Clustering ---")
    spectral = SpectralClustering(n_clusters=5, random_state=42, affinity='nearest_neighbors')
    spectral_clusters = spectral.fit_predict(embeddings)
    spectral_metrics = evaluate_clusters(embeddings, spectral_clusters)
    visualize_clusters(embeddings, spectral_clusters, "Spectral Clustering")
    analyze_clusters(prompts, spectral_clusters, "Spectral Clustering")
    results['spectral'] = {'clusters': spectral_clusters, 'metrics': spectral_metrics}
    
    # Try Hierarchical clustering
    print("\n--- Hierarchical Clustering ---")
    # Calculate the linkage matrix
    Z = linkage(embeddings, method='ward')
    
    # Plot dendrogram
    plt.figure(figsize=(10, 7))
    plt.title('Hierarchical Clustering Dendrogram (limited to 30 leaves)')
    dendrogram(
        Z,
        truncate_mode='lastp',
        p=30,
        leaf_rotation=90.,
        leaf_font_size=12.,
        show_contracted=True,
    )
    plt.savefig('hierarchical_dendrogram.png')
    
    # Extract clusters
    from scipy.cluster.hierarchy import fcluster
    hier_clusters = fcluster(Z, 5, criterion='maxclust') - 1  # Adjust to start from 0
    hier_metrics = evaluate_clusters(embeddings, hier_clusters)
    visualize_clusters(embeddings, hier_clusters, "Hierarchical Clustering")
    analyze_clusters(prompts, hier_clusters, "Hierarchical Clustering")
    results['hierarchical'] = {'clusters': hier_clusters, 'metrics': hier_metrics}
    
    # Try BIRCH clustering
    print("\n--- BIRCH Clustering ---")
    birch = Birch(n_clusters=5)
    birch_clusters = birch.fit_predict(embeddings)
    birch_metrics = evaluate_clusters(embeddings, birch_clusters)
    visualize_clusters(embeddings, birch_clusters, "BIRCH Clustering")
    analyze_clusters(prompts, birch_clusters, "BIRCH Clustering")
    results['birch'] = {'clusters': birch_clusters, 'metrics': birch_metrics}
    
    # Try Gaussian Mixture Model
    print("\n--- Gaussian Mixture Model ---")
    gmm = GaussianMixture(n_components=5, random_state=42)
    gmm_clusters = gmm.fit_predict(embeddings)
    gmm_metrics = evaluate_clusters(embeddings, gmm_clusters)
    visualize_clusters(embeddings, gmm_clusters, "Gaussian Mixture")
    analyze_clusters(prompts, gmm_clusters, "Gaussian Mixture")
    results['gmm'] = {'clusters': gmm_clusters, 'metrics': gmm_metrics}
    
    # Try HDBSCAN
    print("\n--- HDBSCAN Clustering ---")
    hdbscan = HDBSCAN(min_cluster_size=5, min_samples=1, metric='euclidean', cluster_selection_method='eom')
    hdbscan_clusters = hdbscan.fit_predict(embeddings)
    hdbscan_metrics = evaluate_clusters(embeddings, hdbscan_clusters)
    visualize_clusters(embeddings, hdbscan_clusters, "HDBSCAN")
    analyze_clusters(prompts, hdbscan_clusters, "HDBSCAN")
    results['hdbscan'] = {'clusters': hdbscan_clusters, 'metrics': hdbscan_metrics}
    
    # Compare metrics across all methods
    print("\n=== Clustering Methods Comparison ===")
    print("\nSilhouette Score (higher is better):")
    for method, data in results.items():
        print(f"{method.ljust(12)}: {data['metrics']['silhouette']:.4f}")
    
    print("\nCalinski-Harabasz Index (higher is better):")
    for method, data in results.items():
        print(f"{method.ljust(12)}: {data['metrics']['calinski_harabasz']:.2f}")
    
    print("\nDavies-Bouldin Index (lower is better):")
    for method, data in results.items():
        print(f"{method.ljust(12)}: {data['metrics']['davies_bouldin']:.4f}")
    
    # Find best method for each metric
    best_silhouette = max(results.items(), key=lambda x: x[1]['metrics']['silhouette'])
    best_ch = max(results.items(), key=lambda x: x[1]['metrics']['calinski_harabasz'])
    best_db = min(results.items(), key=lambda x: x[1]['metrics']['davies_bouldin'])
    
    print("\n=== Best Methods ===")
    print(f"Best Silhouette Score: {best_silhouette[0]} ({best_silhouette[1]['metrics']['silhouette']:.4f})")
    print(f"Best Calinski-Harabasz Index: {best_ch[0]} ({best_ch[1]['metrics']['calinski_harabasz']:.2f})")
    print(f"Best Davies-Bouldin Index: {best_db[0]} ({best_db[1]['metrics']['davies_bouldin']:.4f})")
    
    return results


def main():
    # Load and prepare dataset
    primary_prompts, satellite_prompts, df = load_dataset("processed_prompt.csv")
    
    # Create embeddings
    embeddings = create_embeddings_enhanced(primary_prompts)
    
    # Evaluate different clustering methods
    results = evaluate_clustering_methods(embeddings, primary_prompts)
    
    print("\nClustering analysis complete. Visualizations saved to current directory.")

def evaluate_clustering_methods_with_fuzzy(embeddings, prompts):
    """Evaluate different clustering methods including fuzzy clustering."""
    results = {}
    
    # Add fuzzy clustering with GMM
    print("\n=== Fuzzy Clustering with GMM ===")
    gmm_hard_clusters, gmm_probs, gmm_fuzzy_assignments, gmm_metrics = fuzzy_clustering_gmm(
        embeddings, n_clusters=5, threshold=0.2
    )
    
    # Visualize fuzzy GMM results
    visualize_fuzzy_clustering(
        embeddings, gmm_fuzzy_assignments, probabilities=gmm_probs, method="GMM"
    )
    
    # Analyze fuzzy GMM clusters
    analyze_fuzzy_clusters(prompts, gmm_fuzzy_assignments, probabilities=gmm_probs)
    
    # Add to results using hard clusters for comparison with other methods
    results['fuzzy_gmm'] = {
        'clusters': gmm_hard_clusters,
        'metrics': gmm_metrics,
        'fuzzy_assignments': gmm_fuzzy_assignments,
        'probabilities': gmm_probs
    }
    
    # Add fuzzy clustering with KMeans+Similarity
    print("\n=== Fuzzy Clustering with KMeans+Similarity ===")
    kmeans_hard_clusters, kmeans_sims, kmeans_fuzzy_assignments, kmeans_metrics = fuzzy_clustering_kmeans(
        embeddings, n_clusters=5, threshold=0.75
    )
    
    # Visualize fuzzy KMeans results
    visualize_fuzzy_clustering(
        embeddings, kmeans_fuzzy_assignments, method="KMeans+Similarity"
    )
    
    # Analyze fuzzy KMeans clusters
    analyze_fuzzy_clusters(prompts, kmeans_fuzzy_assignments)
    
    # Add to results using hard clusters for comparison with other methods
    results['fuzzy_kmeans'] = {
        'clusters': kmeans_hard_clusters,
        'metrics': kmeans_metrics,
        'fuzzy_assignments': kmeans_fuzzy_assignments,
        'similarities': kmeans_sims
    }
    
    # Run regular clustering methods as before...
    # (Include your existing clustering code here)
    
    # Compare metrics across all methods
    print("\n=== Clustering Methods Comparison ===")
    print("\nSilhouette Score (higher is better):")
    for method, data in results.items():
        print(f"{method.ljust(15)}: {data['metrics']['silhouette']:.4f}")
    
    return results

def main_with_fuzzy():
    """Main function that includes fuzzy clustering."""
    # Load and prepare dataset
    primary_prompts, satellite_prompts, df = load_dataset("processed_prompt.csv")
    
    # Create embeddings
    embeddings = create_embeddings_enhanced(primary_prompts)
    
    # Evaluate different clustering methods including fuzzy clustering
    results = evaluate_clustering_methods_with_fuzzy(embeddings, primary_prompts)
    
    print("\nClustering analysis complete. Visualizations saved to current directory.")

# Example: How to visualize the overlap between two specific clusters
def visualize_cluster_overlap(prompts, fuzzy_assignments, cluster1, cluster2):
    """
    Visualize the overlap between two specific clusters.
    
    Parameters:
    -----------
    prompts : list
        The text prompts
    fuzzy_assignments : list of lists
        Fuzzy cluster assignments for each point
    cluster1, cluster2 : int
        The two cluster IDs to compare
    """
    # Get prompts in each cluster
    in_cluster1 = [i for i, clusters in enumerate(fuzzy_assignments) if cluster1 in clusters]
    in_cluster2 = [i for i, clusters in enumerate(fuzzy_assignments) if cluster2 in clusters]
    in_both = [i for i in in_cluster1 if i in in_cluster2]
    
    print(f"\nOverlap between Cluster {cluster1} and Cluster {cluster2}:")
    print(f"Cluster {cluster1}: {len(in_cluster1)} prompts")
    print(f"Cluster {cluster2}: {len(in_cluster2)} prompts")
    print(f"In both clusters: {len(in_both)} prompts")
    print(f"Overlap percentage: {len(in_both)/len(in_cluster1)*100:.1f}% of Cluster {cluster1}")
    print(f"Overlap percentage: {len(in_both)/len(in_cluster2)*100:.1f}% of Cluster {cluster2}")
    
    # Show examples of prompts in both clusters
    print("\nExamples of prompts in both clusters:")
    for i in in_both[:5]:  # Show up to 5 examples
        print(f"  - {prompts[i]}")

# Example: Assign Topics to Fuzzy Clusters
def assign_topics_to_fuzzy_clusters(prompts, fuzzy_assignments, n_clusters):
    """
    Assign descriptive topics to each cluster based on NMF topic modeling.
    
    Parameters:
    -----------
    prompts : list
        The text prompts
    fuzzy_assignments : list of lists
        Fuzzy cluster assignments for each point
    n_clusters : int
        Number of clusters
    
    Returns:
    --------
    list
        List of topic descriptions for each cluster
    """
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.decomposition import NMF
    
    topics = []
    
    for cluster_id in range(n_clusters):
        # Get prompts in this cluster
        cluster_prompts = [prompts[i] for i, clusters in enumerate(fuzzy_assignments) 
                          if cluster_id in clusters]
        
        if len(cluster_prompts) < 5:
            topics.append(f"Cluster {cluster_id} (too small for topic modeling)")
            continue
        
        # Vectorize the text
        vectorizer = TfidfVectorizer(max_features=1000, 
                                    stop_words='english', 
                                    ngram_range=(1, 2))
        X = vectorizer.fit_transform(cluster_prompts)
        
        # Apply NMF for topic modeling
        nmf = NMF(n_components=1, random_state=42)
        nmf.fit(X)
        
        # Get top words for the topic
        feature_names = vectorizer.get_feature_names_out()
        top_words_idx = nmf.components_[0].argsort()[:-11:-1]
        top_words = [feature_names[i] for i in top_words_idx]
        
        # Create topic description
        topic_desc = f"Cluster {cluster_id}: {' '.join(top_words[:5])}"
        topics.append(topic_desc)
        
        print(topic_desc)
    
    return topics

def evaluate_clustering_with_dim_reduction(embeddings, prompts):
    """
    Evaluate clustering methods with dimensionality reduction.
    """
    results = {}
    
    # First, apply UMAP dimensionality reduction
    try:
        import umap
        print("\n=== Applying UMAP Dimensionality Reduction ===")
        reducer = umap.UMAP(
            n_components=50,
            n_neighbors=15,
            min_dist=0.1,
            metric='cosine',
            random_state=42
        )
        reduced_embeddings = reducer.fit_transform(embeddings)
        print(f"Reduced embedding shape: {reduced_embeddings.shape}")
    except Exception as e:
        print(f"UMAP reduction failed: {str(e)}")
        print("Skipping dimensionality reduction evaluations")
        return {}
    
    # HDBSCAN on reduced embeddings
    print("\n--- HDBSCAN with UMAP ---")
    hdbscan = HDBSCAN(min_cluster_size=5, min_samples=1, metric='euclidean', cluster_selection_method='eom')
    hdbscan_clusters = hdbscan.fit_predict(reduced_embeddings)
    hdbscan_metrics = evaluate_clusters(embeddings, hdbscan_clusters)
    visualize_clusters(reduced_embeddings, hdbscan_clusters, "HDBSCAN+UMAP")
    analyze_clusters(prompts, hdbscan_clusters, "HDBSCAN+UMAP")
    results['hdbscan_umap'] = {'clusters': hdbscan_clusters, 'metrics': hdbscan_metrics}
    
    # KMeans on reduced embeddings
    print("\n--- KMeans with UMAP ---")
    kmeans = KMeans(n_clusters=5, random_state=42, n_init=10)
    kmeans_clusters = kmeans.fit_predict(reduced_embeddings)
    kmeans_metrics = evaluate_clusters(embeddings, kmeans_clusters)
    visualize_clusters(reduced_embeddings, kmeans_clusters, "KMeans+UMAP")
    analyze_clusters(prompts, kmeans_clusters, "KMeans+UMAP")
    results['kmeans_umap'] = {'clusters': kmeans_clusters, 'metrics': kmeans_metrics}
    
    # Optimized HDBSCAN
    best_clusters, best_metrics, best_params = optimized_hdbscan(
        reduced_embeddings, prompts, 
        min_sizes=[5, 10, 15], 
        min_samples=[1, 2, 5]
    )
    
    if best_clusters is not None:
        results['optimized_hdbscan'] = {'clusters': best_clusters, 'metrics': best_metrics}
    
    # Two-stage clustering
    two_stage_clusters, two_stage_metrics = two_stage_clustering(reduced_embeddings, prompts)
    results['two_stage'] = {'clusters': two_stage_clusters, 'metrics': two_stage_metrics}
    
    # Compare metrics across all methods
    print("\n=== Dimensionality Reduction Methods Comparison ===")
    print("\nSilhouette Score (higher is better):")
    for method, data in results.items():
        print(f"{method.ljust(20)}: {data['metrics']['silhouette']:.4f}")
    
    print("\nCalinski-Harabasz Index (higher is better):")
    for method, data in results.items():
        print(f"{method.ljust(20)}: {data['metrics']['calinski_harabasz']:.2f}")
    
    print("\nDavies-Bouldin Index (lower is better):")
    for method, data in results.items():
        print(f"{method.ljust(20)}: {data['metrics']['davies_bouldin']:.4f}")
    
    # Find best method for each metric
    if results:
        best_silhouette = max(results.items(), key=lambda x: x[1]['metrics']['silhouette'])
        best_ch = max(results.items(), key=lambda x: x[1]['metrics']['calinski_harabasz'])
        best_db = min(results.items(), key=lambda x: x[1]['metrics']['davies_bouldin'])
        
        print("\n=== Best Dimensionality Reduction Methods ===")
        print(f"Best Silhouette Score: {best_silhouette[0]} ({best_silhouette[1]['metrics']['silhouette']:.4f})")
        print(f"Best Calinski-Harabasz Index: {best_ch[0]} ({best_ch[1]['metrics']['calinski_harabasz']:.2f})")
        print(f"Best Davies-Bouldin Index: {best_db[0]} ({best_db[1]['metrics']['davies_bouldin']:.4f})")
    
    return results

def main_with_dim_reduction():
    """Main function with dimensionality reduction evaluations."""
    # Load and prepare dataset
    primary_prompts, satellite_prompts, df = load_dataset("processed_prompt.csv")
    
    # Create embeddings
    print("\n=== Creating Embeddings ===")
    embeddings = create_embeddings_enhanced(primary_prompts)
    
    # Evaluate standard clustering methods
    print("\n=== Standard Clustering Methods ===")
    standard_results = evaluate_clustering_methods(embeddings, primary_prompts)
    
    # Evaluate clustering with dimensionality reduction
    print("\n=== Clustering with Dimensionality Reduction ===")
    dim_reduction_results = evaluate_clustering_with_dim_reduction(embeddings, primary_prompts)
    
    # Compare best methods from both approaches
    if standard_results and dim_reduction_results:
        print("\n=== Comparing Best Methods Across All Approaches ===")
        
        all_silhouette_scores = []
        for method, data in standard_results.items():
            all_silhouette_scores.append((f"standard_{method}", data['metrics']['silhouette']))
        
        for method, data in dim_reduction_results.items():
            all_silhouette_scores.append((f"dim_reduction_{method}", data['metrics']['silhouette']))
        
        all_silhouette_scores.sort(key=lambda x: x[1], reverse=True)
        
        print("\nTop 5 Methods by Silhouette Score:")
        for i, (method, score) in enumerate(all_silhouette_scores[:5]):
            print(f"{i+1}. {method.ljust(25)}: {score:.4f}")
    
    print("\nClustering analysis complete. Visualizations saved to current directory.")
    
def evaluate_hdbscan_umap_semantic_quality(embeddings, clusters, prompts):
    """
    Comprehensive semantic evaluation of HDBSCAN+UMAP clustering results.
    
    Parameters:
    -----------
    embeddings : array-like
        The original embeddings (before UMAP reduction)
    clusters : array-like
        The cluster assignments from HDBSCAN
    prompts : list
        The original text prompts
        
    Returns:
    --------
    dict
        Dictionary of evaluation metrics
    """
    from sklearn.metrics.pairwise import cosine_similarity
    import numpy as np
    import matplotlib.pyplot as plt
    import seaborn as sns
    from collections import Counter
    
    print("\n=== Semantic Evaluation of HDBSCAN+UMAP Clustering ===")
    
    # Get unique clusters
    unique_clusters = sorted(set(clusters))
    n_clusters = len(unique_clusters) - (1 if -1 in unique_clusters else 0)
    noise_count = list(clusters).count(-1) if -1 in unique_clusters else 0
    
    print(f"Number of clusters: {n_clusters}")
    print(f"Number of noise points: {noise_count} ({noise_count / len(prompts):.1%} of total)")
    
    results = {}
    
    # 1. Calculate full similarity matrix
    similarity_matrix = cosine_similarity(embeddings)
    np.fill_diagonal(similarity_matrix, 0)  # Remove self-similarity
    
    # 2. Within-cluster cohesion (average pairwise similarity within clusters)
    cohesion_scores = {}
    
    for cluster_id in unique_clusters:
        if cluster_id == -1:  # Skip noise cluster
            continue
            
        # Get indices for this cluster
        indices = [i for i, c in enumerate(clusters) if c == cluster_id]
        
        if len(indices) < 2:
            cohesion_scores[cluster_id] = np.nan
            continue
        
        # Calculate average similarity within cluster
        cluster_similarities = []
        for i, idx1 in enumerate(indices):
            for idx2 in indices[i+1:]:
                cluster_similarities.append(similarity_matrix[idx1, idx2])
        
        cohesion_scores[cluster_id] = np.mean(cluster_similarities)
    
    # 3. Between-cluster separation (average similarity between clusters)
    separation_scores = {}
    
    for cluster_i in unique_clusters:
        if cluster_i == -1:  # Skip noise cluster
            continue
            
        indices_i = [idx for idx, c in enumerate(clusters) if c == cluster_i]
        
        for cluster_j in unique_clusters:
            if cluster_j == -1 or cluster_i >= cluster_j:
                continue
                
            indices_j = [idx for idx, c in enumerate(clusters) if c == cluster_j]
            
            # Calculate all pairwise similarities between clusters
            cross_similarities = []
            for idx1 in indices_i:
                for idx2 in indices_j:
                    cross_similarities.append(similarity_matrix[idx1, idx2])
            
            if cross_similarities:
                separation_scores[(cluster_i, cluster_j)] = np.mean(cross_similarities)
    
    # 4. Silhouette-like measure using semantic similarity
    semantic_silhouette_scores = []
    
    for i, cluster_i in enumerate(clusters):
        if cluster_i == -1:  # Skip noise points
            semantic_silhouette_scores.append(np.nan)
            continue
        
        # Get all similarities with points in same cluster
        same_cluster_indices = [j for j, c in enumerate(clusters) if c == cluster_i and j != i]
        
        if not same_cluster_indices:
            semantic_silhouette_scores.append(np.nan)
            continue
            
        a_i = np.mean([similarity_matrix[i, j] for j in same_cluster_indices])
        
        # Get all similarities with points in other clusters
        other_clusters_similarities = {}
        for cluster_j in unique_clusters:
            if cluster_j == -1 or cluster_j == cluster_i:
                continue
                
            other_cluster_indices = [j for j, c in enumerate(clusters) if c == cluster_j]
            
            if other_cluster_indices:
                other_clusters_similarities[cluster_j] = np.mean([similarity_matrix[i, j] for j in other_cluster_indices])
        
        if not other_clusters_similarities:
            semantic_silhouette_scores.append(np.nan)
            continue
            
        b_i = max(other_clusters_similarities.values())
        
        # Calculate semantic silhouette score
        s_i = (a_i - b_i) / max(a_i, b_i)
        semantic_silhouette_scores.append(s_i)
    
    # 5. Find most central/representative prompts for each cluster
    central_prompts = {}
    
    for cluster_id in unique_clusters:
        if cluster_id == -1:  # Skip noise cluster
            continue
            
        indices = [i for i, c in enumerate(clusters) if c == cluster_id]
        
        if not indices:
            continue
            
        # Average similarity to all other points in cluster
        avg_similarities = []
        for idx in indices:
            other_indices = [i for i in indices if i != idx]
            if other_indices:
                avg_sim = np.mean([similarity_matrix[idx, i] for i in other_indices])
                avg_similarities.append((idx, avg_sim))
        
        if avg_similarities:
            # Get top 3 most central prompts
            central_indices = sorted(avg_similarities, key=lambda x: x[1], reverse=True)[:3]
            central_prompts[cluster_id] = [(prompts[idx], sim) for idx, sim in central_indices]
    
    # Calculate aggregate metrics
    results['avg_cohesion'] = np.nanmean(list(cohesion_scores.values()))
    results['avg_separation'] = np.nanmean(list(separation_scores.values()))
    results['semantic_silhouette'] = np.nanmean(semantic_silhouette_scores)
    results['cohesion_scores'] = cohesion_scores
    results['separation_scores'] = separation_scores
    results['central_prompts'] = central_prompts
    
    # Print summary results
    print("\nSemantic Evaluation Results:")
    print(f"Average within-cluster cohesion: {results['avg_cohesion']:.4f} (higher is better)")
    print(f"Average between-cluster separation: {results['avg_separation']:.4f} (lower is better)")
    print(f"Semantic silhouette score: {results['semantic_silhouette']:.4f} (higher is better)")
    
    # Calculate separation/cohesion ratio
    if results['avg_cohesion'] > 0:
        sep_coh_ratio = results['avg_separation'] / results['avg_cohesion']
        results['separation_cohesion_ratio'] = sep_coh_ratio
        print(f"Separation/cohesion ratio: {sep_coh_ratio:.4f} (lower is better)")
    
    # Plot cluster cohesion
    plt.figure(figsize=(12, 6))
    cluster_sizes = {c: list(clusters).count(c) for c in unique_clusters if c != -1}
    
    # Sort by cluster size
    sorted_clusters = sorted([(c, cluster_sizes[c]) for c in cluster_sizes], key=lambda x: x[1], reverse=True)
    sorted_cluster_ids = [c[0] for c in sorted_clusters]
    
    cohesion_values = [cohesion_scores.get(c, 0) for c in sorted_cluster_ids]
    cluster_labels = [f"Cluster {c}\n(n={cluster_sizes[c]})" for c in sorted_cluster_ids]
    
    plt.bar(range(len(sorted_cluster_ids)), cohesion_values)
    plt.xticks(range(len(sorted_cluster_ids)), cluster_labels, rotation=45, ha='right')
    plt.title("Semantic Cohesion by Cluster")
    plt.ylabel("Average Semantic Similarity")
    plt.tight_layout()
    plt.savefig("hdbscan_umap_cluster_cohesion.png")
    
    # Print most representative prompts for each cluster
    print("\nMost Representative Prompts by Cluster:")
    for cluster_id in sorted(central_prompts.keys()):
        print(f"\nCluster {cluster_id} (n={list(clusters).count(cluster_id)}):")
        for i, (prompt, sim) in enumerate(central_prompts[cluster_id]):
            print(f"  {i+1}. {prompt} (centrality: {sim:.4f})")
    
    return results

def visualize_semantic_clusters(embeddings, clusters, prompts, method="HDBSCAN+UMAP"):
    """
    Create enhanced visualization of clusters with semantic insights.
    
    Parameters:
    -----------
    embeddings : array-like
        Original embeddings
    clusters : array-like
        Cluster assignments
    prompts : list
        Original text prompts
    method : str
        Method name for plot title
    """
    import numpy as np
    import matplotlib.pyplot as plt
    from sklearn.manifold import TSNE
    from sklearn.metrics.pairwise import cosine_similarity
    import seaborn as sns
    
    print("\n=== Enhanced Visualization of Semantic Clusters ===")
    
    # 1. Apply t-SNE for visualization
    tsne = TSNE(n_components=2, random_state=42, perplexity=30)
    reduced_embeddings = tsne.fit_transform(embeddings)
    
    # 2. Calculate semantic similarity matrix
    similarity_matrix = cosine_similarity(embeddings)
    np.fill_diagonal(similarity_matrix, 0)
    
    # 3. Calculate average similarity for each point within its cluster
    avg_similarities = []
    
    for i, cluster_i in enumerate(clusters):
        if cluster_i == -1:  # Noise points
            avg_similarities.append(0)
            continue
            
        # Get other points in same cluster
        same_cluster_indices = [j for j, c in enumerate(clusters) if c == cluster_i and j != i]
        
        if same_cluster_indices:
            avg_sim = np.mean([similarity_matrix[i, j] for j in same_cluster_indices])
            avg_similarities.append(avg_sim)
        else:
            avg_similarities.append(0)
    
    # 4. Create visualization with point size reflecting semantic centrality
    plt.figure(figsize=(12, 10))
    
    # Handle noise points
    if -1 in clusters:
        noise_mask = clusters == -1
        plt.scatter(
            reduced_embeddings[noise_mask, 0], 
            reduced_embeddings[noise_mask, 1],
            c='gray', marker='x', s=30, alpha=0.5, label='Noise'
        )
    
    # Plot non-noise points with size based on semantic centrality
    non_noise_mask = clusters != -1
    non_noise_indices = np.where(non_noise_mask)[0]
    
    # Scale sizes for better visualization
    sizes = np.array(avg_similarities)[non_noise_indices]
    sizes = 20 + (sizes - np.min(sizes)) / (np.max(sizes) - np.min(sizes) + 1e-10) * 200
    
    scatter = plt.scatter(
        reduced_embeddings[non_noise_mask, 0],
        reduced_embeddings[non_noise_mask, 1],
        c=clusters[non_noise_mask],
        cmap='viridis',
        s=sizes,
        alpha=0.7
    )
    
    plt.title(f'Semantic Cluster Visualization - {method}', fontsize=15)
    legend1 = plt.legend(*scatter.legend_elements(), title="Clusters")
    plt.gca().add_artist(legend1)
    
    # Add size legend
    handles, labels = [], []
    for percentile, label in [(25, 'Low'), (50, 'Medium'), (75, 'High')]:
        size_val = np.percentile(sizes, percentile)
        handles.append(plt.scatter([], [], s=size_val, color='gray', alpha=0.7))
        labels.append(f'{label} Semantic Centrality')
    plt.legend(handles, labels, loc='upper right', title='Centrality')
    
    plt.xlabel('t-SNE dimension 1')
    plt.ylabel('t-SNE dimension 2')
    plt.savefig(f'semantic_cluster_visualization_{method}.png')
    
    # 5. Find examples of points with different semantic characteristics
    print("\nHighlighting Semantically Interesting Prompts:")
    
    # Find highest cohesion points (most central to their clusters)
    top_cohesion_indices = np.argsort(avg_similarities)[-5:][::-1]
    
    print("\nMost Central Prompts (highest intra-cluster similarity):")
    for idx in top_cohesion_indices:
        if clusters[idx] != -1:  # Skip noise
            print(f"  Cluster {clusters[idx]}, Similarity: {avg_similarities[idx]:.4f}")
            print(f"  Prompt: {prompts[idx]}")
    
    # Find potential boundary points (high similarity to multiple clusters)
    boundary_scores = []
    
    for i, cluster_i in enumerate(clusters):
        if cluster_i == -1:  # Skip noise
            continue
            
        # Calculate average similarity to each other cluster
        other_cluster_sims = {}
        for cluster_j in set(clusters):
            if cluster_j != -1 and cluster_j != cluster_i:
                indices_j = [j for j, c in enumerate(clusters) if c == cluster_j]
                if indices_j:
                    other_cluster_sims[cluster_j] = np.mean([similarity_matrix[i, j] for j in indices_j])
        
        if other_cluster_sims:
            max_other_sim = max(other_cluster_sims.values())
            boundary_scores.append((i, max_other_sim))
    
    # Sort by boundary score (highest similarity to another cluster)
    boundary_scores.sort(key=lambda x: x[1], reverse=True)
    
    print("\nPotential Boundary Prompts (high similarity to multiple clusters):")
    for idx, score in boundary_scores[:5]:
        print(f"  In Cluster {clusters[idx]}, Similarity to other cluster: {score:.4f}")
        print(f"  Prompt: {prompts[idx]}")
    
    return reduced_embeddings, avg_similarities

def main_with_hdbscan_umap_evaluation():
    """Main function focusing on HDBSCAN+UMAP with semantic evaluation."""
    # Load and prepare dataset
    primary_prompts, satellite_prompts, df = load_dataset("processed_prompt.csv")
    
    # Create embeddings
    print("\n=== Creating Embeddings ===")
    original_embeddings = create_embeddings_enhanced(primary_prompts)
    
    # Apply UMAP for dimensionality reduction
    try:
        import umap
        print("\n=== Applying UMAP Dimensionality Reduction ===")
        reducer = umap.UMAP(
            n_components=50,
            n_neighbors=15,
            min_dist=0.1,
            metric='cosine',
            random_state=42
        )
        reduced_embeddings = reducer.fit_transform(original_embeddings)
        print(f"Reduced embedding shape: {reduced_embeddings.shape}")
    except Exception as e:
        print(f"UMAP reduction failed: {str(e)}")
        print("Fallback to original embeddings")
        reduced_embeddings = original_embeddings
    
    # Run HDBSCAN on the reduced embeddings
    print("\n=== Running HDBSCAN on UMAP-reduced embeddings ===")
    
    # Try a range of HDBSCAN parameters to find optimal settings
    best_score = -1
    best_clusters = None
    best_params = None
    
    # Parameters to try
    min_cluster_sizes = [5, 10, 15, 20]
    min_samples_values = [1, 2, 5]
    
    for min_cluster_size in min_cluster_sizes:
        for min_samples in min_samples_values:
            print(f"\nTrying HDBSCAN with min_cluster_size={min_cluster_size}, min_samples={min_samples}")
            
            hdbscan = HDBSCAN(
                min_cluster_size=min_cluster_size,
                min_samples=min_samples,
                metric='euclidean',
                cluster_selection_method='eom'
            )
            
            clusters = hdbscan.fit_predict(reduced_embeddings)
            
            # Calculate metrics
            metrics = evaluate_clusters(original_embeddings, clusters)
            
            # Check if this is the best so far
            if metrics['silhouette'] > best_score:
                best_score = metrics['silhouette']
                best_clusters = clusters
                best_params = (min_cluster_size, min_samples)
                print(f"New best parameters found! Silhouette score: {best_score:.4f}")
    
    if best_clusters is not None:
        print(f"\n=== Best HDBSCAN Parameters ===")
        print(f"min_cluster_size: {best_params[0]}")
        print(f"min_samples: {best_params[1]}")
        print(f"Silhouette score: {best_score:.4f}")
        
        # Basic visualization of clusters
        visualize_clusters(reduced_embeddings, best_clusters, "HDBSCAN+UMAP (Optimized)")
        
        # Basic analysis of cluster contents
        analyze_clusters(primary_prompts, best_clusters, "HDBSCAN+UMAP (Optimized)")
        
        # Detailed semantic evaluation
        semantic_metrics = evaluate_hdbscan_umap_semantic_quality(
            original_embeddings, best_clusters, primary_prompts
        )
        
        # Enhanced visualization with semantic insights
        visualize_semantic_clusters(
            original_embeddings, best_clusters, primary_prompts, "HDBSCAN+UMAP (Optimized)"
        )
        
        # Print a summary of findings
        print("\n=== Summary of HDBSCAN+UMAP Clustering ===")
        print(f"Number of clusters: {len(set(best_clusters)) - (1 if -1 in best_clusters else 0)}")
        print(f"Number of noise points: {list(best_clusters).count(-1) if -1 in best_clusters else 0}")
        print(f"Traditional silhouette score: {best_score:.4f}")
        print(f"Semantic silhouette score: {semantic_metrics['semantic_silhouette']:.4f}")
        print(f"Average within-cluster semantic cohesion: {semantic_metrics['avg_cohesion']:.4f}")
        print(f"Separation/cohesion ratio: {semantic_metrics.get('separation_cohesion_ratio', 'N/A')}")
        
        # Final recommendation
        print("\n=== Final Assessment ===")
        if semantic_metrics['semantic_silhouette'] > 0.1:
            print("The HDBSCAN+UMAP clustering shows good semantic coherence.")
        else:
            print("The semantic coherence of clusters is relatively low.")
            
        if semantic_metrics.get('separation_cohesion_ratio', 1.0) < 0.8:
            print("Clusters are well-separated semantically.")
        else:
            print("There is significant semantic overlap between clusters.")
    else:
        print("No good clustering parameters were found.")
    
    print("\nClustering analysis complete. Visualizations saved to current directory.")

def compare_all_methods_semantically(embeddings, prompts):
    """
    Apply all clustering methods and compare them using semantic coherence measures.
    
    Parameters:
    -----------
    embeddings : array-like
        The embedding vectors to cluster
    prompts : list
        The original text prompts
        
    Returns:
    --------
    dict
        Dictionary of results for each method
    """
    import numpy as np
    import matplotlib.pyplot as plt
    from sklearn.metrics.pairwise import cosine_similarity
    import seaborn as sns
    import pandas as pd
    
    print("\n=== Comparing All Clustering Methods Using Semantic Coherence ===")
    
    # Dictionary to store results for each method
    all_results = {}
    
    # List of methods to evaluate
    methods = {
        'kmeans': {
            'function': lambda emb: KMeans(n_clusters=5, random_state=42, n_init=10).fit_predict(emb),
            'name': 'KMeans (k=5)'
        },
        'spectral': {
            'function': lambda emb: SpectralClustering(n_clusters=5, random_state=42, affinity='nearest_neighbors').fit_predict(emb),
            'name': 'Spectral Clustering'
        },
        'hierarchical': {
            'function': lambda emb: fcluster(linkage(emb, method='ward'), 5, criterion='maxclust') - 1,
            'name': 'Hierarchical Clustering'
        },
        'birch': {
            'function': lambda emb: Birch(n_clusters=5).fit_predict(emb),
            'name': 'BIRCH Clustering'
        },
        'gmm': {
            'function': lambda emb: GaussianMixture(n_components=5, random_state=42).fit_predict(emb),
            'name': 'Gaussian Mixture'
        },
        'hdbscan': {
            'function': lambda emb: HDBSCAN(min_cluster_size=5, min_samples=1, metric='euclidean', cluster_selection_method='eom').fit_predict(emb),
            'name': 'HDBSCAN'
        }
    }
    
    # Try to add UMAP + methods if umap is available
    try:
        import umap
        
        # Apply UMAP dimensionality reduction
        print("Applying UMAP dimensionality reduction...")
        reducer = umap.UMAP(
            n_components=50,
            n_neighbors=15, 
            min_dist=0.1,
            metric='cosine',
            random_state=42
        )
        reduced_embeddings = reducer.fit_transform(embeddings)
        print(f"Reduced embedding shape: {reduced_embeddings.shape}")
        
        # Add UMAP-based methods
        methods.update({
            'kmeans_umap': {
                'function': lambda emb: KMeans(n_clusters=5, random_state=42, n_init=10).fit_predict(reduced_embeddings),
                'name': 'KMeans+UMAP'
            },
            'hdbscan_umap': {
                'function': lambda emb: HDBSCAN(min_cluster_size=5, min_samples=1, metric='euclidean', cluster_selection_method='eom').fit_predict(reduced_embeddings),
                'name': 'HDBSCAN+UMAP'
            }
        })
    except Exception as e:
        print(f"UMAP not available, skipping UMAP-based methods: {str(e)}")
    
    # Calculate similarity matrix once (used for all methods)
    print("Calculating semantic similarity matrix...")
    similarity_matrix = cosine_similarity(embeddings)
    np.fill_diagonal(similarity_matrix, 0)  # Remove self-similarity
    
    # Run each method and evaluate
    for method_id, method_info in methods.items():
        print(f"\n--- Evaluating {method_info['name']} ---")
        
        try:
            # Run clustering method
            clusters = method_info['function'](embeddings)
            
            # Store basic info
            unique_clusters = sorted(set(clusters))
            n_clusters = len(unique_clusters) - (1 if -1 in unique_clusters else 0)
            noise_count = list(clusters).count(-1) if -1 in unique_clusters else 0
            
            print(f"Found {n_clusters} clusters" + 
                  (f" and {noise_count} noise points" if noise_count > 0 else ""))
            
            # Calculate standard metrics
            metrics = evaluate_clusters(embeddings, clusters)
            
            # Initialize semantic metrics
            semantic_metrics = {
                'method_name': method_info['name'],
                'n_clusters': n_clusters,
                'noise_points': noise_count,
                'silhouette': metrics['silhouette'],
                'calinski_harabasz': metrics['calinski_harabasz'],
                'davies_bouldin': metrics['davies_bouldin']
            }
            
            # Calculate within-cluster cohesion
            cohesion_scores = {}
            
            for cluster_id in unique_clusters:
                if cluster_id == -1:  # Skip noise cluster
                    continue
                    
                # Get indices for this cluster
                indices = [i for i, c in enumerate(clusters) if c == cluster_id]
                
                if len(indices) < 2:
                    cohesion_scores[cluster_id] = np.nan
                    continue
                
                # Calculate average similarity within cluster
                cluster_similarities = []
                for i, idx1 in enumerate(indices):
                    for idx2 in indices[i+1:]:
                        cluster_similarities.append(similarity_matrix[idx1, idx2])
                
                cohesion_scores[cluster_id] = np.mean(cluster_similarities)
            
            # Calculate between-cluster separation
            separation_scores = {}
            
            for cluster_i in unique_clusters:
                if cluster_i == -1:  # Skip noise cluster
                    continue
                    
                indices_i = [idx for idx, c in enumerate(clusters) if c == cluster_i]
                
                for cluster_j in unique_clusters:
                    if cluster_j == -1 or cluster_i >= cluster_j:
                        continue
                        
                    indices_j = [idx for idx, c in enumerate(clusters) if c == cluster_j]
                    
                    # Calculate all pairwise similarities between clusters
                    cross_similarities = []
                    for idx1 in indices_i:
                        for idx2 in indices_j:
                            cross_similarities.append(similarity_matrix[idx1, idx2])
                    
                    if cross_similarities:
                        separation_scores[(cluster_i, cluster_j)] = np.mean(cross_similarities)
            
            # Calculate semantic silhouette score
            semantic_silhouette_scores = []
            
            for i, cluster_i in enumerate(clusters):
                if cluster_i == -1:  # Skip noise points
                    semantic_silhouette_scores.append(np.nan)
                    continue
                
                # Get all similarities with points in same cluster
                same_cluster_indices = [j for j, c in enumerate(clusters) if c == cluster_i and j != i]
                
                if not same_cluster_indices:
                    semantic_silhouette_scores.append(np.nan)
                    continue
                    
                a_i = np.mean([similarity_matrix[i, j] for j in same_cluster_indices])
                
                # Get all similarities with points in other clusters
                other_clusters_similarities = {}
                for cluster_j in unique_clusters:
                    if cluster_j == -1 or cluster_j == cluster_i:
                        continue
                        
                    other_cluster_indices = [j for j, c in enumerate(clusters) if c == cluster_j]
                    
                    if other_cluster_indices:
                        other_clusters_similarities[cluster_j] = np.mean([similarity_matrix[i, j] for j in other_cluster_indices])
                
                if not other_clusters_similarities:
                    semantic_silhouette_scores.append(np.nan)
                    continue
                    
                b_i = max(other_clusters_similarities.values())
                
                # Calculate semantic silhouette score
                s_i = (a_i - b_i) / max(a_i, b_i)
                semantic_silhouette_scores.append(s_i)
            
            # Add semantic metrics
            semantic_metrics['avg_cohesion'] = np.nanmean(list(cohesion_scores.values()))
            semantic_metrics['avg_separation'] = np.nanmean(list(separation_scores.values()))
            semantic_metrics['semantic_silhouette'] = np.nanmean(semantic_silhouette_scores)
            semantic_metrics['cohesion_scores'] = cohesion_scores
            semantic_metrics['separation_scores'] = separation_scores
            
            # Calculate separation/cohesion ratio
            if semantic_metrics['avg_cohesion'] > 0:
                sep_coh_ratio = semantic_metrics['avg_separation'] / semantic_metrics['avg_cohesion']
                semantic_metrics['separation_cohesion_ratio'] = sep_coh_ratio
            else:
                semantic_metrics['separation_cohesion_ratio'] = float('inf')
            
            # Print summary metrics
            print(f"Traditional Silhouette: {semantic_metrics['silhouette']:.4f}")
            print(f"Semantic Silhouette: {semantic_metrics['semantic_silhouette']:.4f}")
            print(f"Avg Within-Cluster Cohesion: {semantic_metrics['avg_cohesion']:.4f}")
            print(f"Avg Between-Cluster Separation: {semantic_metrics['avg_separation']:.4f}")
            print(f"Separation/Cohesion Ratio: {semantic_metrics['separation_cohesion_ratio']:.4f}")
            
            # Store results
            all_results[method_id] = semantic_metrics
            
        except Exception as e:
            print(f"Error evaluating {method_info['name']}: {str(e)}")
    
    # Create comparative visualization
    create_comparative_semantic_visualization(all_results)
    
    return all_results

def create_comparative_semantic_visualization(all_results):
    """
    Create visualizations comparing semantic metrics across all methods.
    
    Parameters:
    -----------
    all_results : dict
        Dictionary of results for each method
    """
    import matplotlib.pyplot as plt
    import pandas as pd
    import seaborn as sns
    import numpy as np
    
    # Create DataFrame from results
    data = []
    
    for method_id, metrics in all_results.items():
        data.append({
            'Method': metrics['method_name'],
            'Clusters': metrics['n_clusters'],
            'Traditional Silhouette': metrics['silhouette'],
            'Semantic Silhouette': metrics['semantic_silhouette'],
            'Within-Cluster Cohesion': metrics['avg_cohesion'],
            'Between-Cluster Separation': metrics['avg_separation'],
            'Separation/Cohesion Ratio': metrics['separation_cohesion_ratio']
        })
    
    df = pd.DataFrame(data)
    
    # 1. Bar chart of traditional vs semantic silhouette
    plt.figure(figsize=(12, 6))
    
    # Sort by semantic silhouette
    df_sorted = df.sort_values('Semantic Silhouette', ascending=False)
    
    # Create grouped bar chart
    x = np.arange(len(df_sorted))
    width = 0.35
    
    plt.bar(x - width/2, df_sorted['Traditional Silhouette'], width, label='Traditional Silhouette')
    plt.bar(x + width/2, df_sorted['Semantic Silhouette'], width, label='Semantic Silhouette')
    
    plt.xlabel('Clustering Method')
    plt.ylabel('Silhouette Score')
    plt.title('Traditional vs Semantic Silhouette Scores by Method')
    plt.xticks(x, df_sorted['Method'], rotation=45, ha='right')
    plt.legend()
    plt.tight_layout()
    plt.savefig('silhouette_comparison.png')
    
    # 2. Bar chart of within-cluster cohesion
    plt.figure(figsize=(12, 6))
    
    # Sort by cohesion
    df_sorted = df.sort_values('Within-Cluster Cohesion', ascending=False)
    
    plt.bar(df_sorted['Method'], df_sorted['Within-Cluster Cohesion'], color='skyblue')
    plt.xlabel('Clustering Method')
    plt.ylabel('Average Semantic Similarity')
    plt.title('Within-Cluster Semantic Cohesion by Method')
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    plt.savefig('cohesion_comparison.png')
    
    # 3. Scatter plot: cohesion vs separation
    plt.figure(figsize=(10, 8))
    
    scatter = plt.scatter(
        df['Within-Cluster Cohesion'], 
        df['Between-Cluster Separation'],
        s=100,
        c=df['Semantic Silhouette'],
        cmap='viridis',
        alpha=0.7
    )
    
    plt.xlabel('Within-Cluster Cohesion (higher is better)')
    plt.ylabel('Between-Cluster Separation (lower is better)')
    plt.title('Semantic Cohesion vs Separation by Method')
    
    # Add method labels to points
    for i, row in df.iterrows():
        plt.annotate(
            row['Method'], 
            (row['Within-Cluster Cohesion'], row['Between-Cluster Separation']),
            xytext=(5, 5),
            textcoords='offset points'
        )
    
    plt.colorbar(scatter, label='Semantic Silhouette Score')
    plt.tight_layout()
    plt.savefig('cohesion_vs_separation.png')
    
    # 4. Print a table with all metrics
    print("\n=== Clustering Methods Comparison ===")
    pd.set_option('display.max_columns', None)
    pd.set_option('display.width', 1000)
    print(df.sort_values('Semantic Silhouette', ascending=False))

def main_with_semantic_comparison():
    """Main function that compares all clustering methods using semantic metrics."""
    # Load and prepare dataset
    primary_prompts, satellite_prompts, df = load_dataset("processed_prompt.csv")
    
    # Create embeddings
    print("\n=== Creating Embeddings ===")
    embeddings = create_embeddings_enhanced(primary_prompts)
    
    # Compare all methods using semantic coherence
    results = compare_all_methods_semantically(embeddings, primary_prompts)
    
    # Find the best method based on semantic silhouette
    best_method = max(results.items(), key=lambda x: x[1]['semantic_silhouette'])
    
    print(f"\n=== Best Method Based on Semantic Silhouette ===")
    print(f"Method: {best_method[1]['method_name']}")
    print(f"Semantic Silhouette: {best_method[1]['semantic_silhouette']:.4f}")
    print(f"Within-Cluster Cohesion: {best_method[1]['avg_cohesion']:.4f}")
    print(f"Separation/Cohesion Ratio: {best_method[1]['separation_cohesion_ratio']:.4f}")
    
    print("\nAnalysis complete. Visualizations saved to current directory.")


def compare_methods_with_and_without_umap(embeddings, prompts):
    """
    Compare all clustering methods with and without UMAP dimensionality reduction.
    
    Parameters:
    -----------
    embeddings : array-like
        The original embedding vectors
    prompts : list
        The original text prompts
        
    Returns:
    --------
    dict
        Dictionary of results for each method configuration
    """
    import numpy as np
    import matplotlib.pyplot as plt
    import pandas as pd
    import seaborn as sns
    from sklearn.metrics.pairwise import cosine_similarity
    from sklearn.metrics import silhouette_score, calinski_harabasz_score, davies_bouldin_score
    
    print("\n=== Comparing All Methods With and Without UMAP ===")
    
    # Dictionary to store results
    all_results = {}
    
    # Define basic clustering methods
    methods = {
        'kmeans': {
            'function': lambda emb, k=5: KMeans(n_clusters=k, random_state=42, n_init=10).fit_predict(emb),
            'name': 'KMeans'
        },
        'spectral': {
            'function': lambda emb, k=5: SpectralClustering(n_clusters=k, random_state=42, affinity='nearest_neighbors').fit_predict(emb),
            'name': 'Spectral'
        },
        'hierarchical': {
            'function': lambda emb, k=5: fcluster(linkage(emb, method='ward'), k, criterion='maxclust') - 1,
            'name': 'Hierarchical'
        },
        'birch': {
            'function': lambda emb, k=5: Birch(n_clusters=k).fit_predict(emb),
            'name': 'BIRCH'
        },
        'gmm': {
            'function': lambda emb, k=5: GaussianMixture(n_components=k, random_state=42).fit_predict(emb),
            'name': 'GMM'
        },
        'hdbscan': {
            'function': lambda emb, k=None: HDBSCAN(min_cluster_size=5, min_samples=1, metric='euclidean', cluster_selection_method='eom').fit_predict(emb),
            'name': 'HDBSCAN'
        }
    }
    
    # Try different number of clusters
    cluster_counts = [3, 5, 7, 10]
    
    # Apply UMAP dimensionality reduction
    try:
        import umap
        print("Applying UMAP dimensionality reduction...")
        reducer = umap.UMAP(
            n_components=50,
            n_neighbors=15,
            min_dist=0.1,
            metric='cosine',
            random_state=42
        )
        reduced_embeddings = reducer.fit_transform(embeddings)
        print(f"Reduced embedding shape: {reduced_embeddings.shape}")
        has_umap = True
    except Exception as e:
        print(f"UMAP not available, skipping UMAP-based methods: {str(e)}")
        has_umap = False
    
    # Calculate similarity matrix once (used for semantic evaluation)
    print("Calculating semantic similarity matrix...")
    similarity_matrix = cosine_similarity(embeddings)
    np.fill_diagonal(similarity_matrix, 0)  # Remove self-similarity
    
    # Run methods without UMAP
    print("\n=== Running Methods Without UMAP ===")
    for method_id, method_info in methods.items():
        for k in cluster_counts:
            # Skip cluster count for HDBSCAN
            if method_id == 'hdbscan' and k != cluster_counts[0]:
                continue
                
            full_method_id = f"{method_id}_{k}" if method_id != 'hdbscan' else method_id
            full_method_name = f"{method_info['name']} (k={k})" if method_id != 'hdbscan' else method_info['name']
            
            print(f"\n--- Evaluating {full_method_name} ---")
            
            try:
                # Run clustering method (pass k if needed)
                if method_id != 'hdbscan':
                    clusters = method_info['function'](embeddings, k)
                else:
                    clusters = method_info['function'](embeddings)
                
                # Calculate standard metrics
                metrics = evaluate_clusters(embeddings, clusters)
                
                # Calculate semantic metrics
                semantic_metrics = calculate_semantic_metrics(
                    embeddings, clusters, prompts, similarity_matrix, full_method_name
                )
                
                # Store results
                all_results[full_method_id] = {
                    'method_name': full_method_name,
                    'umap': False,
                    'silhouette': metrics['silhouette'],
                    'calinski_harabasz': metrics['calinski_harabasz'],
                    'davies_bouldin': metrics['davies_bouldin'],
                    'semantic_silhouette': semantic_metrics['semantic_silhouette'],
                    'avg_cohesion': semantic_metrics['avg_cohesion'],
                    'avg_separation': semantic_metrics['avg_separation'],
                    'separation_cohesion_ratio': semantic_metrics.get('separation_cohesion_ratio', float('inf'))
                }
                
            except Exception as e:
                print(f"Error evaluating {full_method_name} without UMAP: {str(e)}")
    
    # Run methods with UMAP if available
    if has_umap:
        print("\n=== Running Methods With UMAP ===")
        for method_id, method_info in methods.items():
            for k in cluster_counts:
                # Skip cluster count for HDBSCAN
                if method_id == 'hdbscan' and k != cluster_counts[0]:
                    continue
                    
                full_method_id = f"{method_id}_{k}_umap" if method_id != 'hdbscan' else f"{method_id}_umap"
                full_method_name = f"{method_info['name']}+UMAP (k={k})" if method_id != 'hdbscan' else f"{method_info['name']}+UMAP"
                
                print(f"\n--- Evaluating {full_method_name} ---")
                
                try:
                    # Run clustering method on reduced embeddings
                    if method_id != 'hdbscan':
                        clusters = method_info['function'](reduced_embeddings, k)
                    else:
                        clusters = method_info['function'](reduced_embeddings)
                    
                    # Calculate standard metrics
                    metrics = evaluate_clusters(embeddings, clusters)
                    
                    # Calculate semantic metrics
                    semantic_metrics = calculate_semantic_metrics(
                        embeddings, clusters, prompts, similarity_matrix, full_method_name
                    )
                    
                    # Store results
                    all_results[full_method_id] = {
                        'method_name': full_method_name,
                        'umap': True,
                        'silhouette': metrics['silhouette'],
                        'calinski_harabasz': metrics['calinski_harabasz'],
                        'davies_bouldin': metrics['davies_bouldin'],
                        'semantic_silhouette': semantic_metrics['semantic_silhouette'],
                        'avg_cohesion': semantic_metrics['avg_cohesion'],
                        'avg_separation': semantic_metrics['avg_separation'],
                        'separation_cohesion_ratio': semantic_metrics.get('separation_cohesion_ratio', float('inf'))
                    }
                    
                except Exception as e:
                    print(f"Error evaluating {full_method_name} with UMAP: {str(e)}")
    
    # Create comparative visualizations
    create_umap_comparison_visualizations(all_results)
    
    return all_results

def calculate_semantic_metrics(embeddings, clusters, prompts, similarity_matrix, method_name):
    """
    Calculate semantic metrics for a clustering result.
    
    Parameters:
    -----------
    embeddings : array-like
        The embedding vectors
    clusters : array-like
        The cluster assignments
    prompts : list
        The original text prompts
    similarity_matrix : array-like
        Pre-calculated semantic similarity matrix
    method_name : str
        Name of the clustering method
        
    Returns:
    --------
    dict
        Dictionary of semantic metrics
    """
    import numpy as np
    
    # Initialize semantic metrics
    semantic_metrics = {
        'method_name': method_name
    }
    
    unique_clusters = sorted(set(clusters))
    n_clusters = len(unique_clusters) - (1 if -1 in unique_clusters else 0)
    noise_count = list(clusters).count(-1) if -1 in unique_clusters else 0
    
    semantic_metrics['n_clusters'] = n_clusters
    semantic_metrics['noise_points'] = noise_count
    
    # Calculate within-cluster cohesion
    cohesion_scores = {}
    
    for cluster_id in unique_clusters:
        if cluster_id == -1:  # Skip noise cluster
            continue
            
        # Get indices for this cluster
        indices = [i for i, c in enumerate(clusters) if c == cluster_id]
        
        if len(indices) < 2:
            cohesion_scores[cluster_id] = np.nan
            continue
        
        # Calculate average similarity within cluster
        cluster_similarities = []
        for i, idx1 in enumerate(indices):
            for idx2 in indices[i+1:]:
                cluster_similarities.append(similarity_matrix[idx1, idx2])
        
        cohesion_scores[cluster_id] = np.mean(cluster_similarities)
    
    # Calculate between-cluster separation
    separation_scores = {}
    
    for cluster_i in unique_clusters:
        if cluster_i == -1:  # Skip noise cluster
            continue
            
        indices_i = [idx for idx, c in enumerate(clusters) if c == cluster_i]
        
        for cluster_j in unique_clusters:
            if cluster_j == -1 or cluster_i >= cluster_j:
                continue
                
            indices_j = [idx for idx, c in enumerate(clusters) if c == cluster_j]
            
            # Calculate all pairwise similarities between clusters
            cross_similarities = []
            for idx1 in indices_i:
                for idx2 in indices_j:
                    cross_similarities.append(similarity_matrix[idx1, idx2])
            
            if cross_similarities:
                separation_scores[(cluster_i, cluster_j)] = np.mean(cross_similarities)
    
    # Calculate semantic silhouette score
    semantic_silhouette_scores = []
    
    for i, cluster_i in enumerate(clusters):
        if cluster_i == -1:  # Skip noise points
            semantic_silhouette_scores.append(np.nan)
            continue
        
        # Get all similarities with points in same cluster
        same_cluster_indices = [j for j, c in enumerate(clusters) if c == cluster_i and j != i]
        
        if not same_cluster_indices:
            semantic_silhouette_scores.append(np.nan)
            continue
            
        a_i = np.mean([similarity_matrix[i, j] for j in same_cluster_indices])
        
        # Get all similarities with points in other clusters
        other_clusters_similarities = {}
        for cluster_j in unique_clusters:
            if cluster_j == -1 or cluster_j == cluster_i:
                continue
                
            other_cluster_indices = [j for j, c in enumerate(clusters) if c == cluster_j]
            
            if other_cluster_indices:
                other_clusters_similarities[cluster_j] = np.mean([similarity_matrix[i, j] for j in other_cluster_indices])
        
        if not other_clusters_similarities:
            semantic_silhouette_scores.append(np.nan)
            continue
            
        b_i = max(other_clusters_similarities.values())
        
        # Calculate semantic silhouette score
        s_i = (a_i - b_i) / max(a_i, b_i)
        semantic_silhouette_scores.append(s_i)
    
    # Add semantic metrics
    semantic_metrics['avg_cohesion'] = np.nanmean(list(cohesion_scores.values()))
    semantic_metrics['avg_separation'] = np.nanmean(list(separation_scores.values()))
    semantic_metrics['semantic_silhouette'] = np.nanmean(semantic_silhouette_scores)
    semantic_metrics['cohesion_scores'] = cohesion_scores
    semantic_metrics['separation_scores'] = separation_scores
    
    # Calculate separation/cohesion ratio
    if semantic_metrics['avg_cohesion'] > 0:
        sep_coh_ratio = semantic_metrics['avg_separation'] / semantic_metrics['avg_cohesion']
        semantic_metrics['separation_cohesion_ratio'] = sep_coh_ratio
    else:
        semantic_metrics['separation_cohesion_ratio'] = float('inf')
    
    # Print summary metrics
    print(f"Semantic Silhouette: {semantic_metrics['semantic_silhouette']:.4f}")
    print(f"Avg Within-Cluster Cohesion: {semantic_metrics['avg_cohesion']:.4f}")
    print(f"Avg Between-Cluster Separation: {semantic_metrics['avg_separation']:.4f}")
    print(f"Separation/Cohesion Ratio: {semantic_metrics['separation_cohesion_ratio']:.4f}")
    
    return semantic_metrics

def create_umap_comparison_visualizations(all_results):
    """
    Create visualizations comparing methods with and without UMAP.
    
    Parameters:
    -----------
    all_results : dict
        Dictionary of results for each method
    """
    import matplotlib.pyplot as plt
    import pandas as pd
    import seaborn as sns
    import numpy as np
    
    # Create DataFrame from results
    data = []
    
    for method_id, metrics in all_results.items():
        data.append({
            'Method': metrics['method_name'],
            'UMAP': metrics['umap'],
            'Traditional Silhouette': metrics['silhouette'],
            'Semantic Silhouette': metrics['semantic_silhouette'],
            'Within-Cluster Cohesion': metrics['avg_cohesion'],
            'Between-Cluster Separation': metrics['avg_separation'],
            'Separation/Cohesion Ratio': metrics['separation_cohesion_ratio']
        })
    
    df = pd.DataFrame(data)
    
    # 1. Comparison of UMAP vs non-UMAP methods for semantic silhouette
    plt.figure(figsize=(14, 8))
    
    # Filter for methods that have both UMAP and non-UMAP versions
    method_base_names = set()
    for name in df['Method']:
        if '+UMAP' in name:
            method_base_names.add(name.replace('+UMAP', ''))
        else:
            method_base_names.add(name)
    
    # Get pairs of methods with and without UMAP
    comparison_data = []
    for base_name in method_base_names:
        no_umap_row = df[(df['Method'] == base_name) & (df['UMAP'] == False)]
        umap_row = df[(df['Method'] == base_name + '+UMAP') & (df['UMAP'] == True)]
        
        if len(no_umap_row) > 0 and len(umap_row) > 0:
            comparison_data.append({
                'Base Method': base_name,
                'No UMAP': no_umap_row['Semantic Silhouette'].values[0],
                'With UMAP': umap_row['Semantic Silhouette'].values[0],
                'Improvement': umap_row['Semantic Silhouette'].values[0] - no_umap_row['Semantic Silhouette'].values[0]
            })
    
    if comparison_data:
        comparison_df = pd.DataFrame(comparison_data)
        
        # Sort by improvement
        comparison_df = comparison_df.sort_values('Improvement', ascending=False)
        
        # Create bar chart
        x = np.arange(len(comparison_df))
        width = 0.35
        
        fig, ax = plt.subplots(figsize=(14, 8))
        rects1 = ax.bar(x - width/2, comparison_df['No UMAP'], width, label='Without UMAP')
        rects2 = ax.bar(x + width/2, comparison_df['With UMAP'], width, label='With UMAP')
        
        ax.set_xlabel('Clustering Method')
        ax.set_ylabel('Semantic Silhouette Score')
        ax.set_title('Impact of UMAP on Semantic Silhouette Score by Method')
        ax.set_xticks(x)
        ax.set_xticklabels(comparison_df['Base Method'], rotation=45, ha='right')
        ax.legend()
        
        # Add improvement labels
        for i, improvement in enumerate(comparison_df['Improvement']):
            color = 'green' if improvement > 0 else 'red'
            plt.annotate(
                f"{improvement:.4f}",
                xy=(x[i], max(comparison_df['No UMAP'][i], comparison_df['With UMAP'][i]) + 0.02),
                ha='center',
                va='bottom',
                color=color,
                fontweight='bold'
            )
        
        plt.tight_layout()
        plt.savefig('umap_impact_comparison.png')
    
    # 2. Overall method comparison
    plt.figure(figsize=(14, 8))
    
    # Sort by semantic silhouette
    df_sorted = df.sort_values('Semantic Silhouette', ascending=False)
    
    # Create bar chart with color based on UMAP
    bars = plt.bar(
        df_sorted['Method'], 
        df_sorted['Semantic Silhouette'],
        color=df_sorted['UMAP'].map({True: 'darkblue', False: 'skyblue'})
    )
    
    plt.xlabel('Clustering Method')
    plt.ylabel('Semantic Silhouette Score')
    plt.title('Semantic Silhouette Score by Method')
    plt.xticks(rotation=45, ha='right')
    
    # Add legend for UMAP
    from matplotlib.patches import Patch
    legend_elements = [
        Patch(facecolor='darkblue', label='With UMAP'),
        Patch(facecolor='skyblue', label='Without UMAP')
    ]
    plt.legend(handles=legend_elements)
    
    plt.tight_layout()
    plt.savefig('all_methods_semantic_comparison.png')
    
    # 3. Table with all metrics
    print("\n=== Clustering Methods Comparison ===")
    pd.set_option('display.max_columns', None)
    pd.set_option('display.width', 1000)
    print(df.sort_values(['Semantic Silhouette'], ascending=[False]))
    
    # 4. Plot cohesion-separation scatter with UMAP vs no UMAP
    plt.figure(figsize=(12, 10))
    
    sns.scatterplot(
        data=df,
        x='Within-Cluster Cohesion',
        y='Between-Cluster Separation',
        hue='UMAP',
        size='Semantic Silhouette',
        sizes=(50, 300),
        alpha=0.7
    )
    
    plt.xlabel('Within-Cluster Cohesion (higher is better)')
    plt.ylabel('Between-Cluster Separation (lower is better)')
    plt.title('Impact of UMAP on Cluster Semantic Quality')
    
    # Add method labels to points
    for i, row in df.iterrows():
        # Shorten the method name for clarity
        if '+UMAP' in row['Method']:
            label = row['Method'].replace('+UMAP', '(U)')
        else:
            label = row['Method']
            
        plt.annotate(
            label, 
            (row['Within-Cluster Cohesion'], row['Between-Cluster Separation']),
            xytext=(5, 5),
            textcoords='offset points',
            fontsize=8
        )
    
    plt.tight_layout()
    plt.savefig('umap_cohesion_separation_scatter.png')

def main_with_umap_comparison():
    """Main function comparing all methods with and without UMAP."""
    # Load and prepare dataset
    primary_prompts, satellite_prompts, df = load_dataset("processed_prompt.csv")
    
    # Create embeddings
    print("\n=== Creating Embeddings ===")
    embeddings = create_embeddings_enhanced(primary_prompts)
    
    # Compare all methods with and without UMAP
    results = compare_methods_with_and_without_umap(embeddings, primary_prompts)
    
    # Find the best method
    best_method = max(results.items(), key=lambda x: x[1]['semantic_silhouette'])
    
    print(f"\n=== Best Method Based on Semantic Silhouette ===")
    print(f"Method: {best_method[1]['method_name']}")
    print(f"Semantic Silhouette: {best_method[1]['semantic_silhouette']:.4f}")
    print(f"Within-Cluster Cohesion: {best_method[1]['avg_cohesion']:.4f}")
    print(f"Separation/Cohesion Ratio: {best_method[1]['separation_cohesion_ratio']:.4f}")
    
    print("\nAnalysis complete. Visualizations saved to current directory.")

if __name__ == "__main__":
    from scipy.cluster.hierarchy import fcluster, linkage
    main_with_umap_comparison()

def visualize_all_umap_methods(embeddings, prompts):
    """
    Create detailed visualizations for all clustering methods with UMAP.
    
    Parameters:
    -----------
    embeddings : array-like
        Original embedding vectors
    prompts : list
        Original text prompts
    """
    import numpy as np
    import matplotlib.pyplot as plt
    import seaborn as sns
    from sklearn.metrics.pairwise import cosine_similarity
    from sklearn.manifold import TSNE
    import umap
    import os
    
    print("\n=== Creating Visualizations for All Methods with UMAP ===")
    
    # Create output directory if it doesn't exist
    os.makedirs("cluster_visualizations", exist_ok=True)
    
    # Define methods to visualize
    methods = {
        'kmeans': {
            'function': lambda emb: KMeans(n_clusters=5, random_state=42, n_init=10).fit_predict(emb),
            'name': 'KMeans+UMAP',
            'title': 'KMeans Clustering with UMAP (k=5)'
        },
        'spectral': {
            'function': lambda emb: SpectralClustering(n_clusters=5, random_state=42, affinity='nearest_neighbors').fit_predict(emb),
            'name': 'Spectral+UMAP',
            'title': 'Spectral Clustering with UMAP (k=5)'
        },
        'hierarchical': {
            'function': lambda emb: fcluster(linkage(emb, method='ward'), 5, criterion='maxclust') - 1,
            'name': 'Hierarchical+UMAP',
            'title': 'Hierarchical Clustering with UMAP (k=5)'
        },
        'birch': {
            'function': lambda emb: Birch(n_clusters=5).fit_predict(emb),
            'name': 'BIRCH+UMAP',
            'title': 'BIRCH Clustering with UMAP (k=5)'
        },
        'gmm': {
            'function': lambda emb: GaussianMixture(n_components=5, random_state=42).fit_predict(emb),
            'name': 'GMM+UMAP',
            'title': 'Gaussian Mixture Model with UMAP (k=5)'
        },
        'hdbscan': {
            'function': lambda emb: HDBSCAN(min_cluster_size=5, min_samples=1, metric='euclidean', cluster_selection_method='eom').fit_predict(emb),
            'name': 'HDBSCAN+UMAP',
            'title': 'HDBSCAN with UMAP'
        }
    }
    
    # Apply UMAP dimensionality reduction
    print("Applying UMAP dimensionality reduction...")
    reducer = umap.UMAP(
        n_components=50,
        n_neighbors=15,
        min_dist=0.1,
        metric='cosine',
        random_state=42
    )
    reduced_embeddings = reducer.fit_transform(embeddings)
    print(f"Reduced embedding shape: {reduced_embeddings.shape}")
    
    # Calculate similarity matrix for semantic evaluation
    print("Calculating semantic similarity matrix...")
    similarity_matrix = cosine_similarity(embeddings)
    np.fill_diagonal(similarity_matrix, 0)  # Remove self-similarity
    
    # Create visualization embedding (UMAP 2D)
    print("Creating 2D embeddings for visualization...")
    viz_reducer = umap.UMAP(
        n_components=2,
        n_neighbors=15,
        min_dist=0.1,
        metric='cosine',
        random_state=42
    )
    viz_embeddings = viz_reducer.fit_transform(embeddings)
    
    # Run each method and create visualizations
    for method_id, method_info in methods.items():
        print(f"\n--- Creating visualization for {method_info['name']} ---")
        
        # Run clustering on reduced embeddings
        clusters = method_info['function'](reduced_embeddings)
        
        # Calculate semantic metrics
        semantic_metrics = calculate_semantic_metrics(
            embeddings, clusters, prompts, similarity_matrix, method_info['name']
        )
        
        # Create standard cluster visualization
        create_cluster_visualization(
            viz_embeddings, 
            clusters, 
            method_info['title'],
            f"cluster_visualizations/{method_id}_basic.png"
        )
        
        # Create enhanced visualization with semantic information
        create_semantic_visualization(
            viz_embeddings,
            embeddings, 
            clusters, 
            prompts,
            similarity_matrix,
            method_info['title'],
            semantic_metrics,
            f"cluster_visualizations/{method_id}_semantic.png"
        )
        
        # Create word cloud visualization for each cluster
        create_cluster_wordclouds(
            clusters,
            prompts,
            method_info['name'],
            f"cluster_visualizations/{method_id}_wordclouds.png"
        )
        
        # Print top examples from each cluster
        print_cluster_examples(clusters, prompts, method_info['name'])
    
    print("\nAll visualizations saved to 'cluster_visualizations/' directory")

def create_cluster_visualization(embeddings_2d, clusters, title, filename):
    """Create a basic 2D cluster visualization."""
    import matplotlib.pyplot as plt
    import numpy as np
    
    plt.figure(figsize=(12, 10))
    
    # Get unique clusters
    unique_clusters = sorted(set(clusters))
    
    # Handle noise points if present
    if -1 in unique_clusters:
        noise_mask = clusters == -1
        plt.scatter(
            embeddings_2d[noise_mask, 0],
            embeddings_2d[noise_mask, 1],
            c='black',
            marker='x',
            s=50,
            alpha=0.5,
            label='Noise'
        )
    
    # Plot clusters
    for cluster_id in [c for c in unique_clusters if c != -1]:
        mask = clusters == cluster_id
        plt.scatter(
            embeddings_2d[mask, 0],
            embeddings_2d[mask, 1],
            s=50,
            alpha=0.7,
            label=f'Cluster {cluster_id}'
        )
    
    plt.title(title, fontsize=16)
    plt.xlabel('Dimension 1')
    plt.ylabel('Dimension 2')
    plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
    plt.tight_layout()
    plt.savefig(filename, dpi=300)
    plt.close()

def create_semantic_visualization(embeddings_2d, original_embeddings, clusters, prompts, 
                                similarity_matrix, title, semantic_metrics, filename):
    """Create an enhanced visualization with semantic information."""
    import matplotlib.pyplot as plt
    import numpy as np
    from matplotlib.colors import Normalize
    from matplotlib.cm import ScalarMappable
    
    plt.figure(figsize=(14, 10))
    
    # Calculate centrality for each point (average similarity to its cluster)
    centrality = np.zeros(len(clusters))
    
    for i, cluster_i in enumerate(clusters):
        if cluster_i == -1:  # Skip noise points
            continue
            
        # Get all points in same cluster
        same_cluster_indices = [j for j, c in enumerate(clusters) if c == cluster_i and j != i]
        
        if same_cluster_indices:
            centrality[i] = np.mean([similarity_matrix[i, j] for j in same_cluster_indices])
    
    # Normalize centrality for size scaling
    if np.max(centrality) > np.min(centrality):
        size_norm = (centrality - np.min(centrality)) / (np.max(centrality) - np.min(centrality))
        sizes = 20 + size_norm * 100
    else:
        sizes = np.ones_like(centrality) * 50
    
    # Get unique clusters
    unique_clusters = sorted(set(clusters))
    
    # Handle noise points if present
    if -1 in unique_clusters:
        noise_mask = clusters == -1
        plt.scatter(
            embeddings_2d[noise_mask, 0],
            embeddings_2d[noise_mask, 1],
            c='black',
            marker='x',
            s=30,
            alpha=0.5,
            label='Noise'
        )
    
    # Plot clusters with size based on centrality
    scatter = None
    for cluster_id in [c for c in unique_clusters if c != -1]:
        mask = clusters == cluster_id
        scatter = plt.scatter(
            embeddings_2d[mask, 0],
            embeddings_2d[mask, 1],
            s=sizes[mask],
            alpha=0.7,
            label=f'Cluster {cluster_id}'
        )
    
    # Create custom legend for size
    handles, labels = plt.gca().get_legend_handles_labels()
    size_legend_handles = [
        plt.scatter([], [], s=20, color='gray', alpha=0.7),
        plt.scatter([], [], s=70, color='gray', alpha=0.7),
        plt.scatter([], [], s=120, color='gray', alpha=0.7)
    ]
    size_legend_labels = ['Low Centrality', 'Medium Centrality', 'High Centrality']
    
    # Combine both legends
    all_handles = handles + size_legend_handles
    all_labels = labels + size_legend_labels
    
    # Add metrics to title
    full_title = (f"{title}\n"
                 f"Semantic Silhouette: {semantic_metrics['semantic_silhouette']:.4f}, "
                 f"Cohesion: {semantic_metrics['avg_cohesion']:.4f}, "
                 f"Separation/Cohesion: {semantic_metrics['separation_cohesion_ratio']:.4f}")
    
    plt.title(full_title, fontsize=14)
    plt.xlabel('Dimension 1')
    plt.ylabel('Dimension 2')
    plt.legend(all_handles, all_labels, bbox_to_anchor=(1.05, 1), loc='upper left')
    plt.tight_layout()
    plt.savefig(filename, dpi=300)
    plt.close()
    
    # Find and plot most representative points
    plt.figure(figsize=(14, 10))
    
    # Plot all points in gray
    plt.scatter(
        embeddings_2d[:, 0],
        embeddings_2d[:, 1],
        c='lightgray',
        s=30,
        alpha=0.3
    )
    
    # For each cluster, find top 3 most central points
    for cluster_id in [c for c in unique_clusters if c != -1]:
        cluster_indices = [i for i, c in enumerate(clusters) if c == cluster_id]
        
        if not cluster_indices:
            continue
            
        # Get centrality scores for this cluster
        cluster_centrality = centrality[cluster_indices]
        
        # Get top 3 most central points
        if len(cluster_indices) >= 3:
            top_indices = [cluster_indices[i] for i in np.argsort(-cluster_centrality)[:3]]
        else:
            top_indices = cluster_indices
        
        # Plot top points
        plt.scatter(
            embeddings_2d[top_indices, 0],
            embeddings_2d[top_indices, 1],
            s=100,
            alpha=1.0,
            label=f'Cluster {cluster_id} Representatives'
        )
        
        # Add labels with truncated text
        for idx in top_indices:
            # Truncate text for readability
            text = prompts[idx]
            if len(text) > 30:
                text = text[:27] + "..."
                
            plt.annotate(
                text,
                (embeddings_2d[idx, 0], embeddings_2d[idx, 1]),
                xytext=(5, 5),
                textcoords='offset points',
                fontsize=8,
                bbox=dict(boxstyle="round,pad=0.3", fc="white", alpha=0.7)
            )
    
    plt.title(f"{title} - Most Representative Prompts", fontsize=14)
    plt.xlabel('Dimension 1')
    plt.ylabel('Dimension 2')
    plt.tight_layout()
    plt.savefig(filename.replace('.png', '_representatives.png'), dpi=300)
    plt.close()

def create_cluster_wordclouds(clusters, prompts, method_name, filename):
    """Create word clouds for each cluster."""
    import matplotlib.pyplot as plt
    import numpy as np
    from wordcloud import WordCloud
    import re
    
    # Get unique clusters, excluding noise
    unique_clusters = sorted([c for c in set(clusters) if c != -1])
    
    # Calculate grid dimensions
    n_clusters = len(unique_clusters)
    n_cols = min(3, n_clusters)
    n_rows = (n_clusters + n_cols - 1) // n_cols
    
    fig, axes = plt.subplots(n_rows, n_cols, figsize=(5*n_cols, 5*n_rows))
    
    # Flatten axes array if it's multi-dimensional
    if n_rows > 1 and n_cols > 1:
        axes = axes.flatten()
    elif n_rows == 1 and n_cols > 1:
        axes = axes  # It's already a 1D array
    elif n_cols == 1 and n_rows > 1:
        axes = axes.flatten()
    else:
        axes = [axes]  # Make it a list for consistent handling
    
    # Create stopwords set
    stopwords = {'a', 'an', 'the', 'in', 'on', 'at', 'by', 'for', 'of', 'to', 'and', 'with', 
                'is', 'are', 'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had', 
                'do', 'does', 'did', 'I', 'you', 'he', 'she', 'it', 'we', 'they'}
    
    # Generate word cloud for each cluster
    for i, cluster_id in enumerate(unique_clusters):
        if i >= len(axes):  # Safety check
            break
            
        # Get prompts in this cluster
        cluster_prompts = [prompts[j] for j, c in enumerate(clusters) if c == cluster_id]
        
        if not cluster_prompts:
            continue
            
        # Combine text
        text = ' '.join(cluster_prompts)
        
        # Clean text
        text = text.lower()
        text = re.sub(r'[^\w\s]', '', text)
        
        # Generate word cloud
        wordcloud = WordCloud(
            width=400, 
            height=400, 
            background_color='white',
            stopwords=stopwords,
            max_words=50,
            colormap='viridis',
            contour_width=1,
            contour_color='steelblue'
        ).generate(text)
        
        # Plot
        axes[i].imshow(wordcloud, interpolation='bilinear')
        axes[i].set_title(f'Cluster {cluster_id} - {len(cluster_prompts)} prompts')
        axes[i].axis('off')
    
    # Hide empty subplots
    for i in range(len(unique_clusters), len(axes)):
        axes[i].axis('off')
    
    plt.suptitle(f'Word Clouds by Cluster - {method_name}', fontsize=16)
    plt.tight_layout(rect=[0, 0, 1, 0.96])  # Adjust for suptitle
    plt.savefig(filename, dpi=300)
    plt.close()

def print_cluster_examples(clusters, prompts, method_name, n_examples=3):
    """Print top examples from each cluster."""
    import numpy as np
    from sklearn.metrics.pairwise import cosine_similarity
    
    print(f"\n=== Top Examples for {method_name} ===")
    
    # Get unique clusters, excluding noise
    unique_clusters = sorted([c for c in set(clusters) if c != -1])
    
    # For each cluster
    for cluster_id in unique_clusters:
        # Get prompts and indices in this cluster
        cluster_indices = [i for i, c in enumerate(clusters) if c == cluster_id]
        cluster_prompts = [prompts[i] for i in cluster_indices]
        
        if not cluster_prompts:
            continue
            
        print(f"\nCluster {cluster_id} - {len(cluster_prompts)} prompts:")
        
        # Just get a few random examples
        import random
        sample_size = min(n_examples, len(cluster_prompts))
        samples = random.sample(cluster_prompts, sample_size)
        
        for i, sample in enumerate(samples):
            print(f"  {i+1}. {sample}")

def main_visualize_umap_methods():
    """Main function to visualize all clustering methods with UMAP."""
    # Load and prepare dataset
    primary_prompts, satellite_prompts, df = load_dataset("processed_prompt.csv")
    
    # Create embeddings
    print("\n=== Creating Embeddings ===")
    embeddings = create_embeddings_enhanced(primary_prompts)
    
    # Create visualizations for all methods with UMAP
    visualize_all_umap_methods(embeddings, primary_prompts)
    
    print("\nVisualization complete. All images saved to 'cluster_visualizations/' directory")

if __name__ == "__main__":
    from scipy.cluster.hierarchy import fcluster, linkage
    try:
        from wordcloud import WordCloud
    except ImportError:
        print("WordCloud not installed. Install with: pip install wordcloud")
    
    main_visualize_umap_methods()

# if __name__ == "__main__":
#     from scipy.cluster.hierarchy import fcluster
#     main_with_semantic_comparison()

# if __name__ == "__main__":
#     main_with_hdbscan_umap_evaluation()

# if __name__ == "__main__":
#     main_with_dim_reduction()


# if __name__ == "__main__":
#     main_with_fuzzy()

# if __name__ == "__main__":
#     main()