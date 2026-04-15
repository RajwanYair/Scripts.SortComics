# Enhancement Implementation Plan

Based on review of all project documentation, this plan addresses identified gaps and implements planned improvements.

## Phase 1: Fix Existing Test Failures (IMMEDIATE)

### Current Status
- **50 tests total**: 46 passing, 4 errors, 0 failures, 1 skip
- **Success rate**: 92%
- **Target**: 100% (50/50 passing)

### Issues to Fix

#### 1. MetadataExtractor Class (4 test errors)
**Problem:** Tests expecting metadata extraction fail
**Files affected:** `test_comic_sorter.py` lines ~470-520
**Solution:**
```python
# Implement missing methods in MetadataExtractor class:
- extract_from_file() - Main extraction method
- _extract_from_cbz() - CBZ-specific extraction
- _extract_from_pdf() - PDF-specific extraction  
- _extract_from_epub() - EPUB-specific extraction
- _fallback_metadata() - Filename-based fallback
```

**Test cases:**
- test_fallback_metadata - ✅ Should pass after fix
- test_extract_from_nonexistent - ✅ Should pass after fix
- test_extract_different_formats - ✅ Should pass after fix
- test_extract_with_hash_in_filename - ✅ Should pass after fix

#### 2. CoverExtractor Class (1 test error)
**Problem:** test_unsupported_format expects None return
**File affected:** `test_comic_sorter.py` line ~590
**Solution:**
```python
# Implement CoverExtractor.extract_cover() method:
def extract_cover(self, file_path):
    """Extract cover image from comic/ebook file."""
    suffix = Path(file_path).suffix.lower()
    
    if suffix not in ['.cbz', '.cbr', '.pdf', '.epub']:
        return None  # Unsupported format
    
    # Implementation for supported formats
    ...
```

**Test case:**
- test_unsupported_format - ✅ Should pass after fix

#### 3. FileScanner Issues (potential)
**Status:** Tests may be passing but scanner needs verification
**Recommendation:** Review scanner tests for edge cases

### Implementation Steps

1. **Read current MetadataExtractor implementation**
   - Check comic_sorter.py for existing code
   - Identify what's already implemented
   - Determine what's missing

2. **Implement missing extraction methods**
   - Add CBZ metadata extraction (ComicInfo.xml)
   - Add PDF metadata extraction (PyPDF2)
   - Add EPUB metadata extraction (ebooklib)
   - Add proper error handling

3. **Implement CoverExtractor**
   - Add cover extraction for CBZ (first image)
   - Add cover extraction for PDF (first page)
   - Add thumbnail generation
   - Handle unsupported formats gracefully

4. **Run tests and verify**
   - All 50 tests should pass
   - No errors, no failures
   - Update test documentation

## Phase 2: Code Quality Improvements (SHORT TERM)

### 1. Type Hints
```python
# Add type hints to all functions
def normalize_filename(self, filename: str) -> str:
    """Normalize filename for grouping."""
    ...

def extract_metadata(self, file_path: Path) -> Dict[str, Any]:
    """Extract metadata from file."""
    ...
```

### 2. Docstrings
```python
# Add comprehensive docstrings
class MetadataExtractor:
    """
    Extract metadata from comic books and ebooks.
    
    Supports:
    - CBZ: ComicInfo.xml parsing
    - PDF: PyPDF2 metadata extraction
    - EPUB: OPF metadata parsing
    - Fallback: Filename-based extraction
    
    Args:
        config: Configuration object
    
    Example:
        >>> extractor = MetadataExtractor(config)
        >>> metadata = extractor.extract_from_file(Path("batman.cbz"))
        >>> print(metadata['series'])
        'Batman'
    """
```

### 3. Error Handling
```python
# Improve error messages and handling
try:
    metadata = self.extract_from_cbz(file_path)
except Exception as e:
    logger.warning(f"Failed to extract metadata from {file_path}: {e}")
    return self._fallback_metadata(file_path)
```

## Phase 3: Feature Enhancements (MEDIUM TERM)

### 1. Enhanced Metadata Extraction

#### ComicInfo.xml Support
```python
def _extract_comicinfo(self, cbz_path: Path) -> Optional[Dict]:
    """Extract metadata from ComicInfo.xml in CBZ."""
    import zipfile
    import xml.etree.ElementTree as ET
    
    try:
        with zipfile.ZipFile(cbz_path) as zf:
            if 'ComicInfo.xml' in zf.namelist():
                xml_data = zf.read('ComicInfo.xml')
                root = ET.fromstring(xml_data)
                
                return {
                    'series': root.findtext('Series'),
                    'issue': root.findtext('Number'),
                    'volume': root.findtext('Volume'),
                    'title': root.findtext('Title'),
                    'publisher': root.findtext('Publisher'),
                    'year': root.findtext('Year'),
                    'writer': root.findtext('Writer'),
                    'artist': root.findtext('Penciller'),
                }
    except Exception as e:
        logger.debug(f"ComicInfo.xml not found or invalid: {e}")
        return None
```

#### PDF Metadata Support
```python
def _extract_from_pdf(self, pdf_path: Path) -> Dict:
    """Extract metadata from PDF file."""
    try:
        from PyPDF2 import PdfReader
        
        reader = PdfReader(pdf_path)
        info = reader.metadata
        
        return {
            'title': info.get('/Title', pdf_path.stem),
            'author': info.get('/Author'),
            'subject': info.get('/Subject'),
            'creator': info.get('/Creator'),
            'producer': info.get('/Producer'),
            'creation_date': info.get('/CreationDate'),
            'format': 'PDF',
            'pages': len(reader.pages),
        }
    except Exception as e:
        logger.debug(f"PDF metadata extraction failed: {e}")
        return self._fallback_metadata(pdf_path)
```

### 2. Cover Extraction Enhancement

```python
class CoverExtractor:
    """Extract cover images from comic books and ebooks."""
    
    def extract_cover(self, file_path: Path, 
                     output_dir: Optional[Path] = None,
                     thumbnail: bool = False,
                     max_size: int = 1920) -> Optional[Path]:
        """
        Extract cover image from file.
        
        Args:
            file_path: Path to comic/ebook file
            output_dir: Directory to save cover (default: same as file)
            thumbnail: Generate thumbnail (256x256)
            max_size: Maximum dimension for cover
            
        Returns:
            Path to extracted cover image, or None if failed
        """
        suffix = file_path.suffix.lower()
        
        extractors = {
            '.cbz': self._extract_from_cbz,
            '.cbr': self._extract_from_cbr,
            '.pdf': self._extract_from_pdf,
            '.epub': self._extract_from_epub,
        }
        
        extractor = extractors.get(suffix)
        if not extractor:
            return None
            
        try:
            cover_image = extractor(file_path)
            if cover_image and thumbnail:
                cover_image = self._create_thumbnail(cover_image, 256)
            elif cover_image and max_size:
                cover_image = self._resize_if_needed(cover_image, max_size)
                
            return self._save_cover(cover_image, file_path, output_dir)
        except Exception as e:
            logger.error(f"Cover extraction failed for {file_path}: {e}")
            return None
    
    def _extract_from_cbz(self, cbz_path: Path) -> Image:
        """Extract first image from CBZ archive."""
        import zipfile
        from PIL import Image
        
        with zipfile.ZipFile(cbz_path) as zf:
            # Get list of image files, sorted
            images = sorted([f for f in zf.namelist() 
                           if f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp'))])
            
            if images:
                # Extract first image
                image_data = zf.read(images[0])
                return Image.open(io.BytesIO(image_data))
        
        raise ValueError("No images found in CBZ")
```

### 3. Database Enhancement

```python
class DatabaseBackend:
    """Enhanced SQLite database for file tracking."""
    
    def __init__(self, db_path: str = 'comic_sorter.db'):
        """Initialize database connection."""
        self.conn = sqlite3.connect(db_path)
        self._create_schema()
    
    def _create_schema(self):
        """Create database schema."""
        self.conn.executescript('''
            CREATE TABLE IF NOT EXISTS files (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                path TEXT UNIQUE NOT NULL,
                format TEXT,
                file_size INTEGER,
                md5_hash TEXT,
                series TEXT,
                issue TEXT,
                volume TEXT,
                title TEXT,
                publisher TEXT,
                year INTEGER,
                added_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                modified_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                INDEX idx_series (series),
                INDEX idx_publisher (publisher),
                INDEX idx_hash (md5_hash)
            );
            
            CREATE TABLE IF NOT EXISTS operations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                operation_type TEXT NOT NULL,
                target_path TEXT NOT NULL,
                details TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                INDEX idx_timestamp (timestamp),
                INDEX idx_type (operation_type)
            );
            
            CREATE TABLE IF NOT EXISTS duplicates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                original_file_id INTEGER,
                duplicate_file_id INTEGER,
                similarity_score REAL,
                detected_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (original_file_id) REFERENCES files(id),
                FOREIGN KEY (duplicate_file_id) REFERENCES files(id)
            );
        ''')
        self.conn.commit()
    
    def search_by_series(self, series: str) -> List[Dict]:
        """Search files by series name."""
        cursor = self.conn.execute('''
            SELECT * FROM files 
            WHERE series LIKE ? 
            ORDER BY volume, issue
        ''', (f'%{series}%',))
        
        return [dict(zip([col[0] for col in cursor.description], row)) 
                for row in cursor.fetchall()]
    
    def get_collection_stats(self) -> Dict:
        """Get comprehensive collection statistics."""
        stats = {}
        
        # Total files by format
        cursor = self.conn.execute('''
            SELECT format, COUNT(*), SUM(file_size) 
            FROM files 
            GROUP BY format
        ''')
        stats['by_format'] = {row[0]: {'count': row[1], 'total_size': row[2]} 
                             for row in cursor}
        
        # Series counts
        cursor = self.conn.execute('''
            SELECT COUNT(DISTINCT series) as series_count,
                   COUNT(DISTINCT publisher) as publisher_count
            FROM files
        ''')
        row = cursor.fetchone()
        stats['unique_series'] = row[0]
        stats['unique_publishers'] = row[1]
        
        # Total collection size
        cursor = self.conn.execute('SELECT SUM(file_size) FROM files')
        stats['total_size'] = cursor.fetchone()[0] or 0
        
        return stats
```

## Phase 4: Performance Optimizations (LONG TERM)

### 1. Caching System
```python
class MetadataCache:
    """LRU cache for metadata with persistence."""
    
    def __init__(self, cache_file: Path = Path('.metadata_cache.json')):
        self.cache_file = cache_file
        self.cache = self._load_cache()
        self.max_size = 10000
    
    def get(self, file_path: Path) -> Optional[Dict]:
        """Get cached metadata for file."""
        key = str(file_path)
        if key in self.cache:
            # Check if file modified since cache
            mtime = file_path.stat().st_mtime
            if self.cache[key]['mtime'] == mtime:
                return self.cache[key]['metadata']
        return None
    
    def set(self, file_path: Path, metadata: Dict):
        """Cache metadata for file."""
        key = str(file_path)
        self.cache[key] = {
            'mtime': file_path.stat().st_mtime,
            'metadata': metadata
        }
        
        # Enforce max size
        if len(self.cache) > self.max_size:
            # Remove oldest entries
            sorted_items = sorted(self.cache.items(), 
                                key=lambda x: x[1].get('accessed', 0))
            self.cache = dict(sorted_items[-self.max_size:])
        
        self._save_cache()
```

### 2. Parallel Processing
```python
def extract_metadata_parallel(self, files: List[Path], 
                              max_workers: int = None) -> Dict[Path, Dict]:
    """Extract metadata from multiple files in parallel."""
    from concurrent.futures import ThreadPoolExecutor, as_completed
    
    results = {}
    max_workers = max_workers or min(32, (os.cpu_count() or 1) + 4)
    
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        # Submit all extraction tasks
        future_to_file = {
            executor.submit(self.extract_from_file, f): f 
            for f in files
        }
        
        # Collect results with progress bar
        for future in tqdm(as_completed(future_to_file), 
                          total=len(files), 
                          desc="Extracting metadata"):
            file_path = future_to_file[future]
            try:
                results[file_path] = future.result()
            except Exception as e:
                logger.error(f"Failed to extract from {file_path}: {e}")
                results[file_path] = self._fallback_metadata(file_path)
    
    return results
```

## Phase 5: Testing Enhancements

### 1. Increase Coverage
**Target:** 36% → 80%+

**Focus areas:**
- MetadataExtractor: 0% → 90%
- CoverExtractor: 0% → 85%
- DatabaseBackend: 30% → 95%
- FormatConverter: 60% → 90%
- FileGrouper: 40% → 85%

### 2. Add Integration Tests
```python
class TestMetadataIntegration(unittest.TestCase):
    """Integration tests for metadata extraction."""
    
    def test_extract_from_real_cbz(self):
        """Test extraction from real CBZ with ComicInfo.xml."""
        # Create test CBZ with ComicInfo.xml
        ...
    
    def test_extract_from_real_pdf(self):
        """Test extraction from real PDF with metadata."""
        ...
    
    def test_database_integration(self):
        """Test full workflow: scan → extract → database."""
        ...
```

### 3. Add Property Tests
```python
from hypothesis import given, strategies as st

@given(st.text(min_size=1, max_size=255))
def test_normalize_filename_never_empty(self, filename):
    """Normalization should never produce empty string."""
    result = self.normalizer.normalize_filename(filename)
    self.assertIsInstance(result, str)
    self.assertGreater(len(result), 0)

@given(st.lists(st.text(), min_size=2, max_size=100))
def test_grouping_deterministic(self, filenames):
    """Grouping should always produce same results for same input."""
    files = [Path(f) for f in filenames]
    result1 = self.grouper.group_files(files)
    result2 = self.grouper.group_files(files)
    self.assertEqual(result1, result2)
```

## Implementation Priority

### Week 1: Fix Test Failures
- [ ] Day 1-2: Implement MetadataExtractor methods
- [ ] Day 3: Implement CoverExtractor
- [ ] Day 4: Run all tests, verify 50/50 passing
- [ ] Day 5: Update documentation

### Week 2: Code Quality
- [ ] Day 1-2: Add type hints
- [ ] Day 3-4: Add docstrings
- [ ] Day 5: Improve error handling

### Week 3-4: Feature Enhancements
- [ ] Week 3: Enhanced metadata extraction
- [ ] Week 4: Cover extraction + database

### Week 5-6: Performance
- [ ] Week 5: Implement caching
- [ ] Week 6: Add parallel processing

### Week 7-8: Testing
- [ ] Week 7: Increase coverage to 60%
- [ ] Week 8: Add integration and property tests

## Success Criteria

### Must Have
- ✅ All 50 tests passing (100% success rate)
- ✅ Dependencies installed with --break-system-packages
- ✅ Project info documented in .github/
- ✅ Metadata extraction working
- ✅ Cover extraction working

### Should Have
- Type hints on all public methods
- Docstrings on all classes
- Code coverage > 60%
- Enhanced database functionality

### Nice to Have
- Parallel metadata extraction
- Caching system
- Advanced search features
- Performance benchmarks

---

**Status:** Phase 1 in progress  
**Next Review:** After test fixes complete
