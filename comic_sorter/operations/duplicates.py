"""
Perceptual duplicate detection for comic files.

Uses image hashing algorithms (dhash, phash, ahash, whash) to detect
visually similar covers even if files have different sizes or formats.
"""

import asyncio
import logging
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

try:
    import imagehash
    from PIL import Image
except ImportError:
    imagehash = None
    Image = None


@dataclass
class DuplicateGroup:
    """Group of duplicate files."""
    representative: Path  # File to keep
    duplicates: List[Path]  # Files that are duplicates
    similarity: float  # Average similarity score (0-1)
    hash_value: str  # Hash of representative file


class PerceptualDuplicateDetector:
    """Detect duplicate images using perceptual hashing."""
    
    # Hash algorithms with their properties
    ALGORITHMS = {
        'dhash': {
            'func': lambda img, size: imagehash.dhash(img, hash_size=size),
            'description': 'Difference hash (gradient-based, fast)',
            'max_distance': 64,  # For 8x8 hash
        },
        'phash': {
            'func': lambda img, size: imagehash.phash(img, hash_size=size),
            'description': 'Perceptual hash (DCT-based, robust)',
            'max_distance': 64,
        },
        'ahash': {
            'func': lambda img, size: imagehash.average_hash(img, hash_size=size),
            'description': 'Average hash (simple, very fast)',
            'max_distance': 64,
        },
        'whash': {
            'func': lambda img, size: imagehash.whash(img, hash_size=size),
            'description': 'Wavelet hash (Haar wavelet, accurate)',
            'max_distance': 64,
        },
    }
    
    def __init__(
        self,
        method: str = 'phash',
        hash_size: int = 8,
        threshold: int = 10
    ):
        """Initialize duplicate detector.
        
        Args:
            method: Hash algorithm (dhash, phash, ahash, whash)
            hash_size: Hash size (8, 16, 32) - larger is more sensitive
            threshold: Hamming distance threshold (0-64)
                      0 = identical only
                      10 = very similar
                      20 = similar
                      30+ = loose matching
        
        Raises:
            ImportError: If imagehash/PIL not available
            ValueError: If invalid method
        """
        if imagehash is None or Image is None:
            raise ImportError(
                "imagehash and Pillow required: "
                "pip install imagehash pillow"
            )
        
        if method not in self.ALGORITHMS:
            raise ValueError(
                f"Invalid method '{method}'. "
                f"Choose from: {', '.join(self.ALGORITHMS.keys())}"
            )
        
        self.method = method
        self.hash_size = hash_size
        self.threshold = threshold
        self._hash_func = self.ALGORITHMS[method]['func']
        
        # Calculate max possible distance based on hash_size
        # For hash_size=8, we get 8x8=64 bits, so max distance is 64
        self.max_distance = hash_size * hash_size
    
    def compute_hash(self, image_path: Path) -> Optional[imagehash.ImageHash]:
        """Compute perceptual hash for image.
        
        Args:
            image_path: Path to image file
        
        Returns:
            ImageHash object or None on error
        """
        try:
            img = Image.open(image_path)
            return self._hash_func(img, self.hash_size)
        except Exception as e:
            logging.debug(f"Failed to hash {image_path.name}: {e}")
            return None
    
    def compute_hash_from_image(self, image: Image.Image) -> Optional[imagehash.ImageHash]:
        """Compute hash from PIL Image object.
        
        Args:
            image: PIL Image
        
        Returns:
            ImageHash object or None
        """
        try:
            return self._hash_func(image, self.hash_size)
        except Exception as e:
            logging.debug(f"Failed to hash image: {e}")
            return None
    
    def hamming_distance(
        self,
        hash1: imagehash.ImageHash,
        hash2: imagehash.ImageHash
    ) -> int:
        """Calculate Hamming distance between two hashes.
        
        Args:
            hash1: First hash
            hash2: Second hash
        
        Returns:
            Distance (0 = identical, 64 = completely different for 8x8)
        """
        return hash1 - hash2
    
    def similarity_score(self, distance: int) -> float:
        """Convert Hamming distance to similarity score.
        
        Args:
            distance: Hamming distance
        
        Returns:
            Similarity (0.0 = different, 1.0 = identical)
        """
        return 1.0 - (distance / self.max_distance)
    
    def are_duplicates(
        self,
        hash1: imagehash.ImageHash,
        hash2: imagehash.ImageHash
    ) -> bool:
        """Check if two hashes represent duplicates.
        
        Args:
            hash1: First hash
            hash2: Second hash
        
        Returns:
            True if distance <= threshold
        """
        distance = self.hamming_distance(hash1, hash2)
        return distance <= self.threshold
    
    def find_duplicates(
        self,
        file_hashes: Dict[Path, imagehash.ImageHash]
    ) -> List[DuplicateGroup]:
        """Find duplicate groups from file hashes.
        
        Args:
            file_hashes: Dict mapping file paths to their hashes
        
        Returns:
            List of duplicate groups
        """
        # Group files by similar hashes
        processed: Set[Path] = set()
        groups: List[DuplicateGroup] = []
        
        files = list(file_hashes.keys())
        
        for i, file1 in enumerate(files):
            if file1 in processed:
                continue
            
            hash1 = file_hashes[file1]
            duplicates = []
            distances = []
            
            # Compare with remaining files
            for file2 in files[i+1:]:
                if file2 in processed:
                    continue
                
                hash2 = file_hashes[file2]
                if self.are_duplicates(hash1, hash2):
                    duplicates.append(file2)
                    distances.append(self.hamming_distance(hash1, hash2))
                    processed.add(file2)
            
            if duplicates:
                # Calculate average similarity
                avg_distance = sum(distances) / len(distances) if distances else 0
                similarity = self.similarity_score(avg_distance)
                
                group = DuplicateGroup(
                    representative=file1,
                    duplicates=duplicates,
                    similarity=similarity,
                    hash_value=str(hash1)
                )
                groups.append(group)
                processed.add(file1)
        
        return groups
    
    async def compute_hashes_async(
        self,
        files: List[Path],
        max_concurrent: int = 10
    ) -> Dict[Path, imagehash.ImageHash]:
        """Compute hashes for multiple files concurrently.
        
        Args:
            files: List of image file paths
            max_concurrent: Max concurrent hash computations
        
        Returns:
            Dict mapping files to hashes (failed files omitted)
        """
        semaphore = asyncio.Semaphore(max_concurrent)
        
        async def compute_with_semaphore(file_path: Path):
            async with semaphore:
                loop = asyncio.get_event_loop()
                hash_val = await loop.run_in_executor(
                    None,
                    self.compute_hash,
                    file_path
                )
                return file_path, hash_val
        
        tasks = [compute_with_semaphore(f) for f in files]
        
        # Use tqdm if available
        try:
            from tqdm.asyncio import tqdm
            results = await tqdm.gather(*tasks, desc=f"Computing {self.method} hashes")
        except ImportError:
            results = await asyncio.gather(*tasks)
        
        # Filter out None hashes
        return {
            file_path: hash_val
            for file_path, hash_val in results
            if hash_val is not None
        }
    
    async def find_duplicates_async(
        self,
        files: List[Path],
        max_concurrent: int = 10
    ) -> List[DuplicateGroup]:
        """Find duplicates asynchronously.
        
        Args:
            files: List of image file paths
            max_concurrent: Max concurrent operations
        
        Returns:
            List of duplicate groups
        """
        # Compute hashes
        file_hashes = await self.compute_hashes_async(files, max_concurrent)
        
        if not file_hashes:
            logging.warning("No valid hashes computed")
            return []
        
        logging.info(f"Computed {len(file_hashes)}/{len(files)} hashes successfully")
        
        # Find duplicates (CPU-bound, run in executor)
        loop = asyncio.get_event_loop()
        groups = await loop.run_in_executor(
            None,
            self.find_duplicates,
            file_hashes
        )
        
        return groups


class ContentDuplicateDetector:
    """Detect exact duplicates using file content hashing."""
    
    def __init__(self):
        """Initialize content-based detector."""
        pass
    
    async def compute_file_hash(self, file_path: Path) -> Optional[str]:
        """Compute SHA256 hash of file content.
        
        Args:
            file_path: Path to file
        
        Returns:
            Hex string of hash
        """
        import hashlib
        
        try:
            loop = asyncio.get_event_loop()
            return await loop.run_in_executor(
                None,
                self._compute_hash_sync,
                file_path
            )
        except Exception as e:
            logging.error(f"Hash computation failed for {file_path.name}: {e}")
            return None
    
    def _compute_hash_sync(self, file_path: Path) -> str:
        """Synchronous hash computation."""
        import hashlib
        
        hasher = hashlib.sha256()
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(65536), b''):
                hasher.update(chunk)
        return hasher.hexdigest()
    
    async def find_duplicates_async(
        self,
        files: List[Path],
        max_concurrent: int = 10
    ) -> List[DuplicateGroup]:
        """Find exact content duplicates.
        
        Args:
            files: List of file paths
            max_concurrent: Max concurrent hash computations
        
        Returns:
            List of duplicate groups
        """
        semaphore = asyncio.Semaphore(max_concurrent)
        
        async def compute_with_semaphore(file_path: Path):
            async with semaphore:
                hash_val = await self.compute_file_hash(file_path)
                return file_path, hash_val
        
        tasks = [compute_with_semaphore(f) for f in files]
        
        try:
            from tqdm.asyncio import tqdm
            results = await tqdm.gather(*tasks, desc="Computing content hashes")
        except ImportError:
            results = await asyncio.gather(*tasks)
        
        # Group by hash
        hash_groups: Dict[str, List[Path]] = defaultdict(list)
        for file_path, hash_val in results:
            if hash_val:
                hash_groups[hash_val].append(file_path)
        
        # Convert to DuplicateGroup objects
        groups = []
        for hash_val, file_list in hash_groups.items():
            if len(file_list) > 1:
                # Sort by file size (keep smallest) then name
                sorted_files = sorted(
                    file_list,
                    key=lambda f: (f.stat().st_size, f.name)
                )
                
                group = DuplicateGroup(
                    representative=sorted_files[0],
                    duplicates=sorted_files[1:],
                    similarity=1.0,  # Exact match
                    hash_value=hash_val
                )
                groups.append(group)
        
        return groups


async def detect_duplicates(
    files: List[Path],
    method: str = 'perceptual',
    algorithm: str = 'phash',
    threshold: int = 10,
    max_concurrent: int = 10
) -> List[DuplicateGroup]:
    """High-level duplicate detection function.
    
    Args:
        files: List of file paths to check
        method: 'perceptual' or 'content'
        algorithm: For perceptual: dhash, phash, ahash, whash
        threshold: Hamming distance threshold (perceptual only)
        max_concurrent: Max concurrent operations
    
    Returns:
        List of duplicate groups
    """
    if method == 'perceptual':
        detector = PerceptualDuplicateDetector(
            method=algorithm,
            threshold=threshold
        )
    elif method == 'content':
        detector = ContentDuplicateDetector()
    else:
        raise ValueError(f"Invalid method: {method}")
    
    return await detector.find_duplicates_async(files, max_concurrent)


__all__ = [
    "DuplicateGroup",
    "PerceptualDuplicateDetector",
    "ContentDuplicateDetector",
    "detect_duplicates",
]
