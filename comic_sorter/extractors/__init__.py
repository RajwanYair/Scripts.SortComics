"""Metadata and cover extraction modules."""

from .covers import CoverExtractor, extract_covers_batch
from .metadata import AsyncMetadataExtractor, Metadata

__all__ = [
    "CoverExtractor",
    "extract_covers_batch",
    "AsyncMetadataExtractor",
    "Metadata",
]
