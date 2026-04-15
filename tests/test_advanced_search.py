"""
Tests for advanced search and filtering functionality.
"""

import asyncio
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from comic_sorter.operations.search import (
    AdvancedSearchEngine,
    QueryBuilder,
    SearchQuery,
    SearchResult,
    search_collection,
)


class TestSearchQuery(unittest.TestCase):
    """Test SearchQuery dataclass."""
    
    def test_create_empty_query(self):
        """Test creating empty query."""
        query = SearchQuery()
        
        self.assertIsNone(query.text)
        self.assertIsNone(query.regex)
        self.assertIsNone(query.series)
        self.assertEqual(query.fuzzy_threshold, 80)
    
    def test_create_text_query(self):
        """Test creating text search query."""
        query = SearchQuery(text="batman")
        
        self.assertEqual(query.text, "batman")
    
    def test_create_complex_query(self):
        """Test creating complex query."""
        query = SearchQuery(
            text="batman",
            series="Detective Comics",
            year_min=1939,
            year_max=1950,
            format="cbz"
        )
        
        self.assertEqual(query.text, "batman")
        self.assertEqual(query.series, "Detective Comics")
        self.assertEqual(query.year_min, 1939)
        self.assertEqual(query.year_max, 1950)
        self.assertEqual(query.format, "cbz")


class TestAdvancedSearchEngine(unittest.TestCase):
    """Test AdvancedSearchEngine."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.engine = AdvancedSearchEngine(use_fuzzy=False)  # Disable fuzzy for predictable tests
        self.temp_dir = TemporaryDirectory()
        self.temp_path = Path(self.temp_dir.name)
    
    def tearDown(self):
        """Clean up."""
        self.temp_dir.cleanup()
    
    def test_match_text_exact(self):
        """Test exact text matching."""
        matched, score = self.engine._match_text(
            "Batman Detective Comics",
            "batman",
            fuzzy=False
        )
        
        self.assertTrue(matched)
        self.assertEqual(score, 1.0)
    
    def test_match_text_no_match(self):
        """Test text not matching."""
        matched, score = self.engine._match_text(
            "Superman",
            "batman",
            fuzzy=False
        )
        
        self.assertFalse(matched)
        self.assertEqual(score, 0.0)
    
    def test_match_regex_simple(self):
        """Test simple regex matching."""
        matched, groups = self.engine._match_regex(
            "Batman #123",
            r"#(\d+)"
        )
        
        self.assertTrue(matched)
        self.assertEqual(groups, ['123'])
    
    def test_match_regex_no_match(self):
        """Test regex not matching."""
        matched, groups = self.engine._match_regex(
            "Batman",
            r"#(\d+)"
        )
        
        self.assertFalse(matched)
        self.assertEqual(groups, [])
    
    def test_match_range_within(self):
        """Test value within range."""
        self.assertTrue(self.engine._match_range(5, 1, 10))
        self.assertTrue(self.engine._match_range(1, 1, 10))  # Min boundary
        self.assertTrue(self.engine._match_range(10, 1, 10))  # Max boundary
    
    def test_match_range_outside(self):
        """Test value outside range."""
        self.assertFalse(self.engine._match_range(0, 1, 10))
        self.assertFalse(self.engine._match_range(11, 1, 10))
    
    def test_match_range_none_value(self):
        """Test None value always matches."""
        self.assertTrue(self.engine._match_range(None, 1, 10))
    
    def test_match_file_text_query(self):
        """Test matching file with text query."""
        file_path = Path("Batman_Detective_001.cbz")
        metadata = {'series': 'Detective Comics'}
        query = SearchQuery(text="batman")
        
        result = self.engine.match_file(file_path, metadata, query)
        
        self.assertIsNotNone(result)
        self.assertEqual(result.file_path, file_path)
        self.assertGreater(result.score, 0)
        self.assertIn('text_filename', result.matches)
    
    def test_match_file_series_query(self):
        """Test matching file with series query."""
        file_path = Path("detective_001.cbz")
        metadata = {'series': 'Detective Comics'}
        query = SearchQuery(series="Detective")
        
        result = self.engine.match_file(file_path, metadata, query)
        
        self.assertIsNotNone(result)
        self.assertIn('series', result.matches)
    
    def test_match_file_year_range(self):
        """Test matching file with year range."""
        file_path = Path("batman_001.cbz")
        metadata = {'series': 'Batman', 'year': 1940}
        query = SearchQuery(year_min=1939, year_max=1950)
        
        result = self.engine.match_file(file_path, metadata, query)
        
        self.assertIsNotNone(result)
        self.assertIn('year', result.matches)
    
    def test_match_file_format(self):
        """Test matching file with format filter."""
        file_path = Path("batman_001.cbz")
        metadata = {}
        query = SearchQuery(format="cbz")
        
        result = self.engine.match_file(file_path, metadata, query)
        
        self.assertIsNotNone(result)
        self.assertIn('format', result.matches)
    
    def test_match_file_no_match(self):
        """Test file not matching query."""
        file_path = Path("superman_001.cbz")
        metadata = {'series': 'Superman'}
        query = SearchQuery(series="Batman")
        
        result = self.engine.match_file(file_path, metadata, query)
        
        self.assertIsNone(result)
    
    def test_search_basic(self):
        """Test basic search operation."""
        files = [
            Path("batman_001.cbz"),
            Path("batman_002.cbz"),
            Path("superman_001.cbz"),
        ]
        
        metadata_map = {
            files[0]: {'series': 'Batman'},
            files[1]: {'series': 'Batman'},
            files[2]: {'series': 'Superman'},
        }
        
        query = SearchQuery(series="Batman")
        
        loop = asyncio.get_event_loop()
        results = loop.run_until_complete(
            self.engine.search(files, metadata_map, query)
        )
        
        self.assertEqual(len(results), 2)
        self.assertEqual(results[0].file_path.stem, "batman_001")
        self.assertEqual(results[1].file_path.stem, "batman_002")
    
    def test_search_max_results(self):
        """Test limiting search results."""
        files = [Path(f"batman_{i:03d}.cbz") for i in range(1, 11)]
        metadata_map = {f: {'series': 'Batman'} for f in files}
        query = SearchQuery(series="Batman")
        
        loop = asyncio.get_event_loop()
        results = loop.run_until_complete(
            self.engine.search(files, metadata_map, query, max_results=5)
        )
        
        self.assertEqual(len(results), 5)
    
    def test_search_sorted_by_score(self):
        """Test results sorted by relevance score."""
        files = [
            Path("batman_detective.cbz"),  # Exact series match
            Path("detective.cbz"),  # Partial match
            Path("batman.cbz"),  # Name match only
        ]
        
        metadata_map = {
            files[0]: {'series': 'Batman Detective Comics'},
            files[1]: {'series': 'Detective Comics'},
            files[2]: {'series': 'Other Series'},
        }
        
        query = SearchQuery(text="detective")
        
        loop = asyncio.get_event_loop()
        results = loop.run_until_complete(
            self.engine.search(files, metadata_map, query)
        )
        
        # Results should be sorted by score
        for i in range(len(results) - 1):
            self.assertGreaterEqual(results[i].score, results[i+1].score)


class TestQueryBuilder(unittest.TestCase):
    """Test QueryBuilder for natural language queries."""
    
    def test_parse_series(self):
        """Test parsing series keyword."""
        query = QueryBuilder.parse_natural_language("series:Batman")
        
        self.assertEqual(query.series, "Batman")
    
    def test_parse_publisher(self):
        """Test parsing publisher keyword."""
        query = QueryBuilder.parse_natural_language("publisher:Marvel")
        
        self.assertEqual(query.publisher, "Marvel")
    
    def test_parse_year_single(self):
        """Test parsing single year."""
        query = QueryBuilder.parse_natural_language("year:1940")
        
        self.assertEqual(query.year_min, 1940)
        self.assertEqual(query.year_max, 1940)
    
    def test_parse_year_range(self):
        """Test parsing year range."""
        query = QueryBuilder.parse_natural_language("year:1939-1945")
        
        self.assertEqual(query.year_min, 1939)
        self.assertEqual(query.year_max, 1945)
    
    def test_parse_issue_single(self):
        """Test parsing single issue number."""
        query = QueryBuilder.parse_natural_language("issue:1")
        
        self.assertEqual(query.issue_min, 1)
        self.assertEqual(query.issue_max, 1)
    
    def test_parse_issue_range(self):
        """Test parsing issue range."""
        query = QueryBuilder.parse_natural_language("issue:1-50")
        
        self.assertEqual(query.issue_min, 1)
        self.assertEqual(query.issue_max, 50)
    
    def test_parse_format(self):
        """Test parsing format keyword."""
        query = QueryBuilder.parse_natural_language("format:cbz")
        
        self.assertEqual(query.format, "cbz")
    
    def test_parse_tags(self):
        """Test parsing tags keyword."""
        query = QueryBuilder.parse_natural_language("tag:first_appearance golden_age")
        
        self.assertIsNotNone(query.tags)
        self.assertIn('first_appearance', query.tags)
        self.assertIn('golden_age', query.tags)
    
    def test_parse_complex_query(self):
        """Test parsing complex multi-keyword query."""
        query = QueryBuilder.parse_natural_language(
            "batman series:detective year:1939-1945 format:cbz"
        )
        
        self.assertEqual(query.text, "batman")
        self.assertEqual(query.series, "detective")
        self.assertEqual(query.year_min, 1939)
        self.assertEqual(query.year_max, 1945)
        self.assertEqual(query.format, "cbz")
    
    def test_parse_remaining_text(self):
        """Test that remaining text becomes general search."""
        query = QueryBuilder.parse_natural_language(
            "batman robin series:Detective"
        )
        
        self.assertIn("batman", query.text.lower())
        self.assertIn("robin", query.text.lower())
        self.assertEqual(query.series, "Detective")


class TestSearchCollectionFunction(unittest.TestCase):
    """Test high-level search_collection function."""
    
    def test_search_collection_simple(self):
        """Test simple collection search."""
        files = [
            Path("batman_001.cbz"),
            Path("superman_001.cbz"),
        ]
        
        metadata_map = {
            files[0]: {'series': 'Batman'},
            files[1]: {'series': 'Superman'},
        }
        
        loop = asyncio.get_event_loop()
        results = loop.run_until_complete(
            search_collection(files, metadata_map, "series:Batman")
        )
        
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].file_path.stem, "batman_001")
    
    def test_search_collection_complex_query(self):
        """Test complex collection search."""
        files = []
        metadata_map = {}
        
        # Create test data
        for i in range(1, 11):
            file_path = Path(f"batman_{i:03d}.cbz")
            files.append(file_path)
            metadata_map[file_path] = {
                'series': 'Batman',
                'issue': i,
                'year': 1939 + i
            }
        
        loop = asyncio.get_event_loop()
        results = loop.run_until_complete(
            search_collection(
                files,
                metadata_map,
                "series:Batman year:1940-1945 issue:1-5"
            )
        )
        
        # Should match issues 1-5 from years 1940-1945
        self.assertLessEqual(len(results), 5)
    
    def test_search_collection_max_results(self):
        """Test max results limit."""
        files = [Path(f"batman_{i:03d}.cbz") for i in range(1, 101)]
        metadata_map = {f: {'series': 'Batman'} for f in files}
        
        loop = asyncio.get_event_loop()
        results = loop.run_until_complete(
            search_collection(files, metadata_map, "series:Batman", max_results=10)
        )
        
        self.assertEqual(len(results), 10)


class TestSearchResult(unittest.TestCase):
    """Test SearchResult dataclass."""
    
    def test_create_result(self):
        """Test creating search result."""
        result = SearchResult(
            file_path=Path("batman_001.cbz"),
            score=0.95,
            matches={'series': 'Batman'},
            metadata={'series': 'Batman', 'issue': 1}
        )
        
        self.assertEqual(result.file_path, Path("batman_001.cbz"))
        self.assertEqual(result.score, 0.95)
        self.assertIn('series', result.matches)
        self.assertEqual(result.metadata['issue'], 1)


if __name__ == '__main__':
    unittest.main()
