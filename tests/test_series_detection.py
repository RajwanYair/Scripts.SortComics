"""
Unit tests for ML series detection functionality.
"""

import pytest
from pathlib import Path

from comic_sorter.operations.series_detection import (
    MLSeriesDetector,
    RuleBasedSeriesDetector,
    SeriesCluster,
    detect_series
)


class TestMLSeriesDetector:
    """Test MLSeriesDetector class."""
    
    def test_init_default(self):
        """Test detector initialization with defaults."""
        try:
            from sentence_transformers import SentenceTransformer
        except ImportError:
            pytest.skip("sentence-transformers not installed")
        
        detector = MLSeriesDetector()
        assert detector.model_name == 'all-MiniLM-L6-v2'
        assert detector.clustering_method == 'agglomerative'
        assert detector.distance_threshold == 0.5
        assert detector.min_cluster_size == 2
    
    def test_init_custom_params(self):
        """Test detector initialization with custom params."""
        try:
            from sentence_transformers import SentenceTransformer
        except ImportError:
            pytest.skip("sentence-transformers not installed")
        
        detector = MLSeriesDetector(
            model_name='all-mpnet-base-v2',
            clustering_method='dbscan',
            distance_threshold=0.3,
            min_cluster_size=3
        )
        assert detector.model_name == 'all-mpnet-base-v2'
        assert detector.clustering_method == 'dbscan'
        assert detector.distance_threshold == 0.3
        assert detector.min_cluster_size == 3
    
    def test_preprocess_filename(self):
        """Test filename preprocessing."""
        try:
            from sentence_transformers import SentenceTransformer
        except ImportError:
            pytest.skip("sentence-transformers not installed")
        
        detector = MLSeriesDetector()
        
        # Test year removal
        result = detector.preprocess_filename(Path("Batman_2020_#001.cbz"))
        assert "2020" not in result
        assert "Batman" in result
        
        # Test issue number removal
        result = detector.preprocess_filename(Path("Spider-Man_#123.cbz"))
        assert "123" not in result or "#" not in result
        assert "Spider" in result or "Man" in result
        
        # Test format marker removal
        result = detector.preprocess_filename(Path("Superman_v1_digital.cbz"))
        assert "digital" not in result.lower()
        assert "Superman" in result
    
    def test_compute_embedding(self):
        """Test embedding computation."""
        try:
            from sentence_transformers import SentenceTransformer
        except ImportError:
            pytest.skip("sentence-transformers not installed")
        
        detector = MLSeriesDetector()
        
        text = "Batman Detective Comics"
        embedding = detector.compute_embedding(text)
        
        assert embedding is not None
        assert len(embedding) == 384  # all-MiniLM-L6-v2 size
        assert embedding.dtype.name.startswith('float')
    
    def test_compute_embeddings_batch(self):
        """Test batch embedding computation."""
        try:
            from sentence_transformers import SentenceTransformer
        except ImportError:
            pytest.skip("sentence-transformers not installed")
        
        detector = MLSeriesDetector()
        
        texts = ["Batman", "Superman", "Wonder Woman"]
        embeddings = detector.compute_embeddings_batch(texts)
        
        assert embeddings.shape[0] == 3
        assert embeddings.shape[1] == 384
    
    def test_extract_series_name_single_file(self, temp_dir: Path):
        """Test series name extraction from single file."""
        try:
            from sentence_transformers import SentenceTransformer
        except ImportError:
            pytest.skip("sentence-transformers not installed")
        
        detector = MLSeriesDetector()
        
        files = [temp_dir / "Batman #001.cbz"]
        name = detector.extract_series_name(files)
        
        assert "Batman" in name or name  # Should extract something
    
    def test_extract_series_name_multiple_files(self, temp_dir: Path):
        """Test series name extraction from multiple files."""
        try:
            from sentence_transformers import SentenceTransformer
        except ImportError:
            pytest.skip("sentence-transformers not installed")
        
        detector = MLSeriesDetector()
        
        files = [
            temp_dir / "Batman Detective Comics #001.cbz",
            temp_dir / "Batman Detective Comics #002.cbz",
            temp_dir / "Batman Detective Comics #003.cbz",
        ]
        name = detector.extract_series_name(files)
        
        # Should find common words
        assert "Batman" in name or "Detective" in name or "Comics" in name
    
    def test_detect_series_simple(self, sample_comic_files: list[Path]):
        """Test series detection with sample files."""
        try:
            from sentence_transformers import SentenceTransformer
        except ImportError:
            pytest.skip("sentence-transformers not installed")
        
        detector = MLSeriesDetector(min_cluster_size=2)
        
        series = detector.detect_series(sample_comic_files)
        
        assert isinstance(series, list)
        
        # Should detect at least Spider-Man and Batman series
        assert len(series) >= 2
        
        # Check series structure
        for s in series:
            assert isinstance(s, SeriesCluster)
            assert s.series_id >= 0
            assert s.series_name
            assert len(s.files) >= 2  # min_cluster_size
            assert 0.0 <= s.confidence <= 1.0
            assert 'file_count' in s.metadata
    
    def test_detect_series_no_files(self):
        """Test series detection with no files."""
        try:
            from sentence_transformers import SentenceTransformer
        except ImportError:
            pytest.skip("sentence-transformers not installed")
        
        detector = MLSeriesDetector()
        
        series = detector.detect_series([])
        
        assert series == []
    
    @pytest.mark.asyncio
    async def test_detect_series_async(self, sample_comic_files: list[Path]):
        """Test async series detection."""
        try:
            from sentence_transformers import SentenceTransformer
        except ImportError:
            pytest.skip("sentence-transformers not installed")
        
        detector = MLSeriesDetector(min_cluster_size=2)
        
        series = await detector.detect_series_async(sample_comic_files)
        
        assert isinstance(series, list)
        assert len(series) >= 2


class TestRuleBasedSeriesDetector:
    """Test RuleBasedSeriesDetector class."""
    
    def test_init(self):
        """Test detector initialization."""
        detector = RuleBasedSeriesDetector(min_cluster_size=3)
        assert detector.min_cluster_size == 3
    
    def test_extract_series_name_with_hash(self):
        """Test series name extraction with # pattern."""
        detector = RuleBasedSeriesDetector()
        
        name = detector.extract_series_name("Batman #001")
        assert name == "Batman"
        
        name = detector.extract_series_name("Spider-Man #123")
        assert name == "Spider-Man"
    
    def test_extract_series_name_with_dash(self):
        """Test series name extraction with dash pattern."""
        detector = RuleBasedSeriesDetector()
        
        name = detector.extract_series_name("Superman - 001")
        assert name == "Superman"
    
    def test_extract_series_name_with_volume(self):
        """Test series name extraction with volume."""
        detector = RuleBasedSeriesDetector()
        
        name = detector.extract_series_name("X-Men v2 #001")
        assert "X-Men" in name  # Should contain series name
    
    def test_extract_series_name_with_year(self):
        """Test series name extraction with year."""
        detector = RuleBasedSeriesDetector()
        
        name = detector.extract_series_name("Avengers (2020) #001")
        assert "Avengers" in name  # Should contain series name
    
    def test_extract_series_name_no_pattern(self):
        """Test extraction when no pattern matches."""
        detector = RuleBasedSeriesDetector()
        
        name = detector.extract_series_name("Random Comic Book")
        assert name is None
    
    def test_detect_series(self, sample_comic_files: list[Path]):
        """Test series detection with sample files."""
        detector = RuleBasedSeriesDetector(min_cluster_size=2)
        
        series = detector.detect_series(sample_comic_files)
        
        assert isinstance(series, list)
        
        # Should detect at least Spider-Man and Batman
        assert len(series) >= 2
        
        # Check series structure
        for s in series:
            assert isinstance(s, SeriesCluster)
            assert s.series_name
            assert len(s.files) >= 2
            assert s.confidence == 0.7  # Rule-based confidence
            assert s.metadata['method'] == 'rule_based'
    
    def test_detect_series_with_uncategorized(self, temp_dir: Path):
        """Test detection with uncategorized files."""
        detector = RuleBasedSeriesDetector(min_cluster_size=2)
        
        # Create files with and without patterns
        files = [
            temp_dir / "Batman #001.cbz",
            temp_dir / "Batman #002.cbz",
            temp_dir / "Random1.cbz",
            temp_dir / "Random2.cbz",
        ]
        for f in files:
            f.touch()
        
        series = detector.detect_series(files)
        
        # Should detect Batman series
        batman_series = [s for s in series if "Batman" in s.series_name]
        assert len(batman_series) == 1
        
        # Should have uncategorized group
        uncategorized = [s for s in series if "Uncategorized" in s.series_name]
        assert len(uncategorized) == 1


class TestDetectSeries:
    """Test high-level detect_series function."""
    
    @pytest.mark.asyncio
    async def test_detect_series_ml(self, sample_comic_files: list[Path]):
        """Test ML-based series detection."""
        try:
            from sentence_transformers import SentenceTransformer
        except ImportError:
            pytest.skip("sentence-transformers not installed")
        
        series = await detect_series(
            sample_comic_files,
            method='ml',
            min_cluster_size=2
        )
        
        assert isinstance(series, list)
        assert len(series) >= 2
    
    @pytest.mark.asyncio
    async def test_detect_series_rules(self, sample_comic_files: list[Path]):
        """Test rule-based series detection."""
        series = await detect_series(
            sample_comic_files,
            method='rules',
            min_cluster_size=2
        )
        
        assert isinstance(series, list)
        assert len(series) >= 2
    
    @pytest.mark.asyncio
    async def test_detect_series_fallback_to_rules(self, sample_comic_files: list[Path], monkeypatch):
        """Test fallback from ML to rules when ML unavailable."""
        # Mock ImportError for ML detection
        def mock_init(*args, **kwargs):
            raise ImportError("sentence-transformers not available")
        
        monkeypatch.setattr(
            'comic_sorter.operations.series_detection.MLSeriesDetector.__init__',
            mock_init
        )
        
        # Should fallback to rules
        series = await detect_series(
            sample_comic_files,
            method='ml',  # Request ML
            min_cluster_size=2
        )
        
        # Should still work via fallback
        assert isinstance(series, list)
    
    @pytest.mark.asyncio
    async def test_detect_series_invalid_method(self, sample_comic_files: list[Path]):
        """Test invalid method raises error."""
        with pytest.raises(ValueError, match="Invalid method"):
            await detect_series(sample_comic_files, method='invalid')
    
    @pytest.mark.asyncio
    async def test_detect_series_empty_list(self):
        """Test detection with empty file list."""
        series = await detect_series([], method='rules')
        assert series == []
