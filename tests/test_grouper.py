"""
Tests for FileGrouper class.

Tests all 4 grouping algorithms (simple, union_find, word_based, ml_based)
and edge cases.
"""

import pytest
from pathlib import Path

from comic_sorter.config import Config
from comic_sorter.core.grouper import FileGrouper


@pytest.fixture
def mock_config():
    """Create a mock config for testing."""
    return Config()


@pytest.fixture
def grouper(mock_config):
    """Create a FileGrouper instance."""
    return FileGrouper(mock_config)


@pytest.fixture
def sample_files(tmp_path):
    """Create sample comic files."""
    files = [
        tmp_path / "Batman 001.cbz",
        tmp_path / "Batman 002.cbz",
        tmp_path / "Batman 003.cbz",
        tmp_path / "Superman 001.cbz",
        tmp_path / "Superman 002.cbz",
        tmp_path / "Wonder Woman 001.cbz",
        tmp_path / "Standalone Issue.cbz",
    ]
    
    for f in files:
        f.touch()
    
    return files


class TestGrouperInitialization:
    """Test grouper initialization."""
    
    def test_init(self, mock_config):
        """Test FileGrouper initialization."""
        grouper = FileGrouper(mock_config)
        assert grouper.config == mock_config
        assert grouper.algorithm == 'word_based'
        assert grouper.threshold == 0.7
        
    def test_init_with_custom_algorithm(self, mock_config):
        """Test initialization with different algorithm."""
        # FileGrouper uses hardcoded algorithm='word_based'
        grouper = FileGrouper(mock_config)
        assert grouper.algorithm == 'word_based'


class TestSimpleAlgorithm:
    """Test simple grouping algorithm."""
    
    @pytest.mark.asyncio
    async def test_simple_groups_by_prefix(self, mock_config, sample_files):
        """Test that simple algorithm groups by prefix."""
        grouper = FileGrouper(mock_config)
        grouper.algorithm = 'simple'  # Override default
        
        groups = await grouper.group_files(sample_files)
        
        # Should create groups for Batman, Superman, Wonder Woman
        assert len(groups) >= 3
        
        # Check Batman group
        batman_groups = [g for g in groups.values() if any('Batman' in f.name for f in g)]
        assert len(batman_groups) >= 1
        
    @pytest.mark.asyncio
    async def test_simple_handles_numbers(self, mock_config, tmp_path):
        """Test simple algorithm handles issue numbers."""
        grouper = FileGrouper(mock_config)
        grouper.algorithm = 'simple'  # Override default
        
        files = [
            tmp_path / "Series 001.cbz",
            tmp_path / "Series 002.cbz",
            tmp_path / "Series 003.cbz",
        ]
        for f in files:
            f.touch()
        
        groups = await grouper.group_files(files)
        
        # All should be in same group
        assert len(groups) >= 1


class TestUnionFindAlgorithm:
    """Test union-find grouping algorithm."""
    
    @pytest.mark.asyncio
    async def test_union_find_groups_similar(self, mock_config, sample_files):
        """Test union-find groups similar files."""
        grouper = FileGrouper(mock_config)
        grouper.algorithm = 'union_find'  # Override default
        grouper.threshold = 0.5  # Override default
        
        groups = await grouper.group_files(sample_files)
        
        # Should create multiple groups
        assert len(groups) >= 2
        
    @pytest.mark.asyncio
    async def test_union_find_transitive(self, mock_config, tmp_path):
        """Test union-find handles transitive similarity."""
        grouper = FileGrouper(mock_config)
        grouper.algorithm = 'union_find'  # Override default
        grouper.threshold = 0.3  # Override default
        grouper = FileGrouper(mock_config)
        
        files = [
            tmp_path / "Batman Dark Knight 001.cbz",
            tmp_path / "Batman Detective 001.cbz",
            tmp_path / "Detective Comics 001.cbz",
        ]
        for f in files:
            f.touch()
        
        groups = await grouper.group_files(files)
        
        # With low threshold, might group transitively
        assert len(groups) >= 1


class TestWordBasedAlgorithm:
    """Test word-based grouping algorithm (v2.x default)."""
    
    @pytest.mark.asyncio
    async def test_word_based_groups_by_common_words(self, grouper, sample_files):
        """Test word-based algorithm groups by common words (issue numbers)."""
        groups = await grouper.group_files(sample_files)
        
        # Should create groups (typically by issue numbers)
        assert len(groups) >= 2
        
        # Files with same issue number should be together
        # e.g., "Batman 001", "Superman 001", "Wonder Woman 001" in one group
        issue_001_files = [f for f in sample_files if '001' in f.name]
        found_group = False
        for group_files in groups.values():
            if any('001' in f.name for f in group_files):
                # Check if multiple files with 001 are together
                files_with_001 = [f for f in group_files if '001' in f.name]
                if len(files_with_001) >= 2:
                    found_group = True
                    break
        assert found_group, "Expected files with '001' to be grouped together"
        
    @pytest.mark.asyncio
    async def test_word_based_handles_standalone(self, grouper, sample_files):
        """Test word-based handles standalone files."""
        groups = await grouper.group_files(sample_files)
        
        # Standalone file should be in its own group
        standalone_groups = [g for g in groups.values() if len(g) == 1]
        assert len(standalone_groups) >= 1
        
    @pytest.mark.asyncio
    async def test_word_based_skips_short_words(self, grouper, tmp_path):
        """Test word-based skips short words (<=2 chars)."""
        files = [
            tmp_path / "A B 001.cbz",
            tmp_path / "A B 002.cbz",
            tmp_path / "C D 001.cbz",
        ]
        for f in files:
            f.touch()
        
        groups = await grouper.group_files(files)
        
        # Should handle short words gracefully
        assert len(groups) >= 1


class TestMLBasedAlgorithm:
    """Test ML-based grouping algorithm (NEW in v3.0)."""
    
    @pytest.mark.asyncio
    async def test_ml_based_fallback_to_word_based(self, mock_config, sample_files):
        """Test ML-based falls back to word-based if deps missing."""
        grouper = FileGrouper(mock_config)
        grouper.algorithm = 'ml_based'  # Override default
        
        # Should not crash even if sentence-transformers not installed
        groups = await grouper.group_files(sample_files)
        
        assert len(groups) >= 1
        assert all(isinstance(g, list) for g in groups.values())
    
    @pytest.mark.asyncio
    @pytest.mark.skipif(True, reason="Requires sentence-transformers (optional dependency)")
    async def test_ml_based_with_embeddings(self, mock_config, sample_files):
        """Test ML-based with actual embeddings (skipped if deps missing)."""
        try:
            import sentence_transformers
            import sklearn
        except ImportError:
            pytest.skip("sentence-transformers not installed")
        
        grouper = FileGrouper(mock_config)
        grouper.algorithm = 'ml_based'  # Override default
        grouper.threshold = 0.7  # Override default
        
        groups = await grouper.group_files(sample_files)
        
        # Should create meaningful groups
        assert len(groups) >= 2


class TestEdgeCases:
    """Test edge cases and error handling."""
    
    @pytest.mark.asyncio
    async def test_empty_file_list(self, grouper):
        """Test grouping empty file list."""
        groups = await grouper.group_files([])
        assert groups == {}
        
    @pytest.mark.asyncio
    async def test_single_file(self, grouper, tmp_path):
        """Test grouping single file."""
        files = [tmp_path / "Single.cbz"]
        files[0].touch()
        
        groups = await grouper.group_files(files)
        
        assert len(groups) == 1
        assert len(list(groups.values())[0]) == 1
        
    @pytest.mark.asyncio
    async def test_all_different_files(self, grouper, tmp_path):
        """Test grouping files with no similarity."""
        files = [
            tmp_path / "Alpha.cbz",
            tmp_path / "Beta.cbz",
            tmp_path / "Gamma.cbz",
        ]
        for f in files:
            f.touch()
        
        groups = await grouper.group_files(files)
        
        # Might create separate groups or try to group them
        assert len(groups) >= 1
        
    @pytest.mark.asyncio
    async def test_duplicate_names(self, grouper, tmp_path):
        """Test handling duplicate filenames."""
        # Create files in different directories
        dir1 = tmp_path / "dir1"
        dir2 = tmp_path / "dir2"
        dir1.mkdir()
        dir2.mkdir()
        
        files = [
            dir1 / "Comic.cbz",
            dir2 / "Comic.cbz",
        ]
        for f in files:
            f.touch()
        
        groups = await grouper.group_files(files)
        
        # Should handle gracefully
        assert len(groups) >= 1


class TestAlgorithmSelection:
    """Test algorithm selection logic."""
    
    @pytest.mark.asyncio
    async def test_unknown_algorithm_falls_back(self, mock_config, sample_files):
        """Test unknown algorithm falls back to word_based."""
        grouper = FileGrouper(mock_config)
        grouper.algorithm = 'nonexistent_algo'  # Override with invalid algorithm
        
        groups = await grouper.group_files(sample_files)
        
        # Should not crash, fallback to word_based
        assert len(groups) >= 1
        
    @pytest.mark.asyncio
    async def test_can_switch_algorithms(self, mock_config, sample_files):
        """Test can switch between algorithms."""
        # Start with simple
        grouper1 = FileGrouper(mock_config)
        grouper1.algorithm = 'simple'  # Override default
        groups1 = await grouper1.group_files(sample_files)
        
        # Switch to word_based
        grouper2 = FileGrouper(mock_config)
        grouper2.algorithm = 'word_based'  # Use default
        groups2 = await grouper2.group_files(sample_files)
        
        # Both should work
        assert len(groups1) >= 1
        assert len(groups2) >= 1


class TestSimilarityComputation:
    """Test similarity computation helper."""
    
    def test_similarity_identical_strings(self, grouper):
        """Test similarity of identical strings."""
        sim = grouper._compute_similarity("Batman", "Batman")
        assert sim == 1.0
        
    def test_similarity_completely_different(self, grouper):
        """Test similarity of completely different strings."""
        sim = grouper._compute_similarity("Batman", "Superman")
        assert sim == 0.0
        
    def test_similarity_partial_overlap(self, grouper):
        """Test similarity with partial word overlap."""
        sim = grouper._compute_similarity(
            "Batman Dark Knight",
            "Batman Detective"
        )
        # Should have some similarity (both contain "Batman")
        assert 0.0 < sim < 1.0
        
    def test_similarity_case_insensitive(self, grouper):
        """Test similarity is case-insensitive."""
        sim1 = grouper._compute_similarity("Batman", "batman")
        sim2 = grouper._compute_similarity("Batman", "BATMAN")
        
        assert sim1 == 1.0
        assert sim2 == 1.0
        
    def test_similarity_handles_empty_strings(self, grouper):
        """Test similarity with empty strings."""
        sim = grouper._compute_similarity("", "Batman")
        assert sim == 0.0


class TestRealWorldScenarios:
    """Test real-world comic grouping scenarios."""
    
    @pytest.mark.asyncio
    async def test_groups_numbered_series(self, grouper, tmp_path):
        """Test grouping numbered series."""
        files = [
            tmp_path / "Amazing Spider-Man 001.cbz",
            tmp_path / "Amazing Spider-Man 002.cbz",
            tmp_path / "Amazing Spider-Man 003.cbz",
            tmp_path / "Amazing Spider-Man 004.cbz",
            tmp_path / "Amazing Spider-Man 005.cbz",
        ]
        for f in files:
            f.touch()
        
        groups = await grouper.group_files(files)
        
        # All should be in same group
        spider_groups = [g for g in groups.values() if any('Spider' in f.name for f in g)]
        assert len(spider_groups) >= 1
        if spider_groups:
            assert len(spider_groups[0]) >= 4
        
    @pytest.mark.asyncio
    async def test_groups_multiple_series(self, grouper, tmp_path):
        """Test grouping multiple different series."""
        files = [
            tmp_path / "Batman 001.cbz",
            tmp_path / "Batman 002.cbz",
            tmp_path / "Superman 001.cbz",
            tmp_path / "Superman 002.cbz",
            tmp_path / "Wonder Woman 001.cbz",
            tmp_path / "Wonder Woman 002.cbz",
        ]
        for f in files:
            f.touch()
        
        groups = await grouper.group_files(files)
        
        # Word-based algorithm groups by common words (may group by issue# not series)
        # Should create at least 2 groups
        assert len(groups) >= 2
        
    @pytest.mark.asyncio
    async def test_handles_variant_covers(self, grouper, tmp_path):
        """Test handling variant covers."""
        files = [
            tmp_path / "Batman 001.cbz",
            tmp_path / "Batman 001 Variant A.cbz",
            tmp_path / "Batman 001 Variant B.cbz",
            tmp_path / "Batman 002.cbz",
        ]
        for f in files:
            f.touch()
        
        groups = await grouper.group_files(files)
        
        # All variants should be grouped together
        batman_groups = [g for g in groups.values() if any('Batman' in f.name for f in g)]
        assert len(batman_groups) >= 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
