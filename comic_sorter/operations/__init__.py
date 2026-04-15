"""High-level comic organization operations."""

import asyncio
import logging
from pathlib import Path
from typing import Dict, List, Optional

from .duplicates import detect_duplicates, DuplicateGroup
from .series_detection import detect_series, SeriesCluster
from .organizer import ComicSorter
from .search import search_collection, SearchQuery, SearchResult


async def organize_async(
    source_dir: Path,
    output_dir: Path,
    algorithm: str = "simple",
    dry_run: bool = False,
    **kwargs
) -> Dict:
    """Organize comic files.
    
    Args:
        source_dir: Source directory
        output_dir: Output directory
        algorithm: Grouping algorithm (simple, union_find, word_based, ml_based)
        dry_run: Don't move files
        **kwargs: Additional options (profile, config_file, etc.)
    
    Returns:
        Dict with operation results
    """
    from ..config import load_config
    
    # Load config
    config_file = kwargs.get('config_file')
    profile = kwargs.get('profile')
    config = load_config(config_file, profile)
    
    # TODO: Implement full organization logic
    # 1. Scan source directory
    # 2. Normalize filenames
    # 3. Group files using selected algorithm
    # 4. Extract metadata if enabled
    # 5. Create output structure
    # 6. Move/copy files
    
    logging.info(f"Organizing {source_dir} -> {output_dir} (algorithm: {algorithm})")
    
    return {
        "files_processed": 0,
        "groups_created": 0,
        "errors": [],
        "dry_run": dry_run,
    }


def organize(
    source_dir: Path,
    output_dir: Path,
    algorithm: str = "simple",
    dry_run: bool = False,
    **kwargs
) -> Dict:
    """Synchronous wrapper for organize_async."""
    return asyncio.run(organize_async(
        source_dir, output_dir, algorithm, dry_run, **kwargs
    ))


async def find_duplicates_async(
    directory: Path,
    method: str = "perceptual",
    algorithm: str = "phash",
    threshold: int = 10,
    **kwargs
) -> List[DuplicateGroup]:
    """Find duplicate files.
    
    Args:
        directory: Directory to scan
        method: Detection method ('perceptual' or 'content')
        algorithm: Hash algorithm for perceptual (dhash, phash, ahash, whash)
        threshold: Hamming distance threshold (0-64)
        **kwargs: Additional options
    
    Returns:
        List of DuplicateGroup objects
    """
    # Scan directory for image files
    image_extensions = {'.jpg', '.jpeg', '.png', '.webp', '.bmp', '.gif'}
    files = [
        f for f in directory.rglob('*')
        if f.is_file() and f.suffix.lower() in image_extensions
    ]
    
    if not files:
        logging.warning(f"No image files found in {directory}")
        return []
    
    logging.info(f"Scanning {len(files)} images for duplicates (method: {method})")
    
    # Detect duplicates
    max_concurrent = kwargs.get('max_concurrent', 10)
    groups = await detect_duplicates(
        files,
        method=method,
        algorithm=algorithm,
        threshold=threshold,
        max_concurrent=max_concurrent
    )
    
    logging.info(f"Found {len(groups)} duplicate groups")
    
    return groups


def find_duplicates(
    directory: Path,
    method: str = "perceptual",
    algorithm: str = "phash",
    threshold: int = 10,
    **kwargs
) -> List[DuplicateGroup]:
    """Synchronous wrapper for find_duplicates_async."""
    return asyncio.run(find_duplicates_async(
        directory, method, algorithm, threshold, **kwargs
    ))


async def detect_series_async(
    directory: Path,
    method: str = "ml",
    model_name: str = "all-MiniLM-L6-v2",
    distance_threshold: float = 0.5,
    min_cluster_size: int = 2,
    **kwargs
) -> List[SeriesCluster]:
    """Detect comic series in directory.
    
    Args:
        directory: Directory to scan
        method: 'ml' (ML-based) or 'rules' (pattern-based)
        model_name: Sentence transformer model
        distance_threshold: Clustering threshold
        min_cluster_size: Minimum files per series
        **kwargs: Additional options
    
    Returns:
        List of SeriesCluster objects
    """
    # Scan for comic files
    comic_extensions = {'.cbz', '.cbr', '.cb7', '.cbt', '.pdf', '.epub'}
    files = [
        f for f in directory.rglob('*')
        if f.is_file() and f.suffix.lower() in comic_extensions
    ]
    
    if not files:
        logging.warning(f"No comic files found in {directory}")
        return []
    
    logging.info(f"Detecting series for {len(files)} comics (method: {method})")
    
    # Detect series
    clusters = await detect_series(
        files,
        method=method,
        model_name=model_name,
        distance_threshold=distance_threshold,
        min_cluster_size=min_cluster_size
    )
    
    logging.info(f"Detected {len(clusters)} series")
    
    return clusters


__all__ = [
    "organize",
    "organize_async",
    "find_duplicates",
    "find_duplicates_async",
    "detect_series_async",
    "DuplicateGroup",
    "SeriesCluster",
]
