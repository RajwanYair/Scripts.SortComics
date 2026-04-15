"""
Utility functions for Comic Book Sorter.

Provides common helper functions for file operations, async utilities,
and general-purpose tools.
"""

import asyncio
import hashlib
import logging
import shutil
import tempfile
import time
from contextlib import asynccontextmanager, contextmanager
from pathlib import Path
from typing import Any, Callable, Optional, TypeVar

T = TypeVar('T')


# ============================================================================
# CONTEXT MANAGERS
# ============================================================================

@contextmanager
def temp_directory(base_path: Path, prefix: str = 'tmp'):
    """Context manager for temporary directories with automatic cleanup.
    
    Args:
        base_path: Base path (uses parent directory)
        prefix: Directory prefix
    
    Yields:
        Path to temporary directory
    
    Example:
        >>> with temp_directory(Path('output.cbz'), 'cbz') as temp_dir:
        ...     # Work with temp_dir
        ...     pass  # Auto-cleaned on exit
    """
    temp_dir = base_path.parent / f'.{prefix}_{base_path.stem}_{int(time.time())}'
    temp_dir.mkdir(parents=True, exist_ok=True)
    try:
        yield temp_dir
    finally:
        if temp_dir.exists():
            shutil.rmtree(str(temp_dir), ignore_errors=True)


def ensure_directory(path: Path) -> Path:
    """Ensure directory exists (create if needed).
    
    Args:
        path: Directory path to ensure
    
    Returns:
        Path object (for chaining)
    """
    path = Path(path)
    path.mkdir(parents=True, exist_ok=True)
    return path


# ============================================================================
# ERROR HANDLING
# ============================================================================

def safe_operation(
    operation: Callable[[], T],
    default: Optional[T] = None,
    error_msg: str = "Operation failed",
    log_level: int = logging.ERROR
) -> Optional[T]:
    """Execute operation with error handling and logging.
    
    Args:
        operation: Callable to execute
        default: Default value on error
        error_msg: Error message template
        log_level: Logging level
    
    Returns:
        Operation result or default on error
    """
    try:
        return operation()
    except Exception as e:
        logging.log(log_level, f"{error_msg}: {e}")
        return default


async def safe_operation_async(
    operation: Callable,
    default: Optional[T] = None,
    error_msg: str = "Operation failed",
    log_level: int = logging.ERROR
) -> Optional[T]:
    """Async version of safe_operation.
    
    Args:
        operation: Async callable to execute
        default: Default value on error
        error_msg: Error message template
        log_level: Logging level
    
    Returns:
        Operation result or default on error
    """
    try:
        if asyncio.iscoroutinefunction(operation):
            return await operation()
        return operation()
    except Exception as e:
        logging.log(log_level, f"{error_msg}: {e}")
        return default


# ============================================================================
# FILE OPERATIONS
# ============================================================================

def compute_file_hash(
    file_path: Path,
    algorithm: str = 'md5',
    chunk_size: int = 8192
) -> Optional[str]:
    """Compute file hash.
    
    Args:
        file_path: File to hash
        algorithm: Hash algorithm ('md5', 'sha256', 'sha1', 'xxhash')
        chunk_size: Read buffer size
    
    Returns:
        Hex digest string or None on error
    """
    try:
        # Use xxhash if available (10x faster than MD5)
        if algorithm == 'xxhash':
            try:
                import xxhash
                hash_func = xxhash.xxh64()
                with open(file_path, 'rb') as f:
                    while chunk := f.read(chunk_size):
                        hash_func.update(chunk)
                return hash_func.hexdigest()
            except ImportError:
                # Fallback to MD5 if xxhash not available
                algorithm = 'md5'
        
        hash_func = getattr(hashlib, algorithm)()
        with open(file_path, 'rb') as f:
            while chunk := f.read(chunk_size):
                hash_func.update(chunk)
        return hash_func.hexdigest()
    except Exception as e:
        logging.warning(f"{algorithm.upper()} computation failed for {file_path.name}: {e}")
        return None


async def compute_file_hash_async(
    file_path: Path,
    algorithm: str = 'md5',
    chunk_size: int = 8192
) -> Optional[str]:
    """Async version of compute_file_hash.
    
    Uses ThreadPoolExecutor for I/O-bound hashing operation.
    
    Args:
        file_path: File to hash
        algorithm: Hash algorithm
        chunk_size: Read buffer size
    
    Returns:
        Hex digest string or None on error
    """
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(
        None,
        compute_file_hash,
        file_path,
        algorithm,
        chunk_size
    )


# ============================================================================
# ASYNC UTILITIES
# ============================================================================

async def gather_with_concurrency(n: int, *tasks):
    """Run async tasks with concurrency limit.
    
    Args:
        n: Maximum concurrent tasks
        *tasks: Coroutines to execute
    
    Returns:
        List of results
    
    Example:
        >>> results = await gather_with_concurrency(
        ...     10,
        ...     *[process_file(f) for f in files]
        ... )
    """
    semaphore = asyncio.Semaphore(n)
    
    async def sem_task(task):
        async with semaphore:
            return await task
    
    return await asyncio.gather(*(sem_task(task) for task in tasks))


@asynccontextmanager
async def async_timer(name: str = "Operation"):
    """Async context manager for timing operations.
    
    Args:
        name: Operation name for logging
    
    Example:
        >>> async with async_timer("File scan"):
        ...     await scan_files()
        # Logs: "File scan completed in 2.34s"
    """
    start = time.time()
    try:
        yield
    finally:
        elapsed = time.time() - start
        logging.info(f"{name} completed in {elapsed:.2f}s")


# ============================================================================
# STRING UTILITIES
# ============================================================================

def truncate_string(s: str, max_length: int = 50, suffix: str = "...") -> str:
    """Truncate string to maximum length.
    
    Args:
        s: String to truncate
        max_length: Maximum length
        suffix: Suffix to add if truncated
    
    Returns:
        Truncated string
    """
    if len(s) <= max_length:
        return s
    return s[:max_length - len(suffix)] + suffix


def sanitize_filename(filename: str, replacement: str = "_") -> str:
    """Sanitize filename by removing invalid characters.
    
    Args:
        filename: Filename to sanitize
        replacement: Replacement for invalid characters
    
    Returns:
        Sanitized filename
    """
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        filename = filename.replace(char, replacement)
    return filename


__all__ = [
    "temp_directory",
    "ensure_directory",
    "safe_operation",
    "safe_operation_async",
    "compute_file_hash",
    "compute_file_hash_async",
    "gather_with_concurrency",
    "async_timer",
    "truncate_string",
    "sanitize_filename",
]
