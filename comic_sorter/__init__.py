"""
Comic Book Sorter v3.0.0 - Modern Comic Organizer
==================================================

A high-performance, async-first utility for organizing comic books,
ebooks, and documents using ML-based grouping and metadata extraction.

Features:
- 5-10x faster than v2.x (async I/O, connection pooling)
- Type-safe Pydantic configuration (TOML)
- ML-based series detection (sentence-transformers)
- Perceptual duplicate detection (imagehash)
- Cover extraction with thumbnails
- Comprehensive metadata extraction
- Modern Python package structure

Example:
    >>> from comic_sorter import organize, find_duplicates, detect_series
    >>> 
    >>> # Organize with ML grouping
    >>> organize("/comics", "/organized", algorithm="ml_based")
    >>> 
    >>> # Find perceptual duplicates
    >>> duplicates = find_duplicates("/comics", method="perceptual", algorithm="phash")
    >>> 
    >>> # Detect series automatically
    >>> import asyncio
    >>> series = asyncio.run(detect_series("/comics", method="ml"))
"""

__version__ = "3.0.0"
__author__ = "Comic Sorting Project"
__license__ = "MIT"

# Core exports
from comic_sorter.config import load_config, Config
from comic_sorter.operations import (
    organize,
    organize_async,
    find_duplicates,
    find_duplicates_async,
    detect_series_async,
    DuplicateGroup,
    SeriesCluster,
)
from comic_sorter.extractors import CoverExtractor, extract_covers_batch

__all__ = [
    "__version__",
    # Config
    "load_config",
    "Config",
    # Operations
    "organize",
    "organize_async",
    "find_duplicates",
    "find_duplicates_async",
    "detect_series_async",
    # Data classes
    "DuplicateGroup",
    "SeriesCluster",
    # Extractors
    "CoverExtractor",
    "extract_covers_batch",
]
