"""
Cover extraction and thumbnail generation for comic files.

Supports extraction from CBZ, CBR, PDF, and EPUB formats with
thumbnail generation and perceptual hashing for duplicate detection.
"""

import asyncio
import logging
from io import BytesIO
from pathlib import Path
from typing import Optional, Tuple
from zipfile import ZipFile

try:
    from PIL import Image
except ImportError:
    Image = None

try:
    import imagehash
except ImportError:
    imagehash = None


class CoverExtractor:
    """Extract and process cover images from comic files."""
    
    def __init__(
        self,
        thumbnail_size: Tuple[int, int] = (300, 450),
        thumbnail_format: str = "webp",
        thumbnail_quality: int = 85
    ):
        """Initialize cover extractor.
        
        Args:
            thumbnail_size: Target (width, height) for thumbnails
            thumbnail_format: Output format (webp, jpeg, png)
            thumbnail_quality: Quality (1-100)
        """
        self.thumbnail_size = thumbnail_size
        self.thumbnail_format = thumbnail_format
        self.thumbnail_quality = thumbnail_quality
        
        if Image is None:
            raise ImportError("Pillow is required for cover extraction: pip install pillow")
    
    def extract_cover(self, file_path: Path) -> Optional[Image.Image]:
        """Extract cover image from file.
        
        Args:
            file_path: Path to comic file
        
        Returns:
            PIL Image object or None
        """
        suffix = file_path.suffix.lower()
        
        try:
            if suffix == '.cbz':
                return self._extract_cbz_cover(file_path)
            elif suffix == '.cbr':
                return self._extract_cbr_cover(file_path)
            elif suffix == '.pdf':
                return self._extract_pdf_cover(file_path)
            elif suffix == '.epub':
                return self._extract_epub_cover(file_path)
            else:
                logging.warning(f"Unsupported format: {suffix}")
                return None
        except Exception as e:
            logging.error(f"Cover extraction failed for {file_path.name}: {e}")
            return None
    
    def _extract_cbz_cover(self, file_path: Path) -> Optional[Image.Image]:
        """Extract cover from CBZ file."""
        try:
            with ZipFile(file_path, 'r') as zf:
                # Get list of image files
                images = sorted([
                    name for name in zf.namelist()
                    if name.lower().endswith(('.jpg', '.jpeg', '.png', '.webp'))
                    and not name.startswith('__MACOSX')
                ])
                
                if not images:
                    return None
                
                # First image is usually the cover
                with zf.open(images[0]) as img_file:
                    return Image.open(BytesIO(img_file.read()))
        except Exception as e:
            logging.debug(f"CBZ cover extraction failed: {e}")
            return None
    
    def _extract_cbr_cover(self, file_path: Path) -> Optional[Image.Image]:
        """Extract cover from CBR file (requires unrar)."""
        try:
            import rarfile
            with rarfile.RarFile(file_path) as rf:
                images = sorted([
                    name for name in rf.namelist()
                    if name.lower().endswith(('.jpg', '.jpeg', '.png', '.webp'))
                ])
                
                if not images:
                    return None
                
                with rf.open(images[0]) as img_file:
                    return Image.open(BytesIO(img_file.read()))
        except ImportError:
            logging.warning("rarfile not available for CBR extraction")
            return None
        except Exception as e:
            logging.debug(f"CBR cover extraction failed: {e}")
            return None
    
    def _extract_pdf_cover(self, file_path: Path) -> Optional[Image.Image]:
        """Extract first page from PDF."""
        try:
            import pikepdf
            with pikepdf.open(file_path) as pdf:
                if len(pdf.pages) == 0:
                    return None
                
                # Get first page
                page = pdf.pages[0]
                
                # Extract images from page
                for image_key in page.images.keys():
                    raw_image = page.images[image_key]
                    pil_image = raw_image.as_pil_image()
                    return pil_image
                
                return None
        except Exception as e:
            logging.debug(f"PDF cover extraction failed: {e}")
            return None
    
    def _extract_epub_cover(self, file_path: Path) -> Optional[Image.Image]:
        """Extract cover from EPUB."""
        try:
            with ZipFile(file_path, 'r') as zf:
                # Look for cover in common locations
                cover_candidates = [
                    'cover.jpg', 'cover.jpeg', 'cover.png',
                    'OEBPS/cover.jpg', 'OEBPS/Images/cover.jpg',
                ]
                
                for candidate in cover_candidates:
                    if candidate in zf.namelist():
                        with zf.open(candidate) as img_file:
                            return Image.open(BytesIO(img_file.read()))
                
                # Fallback: first image in OEBPS/Images/
                images = [
                    name for name in zf.namelist()
                    if 'Images' in name and name.lower().endswith(('.jpg', '.jpeg', '.png'))
                ]
                
                if images:
                    with zf.open(images[0]) as img_file:
                        return Image.open(BytesIO(img_file.read()))
                
                return None
        except Exception as e:
            logging.debug(f"EPUB cover extraction failed: {e}")
            return None
    
    def create_thumbnail(self, image: Image.Image) -> Image.Image:
        """Create thumbnail from image.
        
        Args:
            image: Source PIL Image
        
        Returns:
            Thumbnail Image
        """
        # Create copy to avoid modifying original
        thumb = image.copy()
        
        # Resize maintaining aspect ratio
        thumb.thumbnail(self.thumbnail_size, Image.Resampling.LANCZOS)
        
        return thumb
    
    def save_cover(
        self,
        image: Image.Image,
        output_path: Path,
        create_thumbnail: bool = True
    ) -> Optional[Path]:
        """Save cover image to file.
        
        Args:
            image: PIL Image to save
            output_path: Output file path
            create_thumbnail: Whether to create thumbnail
        
        Returns:
            Path to saved file
        """
        try:
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Create thumbnail if requested
            if create_thumbnail:
                image = self.create_thumbnail(image)
            
            # Convert RGBA to RGB for JPEG
            if self.thumbnail_format == 'jpeg' and image.mode == 'RGBA':
                rgb_image = Image.new('RGB', image.size, (255, 255, 255))
                rgb_image.paste(image, mask=image.split()[3])
                image = rgb_image
            
            # Save with format-specific options
            save_kwargs = {}
            if self.thumbnail_format in ('jpeg', 'webp'):
                save_kwargs['quality'] = self.thumbnail_quality
            if self.thumbnail_format == 'webp':
                save_kwargs['method'] = 6  # Best compression
            
            image.save(output_path, format=self.thumbnail_format.upper(), **save_kwargs)
            
            return output_path
        except Exception as e:
            logging.error(f"Failed to save cover: {e}")
            return None
    
    def compute_phash(self, image: Image.Image) -> Optional[str]:
        """Compute perceptual hash for duplicate detection.
        
        Args:
            image: PIL Image
        
        Returns:
            Hex string of perceptual hash
        """
        if imagehash is None:
            logging.warning("imagehash not available, install with: pip install imagehash")
            return None
        
        try:
            # Use perceptual hash (most robust)
            phash = imagehash.phash(image, hash_size=8)
            return str(phash)
        except Exception as e:
            logging.error(f"Perceptual hash computation failed: {e}")
            return None
    
    async def extract_cover_async(self, file_path: Path) -> Optional[Image.Image]:
        """Async version of extract_cover."""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self.extract_cover, file_path)
    
    async def process_file_async(
        self,
        file_path: Path,
        output_dir: Path
    ) -> dict:
        """Extract cover, create thumbnail, and compute hash.
        
        Args:
            file_path: Source comic file
            output_dir: Directory for thumbnails
        
        Returns:
            Dict with cover_path, thumbnail_path, phash
        """
        result = {
            'file': file_path,
            'cover_extracted': False,
            'thumbnail_path': None,
            'phash': None,
            'error': None
        }
        
        try:
            # Extract cover
            cover = await self.extract_cover_async(file_path)
            if cover is None:
                result['error'] = "No cover found"
                return result
            
            result['cover_extracted'] = True
            
            # Save thumbnail
            thumb_filename = f"{file_path.stem}_thumb.{self.thumbnail_format}"
            thumb_path = output_dir / thumb_filename
            
            saved_path = await asyncio.get_event_loop().run_in_executor(
                None,
                self.save_cover,
                cover,
                thumb_path,
                True
            )
            
            if saved_path:
                result['thumbnail_path'] = saved_path
            
            # Compute perceptual hash
            phash = self.compute_phash(cover)
            if phash:
                result['phash'] = phash
            
        except Exception as e:
            result['error'] = str(e)
            logging.error(f"Error processing {file_path.name}: {e}")
        
        return result


async def extract_covers_batch(
    files: list[Path],
    output_dir: Path,
    max_concurrent: int = 10
) -> list[dict]:
    """Extract covers from multiple files concurrently.
    
    Args:
        files: List of comic file paths
        output_dir: Output directory for thumbnails
        max_concurrent: Max concurrent extractions
    
    Returns:
        List of result dictionaries
    """
    extractor = CoverExtractor()
    output_dir.mkdir(parents=True, exist_ok=True)
    
    semaphore = asyncio.Semaphore(max_concurrent)
    
    async def process_with_semaphore(file_path):
        async with semaphore:
            return await extractor.process_file_async(file_path, output_dir)
    
    tasks = [process_with_semaphore(f) for f in files]
    
    # Use tqdm if available
    try:
        from tqdm.asyncio import tqdm
        results = await tqdm.gather(*tasks, desc="Extracting covers")
    except ImportError:
        results = await asyncio.gather(*tasks)
    
    return results


__all__ = [
    "CoverExtractor",
    "extract_covers_batch",
]
