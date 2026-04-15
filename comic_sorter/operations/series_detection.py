"""
ML-based series detection using semantic similarity.

Uses sentence transformers to generate embeddings from filenames
and clustering algorithms to detect series automatically.
"""

import asyncio
import logging
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np

try:
    from sentence_transformers import SentenceTransformer
except ImportError:
    SentenceTransformer = None

try:
    from sklearn.cluster import AgglomerativeClustering, DBSCAN
    from sklearn.metrics import silhouette_score
except ImportError:
    AgglomerativeClustering = None
    DBSCAN = None
    silhouette_score = None


@dataclass
class SeriesCluster:
    """Detected series cluster."""
    series_id: int
    series_name: str
    files: List[Path]
    confidence: float  # 0-1
    metadata: dict  # Additional series info


class MLSeriesDetector:
    """Detect comic series using ML embeddings and clustering."""
    
    # Pre-trained models optimized for different use cases
    MODELS = {
        'all-MiniLM-L6-v2': {
            'description': 'Fast, lightweight (80MB)',
            'embedding_size': 384,
            'speed': 'fast',
        },
        'all-mpnet-base-v2': {
            'description': 'Balanced accuracy/speed (420MB)',
            'embedding_size': 768,
            'speed': 'medium',
        },
        'paraphrase-multilingual-mpnet-base-v2': {
            'description': 'Multilingual support (970MB)',
            'embedding_size': 768,
            'speed': 'medium',
        },
    }
    
    def __init__(
        self,
        model_name: str = 'all-MiniLM-L6-v2',
        clustering_method: str = 'agglomerative',
        distance_threshold: float = 0.5,
        min_cluster_size: int = 2
    ):
        """Initialize ML series detector.
        
        Args:
            model_name: Sentence transformer model
            clustering_method: 'agglomerative' or 'dbscan'
            distance_threshold: Max distance for same cluster
            min_cluster_size: Minimum files per cluster
        
        Raises:
            ImportError: If sentence-transformers/scikit-learn not available
        """
        if SentenceTransformer is None:
            raise ImportError(
                "sentence-transformers required: "
                "pip install sentence-transformers"
            )
        
        if AgglomerativeClustering is None or DBSCAN is None:
            raise ImportError(
                "scikit-learn required: "
                "pip install scikit-learn"
            )
        
        self.model_name = model_name
        self.clustering_method = clustering_method
        self.distance_threshold = distance_threshold
        self.min_cluster_size = min_cluster_size
        
        # Lazy load model
        self._model: Optional[SentenceTransformer] = None
        self._model_loaded = False
    
    def _load_model(self):
        """Load sentence transformer model (lazy)."""
        if not self._model_loaded:
            logging.info(f"Loading model: {self.model_name}")
            self._model = SentenceTransformer(self.model_name)
            self._model_loaded = True
            logging.info(f"Model loaded: {self.MODELS.get(self.model_name, {}).get('description', 'Unknown')}")
    
    def preprocess_filename(self, file_path: Path) -> str:
        """Extract meaningful text from filename.
        
        Args:
            file_path: Path to file
        
        Returns:
            Preprocessed string
        """
        name = file_path.stem
        
        # Remove common patterns
        patterns_to_remove = [
            r'\d{4}',  # Years
            r'#?\d{1,4}',  # Issue numbers
            r'\bv\d+\b',  # Volume markers
            r'\b(c2c|digital|HD|web|cbz|cbr)\b',  # Format markers
            r'\([^)]*\)',  # Parenthetical content
            r'\[[^\]]*\]',  # Bracketed content
        ]
        
        for pattern in patterns_to_remove:
            name = re.sub(pattern, '', name, flags=re.IGNORECASE)
        
        # Normalize whitespace and special chars
        name = re.sub(r'[_\-\.]+', ' ', name)
        name = re.sub(r'\s+', ' ', name)
        name = name.strip()
        
        return name
    
    def compute_embedding(self, text: str) -> np.ndarray:
        """Compute embedding for text.
        
        Args:
            text: Input text
        
        Returns:
            Embedding vector
        """
        self._load_model()
        return self._model.encode([text])[0]
    
    def compute_embeddings_batch(self, texts: List[str]) -> np.ndarray:
        """Compute embeddings for multiple texts.
        
        Args:
            texts: List of input texts
        
        Returns:
            Matrix of embeddings (n_samples, embedding_dim)
        """
        self._load_model()
        
        # Batch encoding is much faster
        embeddings = self._model.encode(
            texts,
            show_progress_bar=True,
            batch_size=32
        )
        
        return embeddings
    
    def cluster_embeddings(
        self,
        embeddings: np.ndarray
    ) -> Tuple[np.ndarray, float]:
        """Cluster embeddings into series groups.
        
        Args:
            embeddings: Matrix of embeddings
        
        Returns:
            Tuple of (cluster_labels, silhouette_score)
        """
        if len(embeddings) < 2:
            return np.array([0] * len(embeddings)), 1.0
        
        if self.clustering_method == 'agglomerative':
            # Agglomerative clustering (hierarchical)
            clusterer = AgglomerativeClustering(
                n_clusters=None,
                distance_threshold=self.distance_threshold,
                linkage='average',
                metric='cosine'
            )
            labels = clusterer.fit_predict(embeddings)
        
        elif self.clustering_method == 'dbscan':
            # DBSCAN (density-based)
            clusterer = DBSCAN(
                eps=self.distance_threshold,
                min_samples=self.min_cluster_size,
                metric='cosine'
            )
            labels = clusterer.fit_predict(embeddings)
        
        else:
            raise ValueError(f"Invalid clustering method: {self.clustering_method}")
        
        # Calculate silhouette score (measure of cluster quality)
        try:
            if len(set(labels)) > 1:  # Need at least 2 clusters
                score = silhouette_score(embeddings, labels, metric='cosine')
            else:
                score = 0.0
        except:
            score = 0.0
        
        return labels, score
    
    def extract_series_name(self, files: List[Path]) -> str:
        """Extract common series name from file group.
        
        Args:
            files: List of files in cluster
        
        Returns:
            Series name
        """
        if not files:
            return "Unknown Series"
        
        # Preprocess all filenames
        names = [self.preprocess_filename(f) for f in files]
        
        # Find common prefix (longest common substring)
        if len(names) == 1:
            return names[0] or files[0].stem
        
        # Split into words
        word_lists = [name.lower().split() for name in names]
        
        # Find common words (appearing in all files)
        common_words = set(word_lists[0])
        for words in word_lists[1:]:
            common_words &= set(words)
        
        if common_words:
            # Reconstruct name from common words (preserve order from first file)
            first_words = names[0].lower().split()
            series_words = [w for w in first_words if w in common_words]
            return ' '.join(series_words).title()
        
        # Fallback: use first file's name
        return names[0] or files[0].stem
    
    def detect_series(self, files: List[Path]) -> List[SeriesCluster]:
        """Detect series from file list.
        
        Args:
            files: List of comic file paths
        
        Returns:
            List of detected series clusters
        """
        if not files:
            return []
        
        logging.info(f"Detecting series for {len(files)} files")
        
        # Preprocess filenames
        preprocessed = [self.preprocess_filename(f) for f in files]
        
        # Compute embeddings
        logging.info("Computing embeddings...")
        embeddings = self.compute_embeddings_batch(preprocessed)
        
        # Cluster
        logging.info("Clustering...")
        labels, silhouette = self.cluster_embeddings(embeddings)
        
        logging.info(f"Found {len(set(labels))} clusters (silhouette score: {silhouette:.3f})")
        
        # Group files by cluster
        clusters: Dict[int, List[Path]] = {}
        for file, label in zip(files, labels):
            if label not in clusters:
                clusters[label] = []
            clusters[label].append(file)
        
        # Create SeriesCluster objects
        series_list = []
        for cluster_id, cluster_files in clusters.items():
            # Skip noise points (DBSCAN label -1)
            if cluster_id == -1:
                continue
            
            # Skip small clusters
            if len(cluster_files) < self.min_cluster_size:
                continue
            
            # Extract series name
            series_name = self.extract_series_name(cluster_files)
            
            # Calculate confidence (based on cluster size and silhouette)
            # Larger clusters and higher silhouette = higher confidence
            size_factor = min(len(cluster_files) / 10.0, 1.0)
            confidence = (size_factor + max(silhouette, 0)) / 2.0
            
            # Sort files naturally
            sorted_files = sorted(cluster_files, key=lambda f: f.name)
            
            series = SeriesCluster(
                series_id=cluster_id,
                series_name=series_name,
                files=sorted_files,
                confidence=confidence,
                metadata={
                    'file_count': len(cluster_files),
                    'silhouette_score': silhouette,
                    'clustering_method': self.clustering_method,
                }
            )
            
            series_list.append(series)
        
        # Sort by confidence
        series_list.sort(key=lambda s: s.confidence, reverse=True)
        
        return series_list
    
    async def detect_series_async(self, files: List[Path]) -> List[SeriesCluster]:
        """Async version of detect_series."""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self.detect_series, files)


class RuleBasedSeriesDetector:
    """Fallback series detector using pattern matching."""
    
    # Common series name patterns
    PATTERNS = [
        # "Series Name #123"
        r'^(.+?)\s*#\d+',
        # "Series Name - 123"
        r'^(.+?)\s*-\s*\d+',
        # "Series Name v2 #123"
        r'^(.+?)\s+v\d+\s*#?\d+',
        # "Series Name (2020) #123"
        r'^(.+?)\s*\(\d{4}\)\s*#?\d+',
    ]
    
    def __init__(self, min_cluster_size: int = 2):
        """Initialize rule-based detector.
        
        Args:
            min_cluster_size: Minimum files per series
        """
        self.min_cluster_size = min_cluster_size
    
    def extract_series_name(self, filename: str) -> Optional[str]:
        """Extract series name using patterns.
        
        Args:
            filename: File name (no extension)
        
        Returns:
            Series name or None
        """
        for pattern in self.PATTERNS:
            match = re.match(pattern, filename, re.IGNORECASE)
            if match:
                series_name = match.group(1).strip()
                # Clean up common artifacts
                series_name = re.sub(r'\s+', ' ', series_name)
                return series_name
        
        return None
    
    def detect_series(self, files: List[Path]) -> List[SeriesCluster]:
        """Detect series using pattern matching.
        
        Args:
            files: List of comic file paths
        
        Returns:
            List of series clusters
        """
        # Group by series name
        series_groups: Dict[str, List[Path]] = {}
        uncategorized = []
        
        for file in files:
            series_name = self.extract_series_name(file.stem)
            if series_name:
                if series_name not in series_groups:
                    series_groups[series_name] = []
                series_groups[series_name].append(file)
            else:
                uncategorized.append(file)
        
        # Create SeriesCluster objects
        clusters = []
        for idx, (series_name, series_files) in enumerate(series_groups.items()):
            if len(series_files) >= self.min_cluster_size:
                sorted_files = sorted(series_files, key=lambda f: f.name)
                
                cluster = SeriesCluster(
                    series_id=idx,
                    series_name=series_name,
                    files=sorted_files,
                    confidence=0.7,  # Medium confidence for rule-based
                    metadata={
                        'file_count': len(series_files),
                        'method': 'rule_based',
                    }
                )
                clusters.append(cluster)
        
        # Add uncategorized as separate cluster if large enough
        if len(uncategorized) >= self.min_cluster_size:
            cluster = SeriesCluster(
                series_id=len(clusters),
                series_name="Uncategorized",
                files=sorted(uncategorized, key=lambda f: f.name),
                confidence=0.3,
                metadata={
                    'file_count': len(uncategorized),
                    'method': 'rule_based',
                }
            )
            clusters.append(cluster)
        
        return clusters


async def detect_series(
    files: List[Path],
    method: str = 'ml',
    model_name: str = 'all-MiniLM-L6-v2',
    distance_threshold: float = 0.5,
    min_cluster_size: int = 2
) -> List[SeriesCluster]:
    """High-level series detection function.
    
    Args:
        files: List of comic file paths
        method: 'ml' (ML-based) or 'rules' (pattern-based)
        model_name: Sentence transformer model (ML only)
        distance_threshold: Clustering threshold (ML only)
        min_cluster_size: Minimum files per series
    
    Returns:
        List of series clusters
    """
    if method == 'ml':
        try:
            detector = MLSeriesDetector(
                model_name=model_name,
                distance_threshold=distance_threshold,
                min_cluster_size=min_cluster_size
            )
            return await detector.detect_series_async(files)
        except ImportError as e:
            logging.warning(f"ML detection unavailable: {e}. Falling back to rule-based.")
            method = 'rules'
    
    if method == 'rules':
        detector = RuleBasedSeriesDetector(min_cluster_size=min_cluster_size)
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, detector.detect_series, files)
    
    raise ValueError(f"Invalid method: {method}")


__all__ = [
    "SeriesCluster",
    "MLSeriesDetector",
    "RuleBasedSeriesDetector",
    "detect_series",
]
