"""
Tests for utility functions.

Tests context managers, file operations, async utilities,
error handling, and string utilities.
"""

import asyncio
import hashlib
import tempfile
from pathlib import Path

import pytest

from comic_sorter.utils import (
    temp_directory,
    ensure_directory,
    safe_operation,
    safe_operation_async,
    compute_file_hash,
    compute_file_hash_async,
    gather_with_concurrency,
    async_timer,
    truncate_string,
    sanitize_filename,
)


class TestContextManagers:
    """Test context manager utilities."""
    
    def test_temp_directory_creates_dir(self, tmp_path):
        """Test temp_directory creates temporary directory."""
        test_file = tmp_path / "test.cbz"
        test_file.touch()
        
        with temp_directory(test_file, prefix='test') as temp_dir:
            assert temp_dir.exists()
            assert temp_dir.is_dir()
            assert temp_dir.parent == tmp_path
            assert 'test' in temp_dir.name
    
    def test_temp_directory_cleanup(self, tmp_path):
        """Test temp_directory cleans up after exit."""
        test_file = tmp_path / "test.cbz"
        test_file.touch()
        temp_dir_path = None
        
        with temp_directory(test_file, prefix='test') as temp_dir:
            temp_dir_path = temp_dir
            marker = temp_dir / "marker.txt"
            marker.write_text("test")
        
        # Directory should be removed
        assert not temp_dir_path.exists()
    
    def test_temp_directory_cleanup_on_exception(self, tmp_path):
        """Test temp_directory cleans up even on exception."""
        test_file = tmp_path / "test.cbz"
        test_file.touch()
        temp_dir_path = None
        
        try:
            with temp_directory(test_file, prefix='test') as temp_dir:
                temp_dir_path = temp_dir
                raise ValueError("Test exception")
        except ValueError:
            pass
        
        # Directory should still be removed
        assert not temp_dir_path.exists()
    
    def test_ensure_directory_creates_dir(self, tmp_path):
        """Test ensure_directory creates directory."""
        new_dir = tmp_path / "new" / "nested" / "dir"
        
        result = ensure_directory(new_dir)
        
        assert new_dir.exists()
        assert new_dir.is_dir()
        assert result == new_dir
    
    def test_ensure_directory_existing_dir(self, tmp_path):
        """Test ensure_directory works with existing directory."""
        existing = tmp_path / "existing"
        existing.mkdir()
        
        result = ensure_directory(existing)
        
        assert existing.exists()
        assert result == existing
    
    def test_ensure_directory_returns_path(self, tmp_path):
        """Test ensure_directory returns Path for chaining."""
        new_dir = tmp_path / "chained"
        
        # Should allow chaining
        file_path = ensure_directory(new_dir) / "file.txt"
        file_path.touch()
        
        assert file_path.exists()


class TestErrorHandling:
    """Test error handling utilities."""
    
    def test_safe_operation_success(self):
        """Test safe_operation with successful operation."""
        result = safe_operation(lambda: 42)
        assert result == 42
    
    def test_safe_operation_failure(self):
        """Test safe_operation with failing operation."""
        def failing_op():
            raise ValueError("Test error")
        
        result = safe_operation(failing_op, default=0)
        assert result == 0
    
    def test_safe_operation_default_none(self):
        """Test safe_operation returns None by default on error."""
        def failing_op():
            raise RuntimeError("Error")
        
        result = safe_operation(failing_op)
        assert result is None
    
    def test_safe_operation_no_exception(self):
        """Test safe_operation doesn't catch when operation succeeds."""
        call_count = [0]
        
        def operation():
            call_count[0] += 1
            return "success"
        
        result = safe_operation(operation)
        assert result == "success"
        assert call_count[0] == 1
    
    @pytest.mark.asyncio
    async def test_safe_operation_async_success(self):
        """Test safe_operation_async with successful operation."""
        async def async_op():
            await asyncio.sleep(0.01)
            return 42
        
        result = await safe_operation_async(async_op)
        assert result == 42
    
    @pytest.mark.asyncio
    async def test_safe_operation_async_failure(self):
        """Test safe_operation_async with failing operation."""
        async def failing_async_op():
            await asyncio.sleep(0.01)
            raise ValueError("Async error")
        
        result = await safe_operation_async(failing_async_op, default=0)
        assert result == 0
    
    @pytest.mark.asyncio
    async def test_safe_operation_async_sync_callable(self):
        """Test safe_operation_async with sync callable."""
        def sync_op():
            return 99
        
        result = await safe_operation_async(sync_op)
        assert result == 99


class TestFileHashing:
    """Test file hashing utilities."""
    
    def test_compute_file_hash_md5(self, tmp_path):
        """Test MD5 hash computation."""
        test_file = tmp_path / "test.txt"
        test_file.write_bytes(b"Hello, World!")
        
        hash_result = compute_file_hash(test_file, algorithm='md5')
        
        # Verify with hashlib
        expected = hashlib.md5(b"Hello, World!").hexdigest()
        assert hash_result == expected
    
    def test_compute_file_hash_sha256(self, tmp_path):
        """Test SHA256 hash computation."""
        test_file = tmp_path / "test.txt"
        test_file.write_bytes(b"Test data")
        
        hash_result = compute_file_hash(test_file, algorithm='sha256')
        
        expected = hashlib.sha256(b"Test data").hexdigest()
        assert hash_result == expected
    
    def test_compute_file_hash_sha1(self, tmp_path):
        """Test SHA1 hash computation."""
        test_file = tmp_path / "test.txt"
        test_file.write_bytes(b"SHA1 test")
        
        hash_result = compute_file_hash(test_file, algorithm='sha1')
        
        expected = hashlib.sha1(b"SHA1 test").hexdigest()
        assert hash_result == expected
    
    def test_compute_file_hash_large_file(self, tmp_path):
        """Test hashing large file (chunked reading)."""
        test_file = tmp_path / "large.dat"
        # Create 1MB file
        test_file.write_bytes(b"x" * 1024 * 1024)
        
        hash_result = compute_file_hash(test_file, algorithm='md5', chunk_size=8192)
        
        assert hash_result is not None
        assert len(hash_result) == 32  # MD5 hex digest length
    
    def test_compute_file_hash_nonexistent_file(self, tmp_path):
        """Test hashing nonexistent file returns None."""
        nonexistent = tmp_path / "does_not_exist.txt"
        
        hash_result = compute_file_hash(nonexistent)
        
        assert hash_result is None
    
    def test_compute_file_hash_empty_file(self, tmp_path):
        """Test hashing empty file."""
        empty_file = tmp_path / "empty.txt"
        empty_file.touch()
        
        hash_result = compute_file_hash(empty_file, algorithm='md5')
        
        # Empty file has known MD5
        expected = hashlib.md5(b"").hexdigest()
        assert hash_result == expected
    
    @pytest.mark.asyncio
    async def test_compute_file_hash_async(self, tmp_path):
        """Test async file hashing."""
        test_file = tmp_path / "async_test.txt"
        test_file.write_bytes(b"Async hash test")
        
        hash_result = await compute_file_hash_async(test_file, algorithm='md5')
        
        expected = hashlib.md5(b"Async hash test").hexdigest()
        assert hash_result == expected
    
    @pytest.mark.asyncio
    async def test_compute_file_hash_async_failure(self, tmp_path):
        """Test async hashing with nonexistent file."""
        nonexistent = tmp_path / "missing.txt"
        
        hash_result = await compute_file_hash_async(nonexistent)
        
        assert hash_result is None


class TestAsyncUtilities:
    """Test async utility functions."""
    
    @pytest.mark.asyncio
    async def test_gather_with_concurrency(self):
        """Test concurrent task execution with limit."""
        results = []
        
        async def task(n):
            await asyncio.sleep(0.01)
            results.append(n)
            return n * 2
        
        outputs = await gather_with_concurrency(
            3,  # Max 3 concurrent
            task(1),
            task(2),
            task(3),
            task(4),
            task(5)
        )
        
        assert outputs == [2, 4, 6, 8, 10]
        assert len(results) == 5
    
    @pytest.mark.asyncio
    async def test_gather_with_concurrency_empty(self):
        """Test gather_with_concurrency with no tasks."""
        outputs = await gather_with_concurrency(5)
        assert outputs == []
    
    @pytest.mark.asyncio
    async def test_gather_with_concurrency_limit_1(self):
        """Test sequential execution with concurrency=1."""
        execution_order = []
        
        async def task(n):
            execution_order.append(f"start-{n}")
            await asyncio.sleep(0.01)
            execution_order.append(f"end-{n}")
            return n
        
        await gather_with_concurrency(1, task(1), task(2))
        
        # With concurrency=1, should be fully sequential
        assert execution_order[0] == "start-1"
        assert execution_order[1] == "end-1"
    
    @pytest.mark.asyncio
    async def test_async_timer(self, caplog):
        """Test async_timer logs elapsed time."""
        import logging
        caplog.set_level(logging.INFO)
        
        async with async_timer("Test operation"):
            await asyncio.sleep(0.05)
        
        # Check log contains timing message
        assert any("Test operation completed" in record.message for record in caplog.records)
        assert any("0.0" in record.message for record in caplog.records)  # Should show time
    
    @pytest.mark.asyncio
    async def test_async_timer_with_exception(self, caplog):
        """Test async_timer logs even on exception."""
        import logging
        caplog.set_level(logging.INFO)
        
        try:
            async with async_timer("Failing operation"):
                await asyncio.sleep(0.01)
                raise ValueError("Test error")
        except ValueError:
            pass
        
        # Should still log timing
        assert any("Failing operation completed" in record.message for record in caplog.records)


class TestStringUtilities:
    """Test string utility functions."""
    
    def test_truncate_string_short(self):
        """Test truncating string shorter than max_length."""
        result = truncate_string("Short", max_length=50)
        assert result == "Short"
    
    def test_truncate_string_exact_length(self):
        """Test string exactly at max_length."""
        result = truncate_string("Exact", max_length=5)
        assert result == "Exact"
    
    def test_truncate_string_long(self):
        """Test truncating long string."""
        long_string = "This is a very long string that needs truncation"
        result = truncate_string(long_string, max_length=20)
        
        assert len(result) == 20
        assert result.endswith("...")
        assert "This is a very" in result
    
    def test_truncate_string_custom_suffix(self):
        """Test truncation with custom suffix."""
        result = truncate_string("Long string here", max_length=10, suffix=">>")
        
        assert len(result) == 10
        assert result.endswith(">>")
    
    def test_truncate_string_empty(self):
        """Test truncating empty string."""
        result = truncate_string("", max_length=10)
        assert result == ""
    
    def test_sanitize_filename_clean(self):
        """Test sanitizing clean filename."""
        result = sanitize_filename("clean_filename.txt")
        assert result == "clean_filename.txt"
    
    def test_sanitize_filename_invalid_chars(self):
        """Test sanitizing filename with invalid characters."""
        result = sanitize_filename("file<name>:test.txt")
        assert result == "file_name__test.txt"
        assert "<" not in result
        assert ">" not in result
        assert ":" not in result
    
    def test_sanitize_filename_all_invalid(self):
        """Test sanitizing filename with all invalid Windows characters."""
        invalid = '<>:"/\\|?*'
        result = sanitize_filename(f"test{invalid}file.txt")
        
        for char in invalid:
            assert char not in result
        assert result.startswith("test")
        assert result.endswith("file.txt")
    
    def test_sanitize_filename_custom_replacement(self):
        """Test sanitizing with custom replacement character."""
        result = sanitize_filename("file:name.txt", replacement="-")
        assert result == "file-name.txt"
    
    def test_sanitize_filename_empty(self):
        """Test sanitizing empty string."""
        result = sanitize_filename("")
        assert result == ""
    
    def test_sanitize_filename_path_separators(self):
        """Test sanitizing removes path separators."""
        result = sanitize_filename("path/to\\file.txt")
        assert "/" not in result
        assert "\\" not in result
        assert result == "path_to_file.txt"


class TestIntegration:
    """Test integration between utilities."""
    
    def test_temp_directory_with_file_hash(self, tmp_path):
        """Test using temp_directory with file hashing."""
        source_file = tmp_path / "source.txt"
        source_file.write_bytes(b"Test data")
        
        with temp_directory(source_file, prefix='hash') as temp_dir:
            # Copy file to temp
            temp_file = temp_dir / "temp.txt"
            temp_file.write_bytes(b"Test data")
            
            # Hash both files
            hash1 = compute_file_hash(source_file)
            hash2 = compute_file_hash(temp_file)
            
            assert hash1 == hash2
        
        # Temp dir should be cleaned up
        assert not temp_dir.exists()
    
    def test_safe_operation_with_ensure_directory(self, tmp_path):
        """Test safe_operation wrapping ensure_directory."""
        new_dir = tmp_path / "safe" / "nested"
        
        result = safe_operation(
            lambda: ensure_directory(new_dir),
            default=None
        )
        
        assert result is not None
        assert new_dir.exists()
    
    @pytest.mark.asyncio
    async def test_async_timer_with_gather(self):
        """Test async_timer with gather_with_concurrency."""
        async def task(n):
            await asyncio.sleep(0.01)
            return n
        
        async with async_timer("Concurrent tasks"):
            results = await gather_with_concurrency(
                5,
                task(1),
                task(2),
                task(3)
            )
        
        assert results == [1, 2, 3]


class TestEdgeCases:
    """Test edge cases and boundary conditions."""
    
    def test_compute_file_hash_special_characters(self, tmp_path):
        """Test hashing file with special characters in name."""
        special_file = tmp_path / "file_!@#$%^&().txt"
        special_file.write_bytes(b"Special")
        
        hash_result = compute_file_hash(special_file)
        
        assert hash_result is not None
    
    def test_sanitize_filename_unicode(self):
        """Test sanitizing filename with unicode characters."""
        result = sanitize_filename("file_测试_тест.txt")
        # Unicode should be preserved, only invalid chars removed
        assert "测试" in result
        assert "тест" in result
    
    def test_truncate_string_unicode(self):
        """Test truncating string with unicode."""
        unicode_string = "Hello 世界 мир العالم"
        result = truncate_string(unicode_string, max_length=15)
        
        assert len(result) == 15
        assert result.endswith("...")
    
    @pytest.mark.asyncio
    async def test_gather_with_concurrency_exceptions(self):
        """Test gather_with_concurrency propagates exceptions."""
        async def failing_task():
            await asyncio.sleep(0.01)
            raise ValueError("Task failed")
        
        async def success_task():
            return 42
        
        with pytest.raises(ValueError, match="Task failed"):
            await gather_with_concurrency(2, failing_task(), success_task())
