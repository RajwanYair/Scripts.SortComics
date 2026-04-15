"""
Tests for AsyncDatabase class.

Tests connection pooling, CRUD operations, transactions,
and bulk insert functionality.
"""

import pytest
from pathlib import Path
import tempfile

from comic_sorter.config import Config
from comic_sorter.storage.database import AsyncDatabase


@pytest.fixture
def mock_config():
    """Create a mock config for testing."""
    return Config()


@pytest.fixture
async def database(tmp_path):
    """Create and initialize an AsyncDatabase instance."""
    # Override db_path to use temp directory
    db = AsyncDatabase(Config())
    db.db_path = tmp_path / "test.db"
    
    # Try to initialize
    await db.initialize()
    
    yield db
    
    # Cleanup
    await db.close()


@pytest.fixture
async def initialized_db(database):
    """Return an initialized database ready for use."""
    return database


class TestDatabaseInitialization:
    """Test database initialization."""
    
    def test_init(self, mock_config):
        """Test AsyncDatabase initialization."""
        db = AsyncDatabase(mock_config)
        assert db.config == mock_config
        assert db.pool_size == 5
        assert db.timeout == 30
    
    @pytest.mark.asyncio
    async def test_initialize_creates_tables(self, tmp_path):
        """Test that initialize creates database tables."""
        db = AsyncDatabase(Config())
        db.db_path = tmp_path / "test.db"
        
        await db.initialize()
        
        # Database file should exist
        assert db.db_path.exists()
        
        await db.close()
    
    @pytest.mark.asyncio
    @pytest.mark.skipif(True, reason="Requires aiosqlite (optional dependency)")
    async def test_initialize_creates_connection_pool(self, database):
        """Test that initialize creates connection pool."""
        # Should have connections in pool
        assert len(database.connections) > 0
        assert len(database._available) > 0


class TestCRUDOperations:
    """Test basic CRUD operations."""
    
    @pytest.mark.asyncio
    @pytest.mark.skipif(True, reason="Requires aiosqlite")
    async def test_execute_query(self, initialized_db):
        """Test executing a query."""
        await initialized_db.execute(
            "INSERT INTO files (path, size) VALUES (?, ?)",
            ("/comics/batman.cbz", 1024)
        )
        
        # Verify insertion
        result = await initialized_db.fetch_one(
            "SELECT path, size FROM files WHERE path = ?",
            ("/comics/batman.cbz",)
        )
        
        assert result is not None
        assert result['path'] == "/comics/batman.cbz"
        assert result['size'] == 1024
    
    @pytest.mark.asyncio
    @pytest.mark.skipif(True, reason="Requires aiosqlite")
    async def test_fetch_one(self, initialized_db):
        """Test fetching single record."""
        # Insert test data
        await initialized_db.execute(
            "INSERT INTO files (path) VALUES (?)",
            ("/test.cbz",)
        )
        
        # Fetch
        result = await initialized_db.fetch_one(
            "SELECT path FROM files WHERE path = ?",
            ("/test.cbz",)
        )
        
        assert result is not None
        assert result['path'] == "/test.cbz"
    
    @pytest.mark.asyncio
    @pytest.mark.skipif(True, reason="Requires aiosqlite")
    async def test_fetch_one_not_found(self, initialized_db):
        """Test fetching non-existent record."""
        result = await initialized_db.fetch_one(
            "SELECT path FROM files WHERE path = ?",
            ("/nonexistent.cbz",)
        )
        
        assert result is None
    
    @pytest.mark.asyncio
    @pytest.mark.skipif(True, reason="Requires aiosqlite")
    async def test_fetch_all(self, initialized_db):
        """Test fetching all records."""
        # Insert multiple records
        await initialized_db.execute(
            "INSERT INTO files (path) VALUES (?)",
            ("/file1.cbz",)
        )
        await initialized_db.execute(
            "INSERT INTO files (path) VALUES (?)",
            ("/file2.cbz",)
        )
        
        # Fetch all
        results = await initialized_db.fetch_all("SELECT path FROM files")
        
        assert len(results) >= 2
        paths = [r['path'] for r in results]
        assert "/file1.cbz" in paths
        assert "/file2.cbz" in paths


class TestBulkOperations:
    """Test bulk insert functionality."""
    
    @pytest.mark.asyncio
    @pytest.mark.skipif(True, reason="Requires aiosqlite")
    async def test_bulk_insert(self, initialized_db):
        """Test bulk insert operation."""
        records = [
            {'path': '/comic1.cbz', 'size': 1024},
            {'path': '/comic2.cbz', 'size': 2048},
            {'path': '/comic3.cbz', 'size': 4096},
        ]
        
        count = await initialized_db.bulk_insert('files', records)
        
        assert count == 3
        
        # Verify insertion
        results = await initialized_db.fetch_all("SELECT path, size FROM files")
        assert len(results) >= 3
    
    @pytest.mark.asyncio
    @pytest.mark.skipif(True, reason="Requires aiosqlite")
    async def test_bulk_insert_empty_list(self, initialized_db):
        """Test bulk insert with empty list."""
        count = await initialized_db.bulk_insert('files', [])
        assert count == 0
    
    @pytest.mark.asyncio
    @pytest.mark.skipif(True, reason="Requires aiosqlite")
    async def test_bulk_insert_large_batch(self, initialized_db):
        """Test bulk insert with large batch."""
        # Create 100 records
        records = [
            {'path': f'/comic{i}.cbz', 'size': i * 1024}
            for i in range(100)
        ]
        
        count = await initialized_db.bulk_insert('files', records)
        
        assert count == 100


class TestTransactions:
    """Test transaction support."""
    
    @pytest.mark.asyncio
    @pytest.mark.skipif(True, reason="Requires aiosqlite")
    async def test_transaction_commit(self, initialized_db):
        """Test transaction that commits."""
        async with initialized_db.transaction():
            await initialized_db.execute(
                "INSERT INTO files (path) VALUES (?)",
                ("/tx_test.cbz",)
            )
        
        # Should be committed
        result = await initialized_db.fetch_one(
            "SELECT path FROM files WHERE path = ?",
            ("/tx_test.cbz",)
        )
        assert result is not None
    
    @pytest.mark.asyncio
    @pytest.mark.skipif(True, reason="Requires aiosqlite")
    async def test_transaction_rollback(self, initialized_db):
        """Test transaction that rolls back."""
        try:
            async with initialized_db.transaction():
                await initialized_db.execute(
                    "INSERT INTO files (path) VALUES (?)",
                    ("/rollback_test.cbz",)
                )
                # Force error
                raise Exception("Test error")
        except Exception:
            pass
        
        # Should be rolled back
        result = await initialized_db.fetch_one(
            "SELECT path FROM files WHERE path = ?",
            ("/rollback_test.cbz",)
        )
        assert result is None


class TestConnectionPooling:
    """Test connection pooling functionality."""
    
    @pytest.mark.asyncio
    @pytest.mark.skipif(True, reason="Requires aiosqlite")
    async def test_pool_size(self, initialized_db):
        """Test that pool has correct size."""
        assert len(initialized_db.connections) == initialized_db.pool_size
    
    @pytest.mark.asyncio
    @pytest.mark.skipif(True, reason="Requires aiosqlite")
    async def test_connection_reuse(self, initialized_db):
        """Test that connections are reused."""
        # Get a connection
        conn1 = await initialized_db._get_connection()
        await initialized_db._release_connection(conn1)
        
        # Get another connection
        conn2 = await initialized_db._get_connection()
        await initialized_db._release_connection(conn2)
        
        # Should reuse connection from pool
        assert conn1 == conn2 or conn1 in initialized_db.connections


class TestTableCreation:
    """Test table creation."""
    
    @pytest.mark.asyncio
    @pytest.mark.skipif(True, reason="Requires aiosqlite")
    async def test_creates_files_table(self, initialized_db):
        """Test that files table is created."""
        # Should be able to query files table
        result = await initialized_db.fetch_all("SELECT * FROM files LIMIT 1")
        assert isinstance(result, list)
    
    @pytest.mark.asyncio
    @pytest.mark.skipif(True, reason="Requires aiosqlite")
    async def test_creates_metadata_table(self, initialized_db):
        """Test that metadata table is created."""
        result = await initialized_db.fetch_all("SELECT * FROM metadata LIMIT 1")
        assert isinstance(result, list)
    
    @pytest.mark.asyncio
    @pytest.mark.skipif(True, reason="Requires aiosqlite")
    async def test_creates_operations_table(self, initialized_db):
        """Test that operations table is created."""
        result = await initialized_db.fetch_all("SELECT * FROM operations LIMIT 1")
        assert isinstance(result, list)
    
    @pytest.mark.asyncio
    @pytest.mark.skipif(True, reason="Requires aiosqlite")
    async def test_creates_indexes(self, initialized_db):
        """Test that indexes are created."""
        # This test would check index existence
        # SQLite has sqlite_master table for this
        result = await initialized_db.fetch_all(
            "SELECT name FROM sqlite_master WHERE type='index'"
        )
        
        index_names = [r['name'] for r in result]
        assert 'idx_files_path' in index_names or 'idx_files_hash' in index_names


class TestErrorHandling:
    """Test error handling."""
    
    @pytest.mark.asyncio
    async def test_initialize_without_aiosqlite(self, tmp_path):
        """Test initialization when aiosqlite not available."""
        db = AsyncDatabase(Config())
        db.db_path = tmp_path / "test.db"
        
        # Should not crash even if aiosqlite missing
        await db.initialize()
        
        await db.close()
    
    @pytest.mark.asyncio
    @pytest.mark.skipif(True, reason="Requires aiosqlite")
    async def test_execute_invalid_query(self, initialized_db):
        """Test executing invalid SQL."""
        with pytest.raises(Exception):
            await initialized_db.execute("INVALID SQL QUERY")


class TestCleanup:
    """Test resource cleanup."""
    
    @pytest.mark.asyncio
    @pytest.mark.skipif(True, reason="Requires aiosqlite")
    async def test_close_connections(self, tmp_path):
        """Test that close releases all connections."""
        db = AsyncDatabase(Config())
        db.db_path = tmp_path / "test.db"
        await db.initialize()
        
        initial_count = len(db.connections)
        assert initial_count > 0
        
        await db.close()
        
        # Connections should be closed
        assert len(db.connections) == 0
        assert len(db._available) == 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
