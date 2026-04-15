"""
File grouping with multiple algorithms.

Supports 4 algorithms:
1. simple: Basic string similarity
2. union_find: Disjoint set union for transitive grouping
3. word_based: Word overlap similarity (v2.x default)
4. ml_based: ML embeddings + clustering (NEW in v3.0)
"""

import asyncio
import logging
import re
from collections import defaultdict
from pathlib import Path
from typing import Dict, List

from ..config import Config
from .normalizer import Normalizer


class FileGrouper:
    """Group files by similarity using multiple algorithms.
    
    Supports 4 algorithms:
        1. simple: Basic string similarity
        2. union_find: Disjoint set union for transitive grouping
        3. word_based: Word overlap similarity (v2.x default)
        4. ml_based: ML embeddings + clustering (NEW in v3.0)
        
    Performance:
        - simple: O(n²) - Fast for <1000 files
        - union_find: O(n² * α(n)) - Best for large sets
        - word_based: O(n²) - Balanced accuracy/speed
        - ml_based: O(n * d) - Slow but most accurate
        
    Example:
        >>> grouper = FileGrouper(config)
        >>> groups = await grouper.group_files(files)
        >>> for series, files in groups.items():
        ...     print(f"{series}: {len(files)} files")
    """
    
    def __init__(self, config: Config):
        """Initialize file grouper.
        
        Args:
            config: Configuration object
        """
        self.config = config
        self.algorithm = 'word_based'  # Default algorithm
        self.threshold = 0.7  # Default threshold
        self.normalizer = Normalizer(config)
    
    async def group_files(self, files: List[Path]) -> Dict[str, List[Path]]:
        """Group files using configured algorithm.
        
        Args:
            files: List of file paths
            
        Returns:
            Dictionary mapping group names to file lists
        """
        if not files:
            return {}
        
        # Normalize filenames first
        normalized = {file: self.normalizer.normalize(file.name) for file in files}
        
        # Select algorithm using pattern matching (Python 3.10+)
        match self.algorithm:
            case 'simple':
                groups = await self._group_simple(files, normalized)
            case 'union_find':
                groups = await self._group_union_find(files, normalized)
            case 'word_based':
                groups = await self._group_word_based(files, normalized)
            case 'ml_based':
                groups = await self._group_ml_based(files, normalized)
            case _:
                logging.warning(f"Unknown algorithm '{self.algorithm}', using word_based")
                groups = await self._group_word_based(files, normalized)
        
        return groups
    
    async def _group_simple(self, files: List[Path], normalized: Dict[Path, str]) -> Dict[str, List[Path]]:
        """Simple grouping: exact prefix match."""
        groups = defaultdict(list)
        
        for file in files:
            norm = normalized[file]
            # Extract series name (everything before numbers)
            match = re.match(r'^(.*?)\s*\d+', norm)
            if match:
                series = match.group(1).strip()
            else:
                series = Path(norm).stem
            
            groups[series].append(file)
        
        return dict(groups)
    
    async def _group_union_find(self, files: List[Path], normalized: Dict[Path, str]) -> Dict[str, List[Path]]:
        """Union-Find algorithm for transitive grouping."""
        # Parent pointers for union-find
        parent = {file: file for file in files}
        
        def find(x):
            """Find root with path compression."""
            if parent[x] != x:
                parent[x] = find(parent[x])
            return parent[x]
        
        def union(x, y):
            """Union two sets."""
            root_x, root_y = find(x), find(y)
            if root_x != root_y:
                parent[root_x] = root_y
        
        # Compute similarities and union similar files
        for i, file1 in enumerate(files):
            for file2 in files[i+1:]:
                sim = self._compute_similarity(normalized[file1], normalized[file2])
                if sim >= self.threshold:
                    union(file1, file2)
        
        # Group by root
        groups = defaultdict(list)
        for file in files:
            root = find(file)
            root_name = normalized[root].split()[0]  # Use first word as group name
            groups[root_name].append(file)
        
        return dict(groups)
    
    async def _group_word_based(self, files: List[Path], normalized: Dict[Path, str]) -> Dict[str, List[Path]]:
        """Word-based grouping (v2.x algorithm)."""
        groups = defaultdict(list)
        word_counts = defaultdict(lambda: defaultdict(int))
        
        # Count word occurrences
        for file, norm in normalized.items():
            words = set(re.findall(r'\w+', norm.lower()))
            for word in words:
                if len(word) > 2:  # Skip short words
                    word_counts[word][file] += 1
        
        # Find most common words for each file
        for file, norm in normalized.items():
            words = set(re.findall(r'\w+', norm.lower()))
            best_word = None
            best_count = 0
            
            for word in words:
                if len(word) > 2:
                    count = len(word_counts[word])
                    if count > best_count:
                        best_count = count
                        best_word = word
            
            if best_word and best_count >= 2:
                groups[best_word.title()].append(file)
            else:
                # Standalone file
                groups[Path(norm).stem].append(file)
        
        return dict(groups)
    
    async def _group_ml_based(self, files: List[Path], normalized: Dict[Path, str]) -> Dict[str, List[Path]]:
        """ML-based grouping using embeddings (NEW in v3.0).
        
        Note: Requires sentence-transformers (optional dependency).
        Falls back to word_based if not available.
        """
        try:
            # Try to import sentence transformers
            from sentence_transformers import SentenceTransformer
            import numpy as np
            from sklearn.cluster import AgglomerativeClustering
            
            # Load model (cached after first load)
            model = SentenceTransformer('all-MiniLM-L6-v2')
            
            # Generate embeddings
            texts = [normalized[file] for file in files]
            embeddings = model.encode(texts)
            
            # Cluster using agglomerative clustering
            clustering = AgglomerativeClustering(
                n_clusters=None,
                distance_threshold=1.0 - self.threshold,
                linkage='average'
            )
            labels = clustering.fit_predict(embeddings)
            
            # Group by cluster labels
            groups = defaultdict(list)
            for file, label in zip(files, labels):
                # Use first file's stem as group name
                if not groups[f"Series_{label}"]:
                    group_name = Path(normalized[file]).stem.split()[0]
                    groups[group_name].append(file)
                else:
                    # Add to existing group
                    group_name = list(groups.keys())[label]
                    groups[group_name].append(file)
            
            return dict(groups)
            
        except ImportError:
            logging.warning("ML-based grouping requires sentence-transformers, falling back to word_based")
            return await self._group_word_based(files, normalized)
    
    def _compute_similarity(self, text1: str, text2: str) -> float:
        """Compute similarity between two strings (Jaccard similarity)."""
        words1 = set(re.findall(r'\w+', text1.lower()))
        words2 = set(re.findall(r'\w+', text2.lower()))
        
        if not words1 or not words2:
            return 0.0
        
        intersection = words1 & words2
        union = words1 | words2
        
        return len(intersection) / len(union) if union else 0.0


__all__ = [
    "FileGrouper",
]
