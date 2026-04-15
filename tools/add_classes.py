#!/usr/bin/env python3
"""Script to add CoverExtractor and DatabaseBackend classes to comic_sorter.py"""

cover_and_db_classes = '''

class CoverExtractor:
    """Extract cover images from comic files."""
    
    def __init__(self, config):
        self.config = config
        self.covers_dir = config.get('metadata', 'covers_dir')
        self.create_thumbnails = config.get('metadata', 'create_thumbnails')
        self.thumbnail_size = tuple(config.get('metadata', 'thumbnail_size'))
    
    def extract_cover(self, file_path, output_dir):
        """Extract cover image from comic file."""
        file_path = Path(file_path)
        ext = file_path.suffix.lower()
        
        if ext == '.cbz':
            return self._extract_from_cbz(file_path, output_dir)
        elif ext == '.pdf':
            return self._extract_from_pdf(file_path, output_dir)
        else:
            logging.debug(f"Cover extraction not supported for {ext}")
            return None
    
    def _extract_from_cbz(self, file_path, output_dir):
        """Extract cover from CBZ archive."""
        if not HAS_PIL:
            logging.warning("Pillow not available, skipping cover extraction")
            return None
        
        try:
            import zipfile
            with zipfile.ZipFile(file_path, 'r') as zf:
                # Get list of image files
                image_files = sorted([f for f in zf.namelist() 
                                    if f.lower().endswith(('.jpg', '.jpeg', '.png', '.gif', '.webp'))])
                
                if not image_files:
                    logging.debug(f"No images found in {file_path.name}")
                    return None
                
                # Extract first image
                first_image = image_files[0]
                image_data = zf.read(first_image)
                
                # Save cover
                cover_name = file_path.stem + '_cover' + Path(first_image).suffix
                cover_path = output_dir / cover_name
                
                with open(cover_path, 'wb') as f:
                    f.write(image_data)
                
                # Create thumbnail if requested
                if self.create_thumbnails:
                    self.create_thumbnail(cover_path, output_dir)
                
                return cover_path
                
        except Exception as e:
            logging.warning(f"Error extracting cover from {file_path.name}: {e}")
            return None
    
    def _extract_from_pdf(self, file_path, output_dir):
        """Extract first page from PDF as cover."""
        try:
            # Try pdf2image first
            from pdf2image import convert_from_path
            
            images = convert_from_path(str(file_path), first_page=1, last_page=1)
            if images:
                cover_name = file_path.stem + '_cover.png'
                cover_path = output_dir / cover_name
                images[0].save(cover_path, 'PNG')
                
                if self.create_thumbnails:
                    self.create_thumbnail(cover_path, output_dir)
                
                return cover_path
        except ImportError:
            logging.debug("pdf2image not available, skipping PDF cover extraction")
        except Exception as e:
            logging.warning(f"Error extracting PDF cover from {file_path.name}: {e}")
        
        return None
    
    def create_thumbnail(self, image_path, output_dir):
        """Create thumbnail from image."""
        if not HAS_PIL:
            return None
        
        try:
            from PIL import Image
            
            img = Image.open(image_path)
            img.thumbnail(self.thumbnail_size)
            
            thumb_name = Path(image_path).stem + '_thumb' + Path(image_path).suffix
            thumb_path = output_dir / thumb_name
            img.save(thumb_path)
            
            return thumb_path
        except Exception as e:
            logging.warning(f"Error creating thumbnail: {e}")
            return None


class DatabaseBackend:
    """SQLite database for tracking processed files and operations."""
    
    def __init__(self, db_path):
        self.db_path = db_path
        self.conn = None
        self._init_database()
    
    def _init_database(self):
        """Initialize database schema."""
        import sqlite3
        
        self.conn = sqlite3.connect(self.db_path)
        cursor = self.conn.cursor()
        
        # Files table
        cursor.execute(\'\'\'
            CREATE TABLE IF NOT EXISTS files (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                file_path TEXT UNIQUE NOT NULL,
                format TEXT,
                file_size INTEGER,
                series TEXT,
                issue TEXT,
                volume TEXT,
                title TEXT,
                publisher TEXT,
                year TEXT,
                metadata_json TEXT,
                added_timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        \'\'\')
        
        # Operations table
        cursor.execute(\'\'\'
            CREATE TABLE IF NOT EXISTS operations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                operation_type TEXT NOT NULL,
                source_path TEXT,
                dest_path TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                details TEXT
            )
        \'\'\')
        
        self.conn.commit()
    
    def add_file(self, file_path, format_type, file_size, metadata):
        """Add file record to database."""
        import json
        
        cursor = self.conn.cursor()
        
        try:
            cursor.execute(\'\'\'
                INSERT OR REPLACE INTO files 
                (file_path, format, file_size, series, issue, volume, title, publisher, year, metadata_json)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            \'\'\', (
                str(file_path),
                format_type,
                file_size,
                metadata.get('series'),
                metadata.get('issue'),
                metadata.get('volume'),
                metadata.get('title'),
                metadata.get('publisher'),
                metadata.get('year'),
                json.dumps(metadata)
            ))
            
            self.conn.commit()
            return cursor.lastrowid
        except Exception as e:
            logging.error(f"Error adding file to database: {e}")
            return None
    
    def search_by_series(self, series_name):
        """Search for files by series name."""
        cursor = self.conn.cursor()
        cursor.execute('SELECT * FROM files WHERE series LIKE ?', (f'%{series_name}%',))
        return cursor.fetchall()
    
    def log_operation(self, operation_type, source_path, dest_path=None, details=None):
        """Log an operation to the database."""
        cursor = self.conn.cursor()
        
        try:
            cursor.execute(\'\'\'
                INSERT INTO operations (operation_type, source_path, dest_path, details)
                VALUES (?, ?, ?, ?)
            \'\'\', (operation_type, str(source_path), str(dest_path) if dest_path else None, details))
            
            self.conn.commit()
        except Exception as e:
            logging.error(f"Error logging operation: {e}")
    
    def get_statistics(self):
        """Get database statistics."""
        cursor = self.conn.cursor()
        
        stats = {}
        
        # Total files
        cursor.execute('SELECT COUNT(*) FROM files')
        stats['total_files'] = cursor.fetchone()[0]
        
        # Format breakdown
        cursor.execute('SELECT format, COUNT(*) FROM files GROUP BY format')
        stats['format_breakdown'] = dict(cursor.fetchall())
        
        # Series count
        cursor.execute('SELECT COUNT(DISTINCT series) FROM files WHERE series IS NOT NULL')
        stats['unique_series'] = cursor.fetchone()[0]
        
        return stats
    
    def close(self):
        """Close database connection."""
        if self.conn:
            self.conn.close()

'''

# Read original file
with open('comic_sorter.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Find insertion point (before "# ============================================================================\n# FORMAT CONVERSION")
marker = '\n# ============================================================================\n# FORMAT CONVERSION AND SIZE-BASED DEDUPLICATION\n# ============================================================================\n'
pos = content.find(marker)

if pos == -1:
    print("ERROR: Could not find insertion point")
    exit(1)

# Insert new classes
new_content = content[:pos] + cover_and_db_classes + content[pos:]

# Write updated file
with open('comic_sorter.py', 'w', encoding='utf-8') as f:
    f.write(new_content)

print(f"Successfully added CoverExtractor and DatabaseBackend classes")
print(f"Original file: {len(content)} chars, {content.count(chr(10))+1} lines")
print(f"New file: {len(new_content)} chars, {new_content.count(chr(10))+1} lines")
print(f"Added: {len(cover_and_db_classes)} chars, {cover_and_db_classes.count(chr(10))} lines")
