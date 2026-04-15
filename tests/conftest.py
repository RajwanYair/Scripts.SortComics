"""
Pytest configuration and fixtures for Comic Book Sorter v3.0.0 tests.
"""

import asyncio
import tempfile
import zipfile
from io import BytesIO
from pathlib import Path
from typing import List, Generator

import pytest
from PIL import Image


@pytest.fixture
def event_loop():
    """Create event loop for async tests."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def temp_dir() -> Generator[Path, None, None]:
    """Create temporary directory."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)


@pytest.fixture
def test_image() -> Image.Image:
    """Create test image."""
    img = Image.new('RGB', (800, 1200), color='red')
    return img


@pytest.fixture
def test_image_bytes() -> bytes:
    """Create test image as bytes."""
    img = Image.new('RGB', (800, 1200), color='red')
    buffer = BytesIO()
    img.save(buffer, format='JPEG')
    return buffer.getvalue()


@pytest.fixture
def create_test_cbz(temp_dir: Path, test_image_bytes: bytes):
    """Factory to create test CBZ files."""
    def _create_cbz(filename: str, num_pages: int = 5) -> Path:
        cbz_path = temp_dir / filename
        with zipfile.ZipFile(cbz_path, 'w') as zf:
            for i in range(num_pages):
                zf.writestr(f'page_{i:03d}.jpg', test_image_bytes)
        return cbz_path
    return _create_cbz


@pytest.fixture
def sample_comic_files(temp_dir: Path) -> List[Path]:
    """Create sample comic file structure."""
    files = [
        "Spider-Man #001 (2020).cbz",
        "Spider-Man #002 (2020).cbz",
        "Spider-Man #003 (2020).cbz",
        "Batman #001 (2021).cbz",
        "Batman #002 (2021).cbz",
        "Superman v1 #001.cbz",
        "Wonder Woman (2019) #001.cbz",
        "Random Comic.cbz",
    ]
    
    created_files = []
    for filename in files:
        file_path = temp_dir / filename
        file_path.touch()  # Just create empty files for structure tests
        created_files.append(file_path)
    
    return created_files


@pytest.fixture
def sample_images(temp_dir: Path) -> List[Path]:
    """Create sample images for duplicate detection."""
    images = []
    
    # Create 3 similar images (red)
    for i in range(3):
        img = Image.new('RGB', (100, 100), color='red')
        path = temp_dir / f'red_{i}.jpg'
        img.save(path)
        images.append(path)
    
    # Create 2 similar images (blue)
    for i in range(2):
        img = Image.new('RGB', (100, 100), color='blue')
        path = temp_dir / f'blue_{i}.jpg'
        img.save(path)
        images.append(path)
    
    # Create 1 unique image (green)
    img = Image.new('RGB', (100, 100), color='green')
    path = temp_dir / 'green.jpg'
    img.save(path)
    images.append(path)
    
    return images


@pytest.fixture
def mock_config(temp_dir: Path):
    """Create mock configuration."""
    from comic_sorter.config import ComicSorterConfig
    
    config = ComicSorterConfig.load_default()
    config.general.temp_dir = temp_dir
    return config
