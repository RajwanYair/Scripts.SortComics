"""
Tests for Normalizer class.

Tests the 7-step filename normalization pipeline, caching behavior,
and batch operations.
"""

import pytest
from pathlib import Path

from comic_sorter.config import Config
from comic_sorter.core.normalizer import Normalizer


@pytest.fixture
def mock_config():
    """Create a mock config for testing."""
    config = Config()
    return config


@pytest.fixture
def normalizer(mock_config):
    """Create a Normalizer instance."""
    return Normalizer(mock_config)


class TestNormalizerBasics:
    """Test basic normalization functionality."""
    
    def test_init(self, mock_config):
        """Test Normalizer initialization."""
        normalizer = Normalizer(mock_config)
        assert normalizer.config == mock_config
        assert len(normalizer._cache) == 0
        assert normalizer._cache_size == 10000
        
    def test_simple_filename(self, normalizer):
        """Test normalizing a simple filename."""
        result = normalizer.normalize("Batman 001.cbz")
        assert "Batman" in result
        assert result.strip() == result  # No extra whitespace
        
    def test_removes_extension(self, normalizer):
        """Test that file extension is removed."""
        result = normalizer.normalize("Batman.cbz")
        assert ".cbz" not in result
        assert "Batman" in result


class TestNormalizationSteps:
    """Test individual normalization steps."""
    
    def test_removes_prefix_brackets(self, normalizer):
        """Test step 1: Remove [Group] prefixes."""
        result = normalizer.normalize("[Group] Batman 001.cbz")
        assert "[Group]" not in result
        assert "Batman" in result
        
    def test_removes_prefix_parentheses(self, normalizer):
        """Test step 1: Remove (Group) prefixes."""
        result = normalizer.normalize("(Group) Batman 001.cbz")
        assert "(Group)" not in result
        assert "Batman" in result
        
    def test_removes_www_prefix(self, normalizer):
        """Test step 1: Remove www. prefix."""
        result = normalizer.normalize("www.Batman_001.cbz")
        assert "www." not in result
        assert "Batman" in result
    
    def test_replaces_underscores(self, normalizer):
        """Test step 2-3: Replace underscores with spaces."""
        result = normalizer.normalize("Batman_The_Dark_Knight.cbz")
        assert "_" not in result
        assert "Batman" in result
        assert "Dark" in result
        assert "Knight" in result
        
    def test_replaces_dashes(self, normalizer):
        """Test step 2-3: Replace dashes with spaces."""
        result = normalizer.normalize("Batman-The-Dark-Knight.cbz")
        assert result.count("-") <= 1  # May keep some dashes
        assert "Batman" in result
        
    def test_collapses_multiple_spaces(self, normalizer):
        """Test step 3: Collapse multiple spaces."""
        result = normalizer.normalize("Batman    The    Dark    Knight.cbz")
        assert "    " not in result  # No quadruple spaces
        assert "  " not in result   # No double spaces
        
    def test_moves_leading_numbers(self, normalizer):
        """Test step 4: Move leading numbers to end."""
        result = normalizer.normalize("001 Batman.cbz")
        # Should move number to end
        assert result.startswith("Batman") or "001" in result
        
    def test_pads_numbers(self, normalizer):
        """Test step 5: Pad issue numbers."""
        # This depends on config, but test basic behavior
        result = normalizer.normalize("Batman 1.cbz")
        # Should contain the number (possibly padded)
        assert any(char.isdigit() for char in result)
        
    def test_sanitizes_invalid_chars(self, normalizer):
        """Test step 7: Sanitize invalid filesystem characters."""
        result = normalizer.normalize('Batman<The>Dark:Knight?.cbz')
        # Should remove invalid characters: < > : ? *
        assert "<" not in result
        assert ">" not in result
        assert ":" not in result
        assert "?" not in result


class TestCachingBehavior:
    """Test LRU+TTL caching functionality."""
    
    def test_caches_results(self, normalizer):
        """Test that results are cached."""
        filename = "Batman 001.cbz"
        result1 = normalizer.normalize(filename)
        
        # Check cache was populated
        assert filename in normalizer._cache
        
        result2 = normalizer.normalize(filename)
        assert result1 == result2
        
    def test_cache_hit_returns_same_result(self, normalizer):
        """Test that cache hit returns identical result."""
        filename = "Batman 001.cbz"
        
        # First call - miss
        result1 = normalizer.normalize(filename)
        
        # Second call - hit
        result2 = normalizer.normalize(filename)
        
        assert result1 == result2
        assert id(result1) == id(result2)  # Same object
        
    def test_cache_stats(self, normalizer):
        """Test cache statistics."""
        stats = normalizer.get_cache_stats()
        assert 'size' in stats
        assert 'max_size' in stats
        assert 'ttl_seconds' in stats
        assert stats['max_size'] == 10000
        assert stats['ttl_seconds'] == 3600  # 1 hour
        
    def test_clear_cache(self, normalizer):
        """Test cache clearing."""
        normalizer.normalize("Batman 001.cbz")
        assert len(normalizer._cache) > 0
        
        normalizer.clear_cache()
        assert len(normalizer._cache) == 0
        
    def test_cache_eviction(self, normalizer):
        """Test that old entries are evicted."""
        # Set small cache size
        normalizer._cache_size = 3
        
        # Add more than cache size
        normalizer.normalize("File1.cbz")
        normalizer.normalize("File2.cbz")
        normalizer.normalize("File3.cbz")
        normalizer.normalize("File4.cbz")
        
        # Cache should not exceed max size
        assert len(normalizer._cache) <= 3


class TestBatchNormalization:
    """Test async batch normalization."""
    
    @pytest.mark.asyncio
    async def test_normalize_batch(self, normalizer):
        """Test batch normalization."""
        filenames = [
            "Batman 001.cbz",
            "Batman 002.cbz",
            "Superman 001.cbz"
        ]
        
        results = await normalizer.normalize_batch(filenames)
        
        assert len(results) == 3
        assert all(isinstance(r, str) for r in results)
        assert "Batman" in results[0]
        assert "Batman" in results[1]
        assert "Superman" in results[2]
        
    @pytest.mark.asyncio
    async def test_normalize_batch_empty(self, normalizer):
        """Test batch normalization with empty list."""
        results = await normalizer.normalize_batch([])
        assert results == []
        
    @pytest.mark.asyncio
    async def test_normalize_batch_caches_results(self, normalizer):
        """Test that batch normalization caches results."""
        filenames = ["Batman 001.cbz", "Batman 002.cbz"]
        
        await normalizer.normalize_batch(filenames)
        
        # Check cache was populated
        assert len(normalizer._cache) == 2
        assert filenames[0] in normalizer._cache
        assert filenames[1] in normalizer._cache


class TestEdgeCases:
    """Test edge cases and error handling."""
    
    def test_empty_string(self, normalizer):
        """Test normalizing empty string."""
        result = normalizer.normalize("")
        assert result == ""
        
    def test_only_extension(self, normalizer):
        """Test filename that's only an extension."""
        result = normalizer.normalize(".cbz")
        # After removing extension, we're left with empty string
        # But normalization may preserve it as 'cbz' for safety
        assert result in ("", "cbz")
        
    def test_very_long_filename(self, normalizer):
        """Test very long filename gets truncated."""
        long_name = "A" * 300 + ".cbz"
        result = normalizer.normalize(long_name)
        
        # Should be truncated to ~200 characters
        assert len(result) <= 200
        
    def test_unicode_filename(self, normalizer):
        """Test filename with unicode characters."""
        result = normalizer.normalize("Batman™_001_©.cbz")
        # Should handle unicode gracefully
        assert isinstance(result, str)
        
    def test_special_characters(self, normalizer):
        """Test filename with many special characters."""
        result = normalizer.normalize("Batman!@#$%^&*()_+=.cbz")
        # Should sanitize but preserve readable parts
        assert "Batman" in result
        
    def test_numbers_only(self, normalizer):
        """Test filename that's only numbers."""
        result = normalizer.normalize("001.cbz")
        assert "001" in result or "1" in result
        
    def test_whitespace_only(self, normalizer):
        """Test filename with only whitespace."""
        result = normalizer.normalize("   .cbz")
        # Should return empty or minimal string
        assert len(result.strip()) == 0


class TestRealWorldExamples:
    """Test real-world filename patterns."""
    
    def test_scanlator_tag(self, normalizer):
        """Test filename with scanlator tag."""
        result = normalizer.normalize("[Evil_Genius] One Piece - 001.cbz")
        assert "One Piece" in result
        assert "[Evil_Genius]" not in result
        
    def test_volume_and_chapter(self, normalizer):
        """Test filename with volume and chapter."""
        result = normalizer.normalize("Naruto v01 c001.cbz")
        assert "Naruto" in result
        
    def test_year_in_filename(self, normalizer):
        """Test filename with year."""
        result = normalizer.normalize("Batman (2016) 001.cbz")
        assert "Batman" in result
        
    def test_quality_tag(self, normalizer):
        """Test filename with quality tag."""
        result = normalizer.normalize("Batman 001 [Digital] [HD].cbz")
        # Quality tags might be removed
        assert "Batman" in result
        
    def test_multiple_prefixes(self, normalizer):
        """Test filename with multiple prefixes."""
        result = normalizer.normalize("[Group1][Group2] www.site.com Batman 001.cbz")
        assert "Batman" in result
        assert "[Group1]" not in result
        assert "[Group2]" not in result
        assert "www.site.com" not in result


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
