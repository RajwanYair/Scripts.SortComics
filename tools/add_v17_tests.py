#!/usr/bin/env python3
"""Script to add v1.7.0 tests to test_comic_sorter.py"""

v17_tests = '''

class TestMetadataExtractor(unittest.TestCase):
    """Test metadata extraction from comic files (v1.7.0)."""
    
    def setUp(self):
        """Set up test environment."""
        if MetadataExtractor is None:
            self.skipTest("comic_sorter module not available")
        
        self.temp_dir = tempfile.mkdtemp()
        self.config = type('Config', (), {
            'get': lambda self, section, key=None: {
                'metadata': {'covers_dir': '_covers'}
            }.get(section, {}).get(key) if key else {}.get(section, {})
        })()
        self.extractor = MetadataExtractor(self.config)
    
    def tearDown(self):
        """Clean up test environment."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_fallback_metadata(self):
        """Test fallback metadata extraction from filename."""
        test_file = Path(self.temp_dir) / "Batman_v01_#0012.cbz"
        test_file.touch()
        
        metadata = self.extractor._fallback_metadata(test_file)
        
        self.assertEqual(metadata['title'], "Batman v01 #0012")
        self.assertEqual(metadata['format'], "CBZ")
        self.assertIn('file_size', metadata)
        self.assertIsNone(metadata.get('series'))
    
    def test_extract_from_nonexistent(self):
        """Test extraction from non-existent file."""
        metadata = self.extractor.extract_metadata(Path("/nonexistent/file.cbz"))
        
        self.assertEqual(metadata['title'], "file")
        self.assertEqual(metadata['format'], "CBZ")


class TestSmartSeriesDetector(unittest.TestCase):
    """Test series name detection from filenames (v1.7.0)."""
    
    def setUp(self):
        """Set up test environment."""
        if SmartSeriesDetector is None:
            self.skipTest("comic_sorter module not available")
        
        self.detector = SmartSeriesDetector()
    
    def test_volume_issue_detection(self):
        """Test detection of volume and issue numbers."""
        result = self.detector.detect("Batman v01 #0012.cbz")
        
        self.assertEqual(result['series'], "Batman")
        self.assertEqual(result['volume'], "01")
        self.assertEqual(result['issue'], "0012")
        self.assertEqual(result['issue_padded'], "0012")
        self.assertGreater(result['confidence'], 0.8)
    
    def test_year_detection(self):
        """Test detection of year in filename."""
        result = self.detector.detect("Superman (2016) 025.cbz")
        
        self.assertEqual(result['series'], "Superman")
        self.assertEqual(result['year'], "2016")
        self.assertEqual(result['issue'], "025")
        self.assertIsNone(result['volume'])
    
    def test_no_pattern_match(self):
        """Test fallback when no pattern matches."""
        result = self.detector.detect("random_filename.cbz")
        
        self.assertEqual(result['series'], "random_filename")
        self.assertIsNone(result['issue'])
        self.assertIsNone(result['volume'])
        self.assertEqual(result['confidence'], 0.3)
    
    def test_format_standard_name(self):
        """Test standardized name generation."""
        name = self.detector.format_standard_name("Batman v01 #0012 (2020).cbz")
        
        self.assertIn("Batman", name)
        self.assertIn("v01", name)
        self.assertIn("#0012", name)
        self.assertIn("(2020)", name)


class TestCoverExtractor(unittest.TestCase):
    """Test cover image extraction (v1.7.0)."""
    
    def setUp(self):
        """Set up test environment."""
        if CoverExtractor is None:
            self.skipTest("comic_sorter module not available")
        
        self.temp_dir = tempfile.mkdtemp()
        self.config = type('Config', (), {
            'get': lambda self, section, key=None: {
                'metadata': {
                    'covers_dir': '_covers',
                    'create_thumbnails': True,
                    'thumbnail_size': [200, 300]
                }
            }.get(section, {}).get(key) if key else {}.get(section, {})
        })()
        self.extractor = CoverExtractor(self.config)
    
    def tearDown(self):
        """Clean up test environment."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_unsupported_format(self):
        """Test extraction from unsupported format."""
        test_file = Path(self.temp_dir) / "test.txt"
        test_file.touch()
        
        result = self.extractor.extract_cover(test_file, Path(self.temp_dir))
        
        self.assertIsNone(result)


class TestDatabaseBackend(unittest.TestCase):
    """Test SQLite database backend (v1.7.0)."""
    
    def setUp(self):
        """Set up test database."""
        if DatabaseBackend is None:
            self.skipTest("comic_sorter module not available")
        
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = Path(self.temp_dir) / "test.db"
        self.db = DatabaseBackend(str(self.db_path))
    
    def tearDown(self):
        """Clean up test database."""
        if hasattr(self, 'db') and self.db:
            self.db.close()
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_add_and_search_file(self):
        """Test adding and searching for files."""
        metadata = {
            'series': 'Batman',
            'issue': '12',
            'volume': '1',
            'title': 'Batman v01 #0012'
        }
        
        file_id = self.db.add_file(
            "/path/to/batman.cbz",
            "CBZ",
            1024,
            metadata
        )
        
        self.assertIsNotNone(file_id)
        
        # Search by series
        results = self.db.search_by_series('Batman')
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0][1], "/path/to/batman.cbz")
    
    def test_log_operation(self):
        """Test logging operations to database."""
        self.db.log_operation("move", "/source/file.cbz", "/dest/file.cbz")
        
        # Verify operation was logged (basic check)
        stats = self.db.get_statistics()
        self.assertIsNotNone(stats)
    
    def test_get_statistics(self):
        """Test retrieving database statistics."""
        # Add some test data
        self.db.add_file("/test1.cbz", "CBZ", 1024, {'title': 'Test 1'})
        self.db.add_file("/test2.cbz", "PDF", 2048, {'title': 'Test 2'})
        
        stats = self.db.get_statistics()
        
        self.assertEqual(stats['total_files'], 2)
        self.assertIn('CBZ', stats['format_breakdown'])
        self.assertIn('PDF', stats['format_breakdown'])


class TestMetadataGrouping(unittest.TestCase):
    """Test metadata-based grouping (v1.7.0)."""
    
    def setUp(self):
        """Set up test environment."""
        if FileGrouper is None:
            self.skipTest("comic_sorter module not available")
        
        self.temp_dir = tempfile.mkdtemp()
        
        # Create config with metadata grouping enabled
        self.config = type('Config', (), {
            'get': lambda self, section, key=None: {
                'operation': {'threshold': 80, 'grouping_method': 'union_find'},
                'metadata': {'grouping_mode': 'metadata'},
                'normalization': {
                    'translate': False,
                    'move_numbers_to_end': True,
                    'remove_leading_numbers': True,
                    'replace_special_chars': True,
                    'collapse_underscores': True,
                    'unwanted_prefixes': [],
                    'unwanted_postfixes': []
                }
            }.get(section, {}).get(key) if key else {}.get(section, {})
        })()
        
        normalizer = Normalizer(self.config)
        metadata_extractor = MetadataExtractor(self.config)
        series_detector = SmartSeriesDetector()
        
        self.grouper = FileGrouper(
            self.config, normalizer,
            metadata_extractor, series_detector
        )
    
    def tearDown(self):
        """Clean up test environment."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_group_by_metadata(self):
        """Test grouping files by extracted metadata."""
        # Create test files
        files = [
            Path(self.temp_dir) / "Batman_v01_#0001.cbz",
            Path(self.temp_dir) / "Batman_v01_#0002.cbz",
            Path(self.temp_dir) / "Superman_001.cbz"
        ]
        
        for f in files:
            f.touch()
        
        # Create metadata
        file_metadata = {
            str(files[0]): {'series': 'Batman', 'volume': '01', 'issue': '0001'},
            str(files[1]): {'series': 'Batman', 'volume': '01', 'issue': '0002'},
            str(files[2]): {'series': 'Superman', 'issue': '001'}
        }
        
        groups = self.grouper.group_files(files, file_metadata)
        
        # Should have 2 groups (Batman and Superman)
        self.assertEqual(len(groups), 2)

'''

# Read original file
with open('test_comic_sorter.py', 'r') as f:
    content = f.read()

# Find insertion point (before "def run_tests():")
marker = '\n\ndef run_tests():'
pos = content.rfind(marker)

if pos == -1:
    print("ERROR: Could not find insertion point")
    exit(1)

# Insert new tests
new_content = content[:pos] + v17_tests + content[pos:]

# Write updated file
with open('test_comic_sorter.py', 'w') as f:
    f.write(new_content)

print(f"Successfully added v1.7.0 tests")
print(f"Original file: {len(content)} chars, {content.count(chr(10))+1} lines")
print(f"New file: {len(new_content)} chars, {new_content.count(chr(10))+1} lines")
print(f"Added: {len(v17_tests)} chars, {v17_tests.count(chr(10))} lines")
