#!/usr/bin/env python3
"""Fix remaining issues in comic_sorter.py"""

with open('comic_sorter.py', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Add extract_metadata alias after extract_from_file
old_extract = '''    def extract_from_file(self, file_path):
        """Extract metadata from any supported file type."""
        ext = file_path.suffix.lower()
        
        if ext == '.cbz':
            return self.extract_from_cbz(file_path)
        elif ext == '.cbr':
            return self.extract_from_cbr(file_path)'''

new_extract = '''    def extract_from_file(self, file_path):
        """Extract metadata from any supported file type."""
        ext = file_path.suffix.lower()
        
        if ext == '.cbz':
            return self.extract_from_cbz(file_path)
        elif ext == '.cbr':
            return self.extract_from_cbr(file_path)
    
    def extract_metadata(self, file_path):
        """Alias for extract_from_file for backward compatibility."""
        return self.extract_from_file(file_path)'''

content = content.replace(old_extract, new_extract)

# 2. Fix _fallback_metadata to replace underscores in title
old_fallback = '''            'title': file_path.stem,'''
new_fallback = '''            'title': file_path.stem.replace('_', ' '),'''

content = content.replace(old_fallback, new_fallback)

# 3. Fix FileGrouper __init__ signature
old_grouper = '''    def __init__(self, config, normalizer):
        self.config = config
        self.normalizer = normalizer
        self.threshold = config.get('operation', 'threshold')
        self.method = config.get('operation', 'grouping_method')'''

new_grouper = '''    def __init__(self, config, normalizer, metadata_extractor=None, series_detector=None):
        self.config = config
        self.normalizer = normalizer
        self.metadata_extractor = metadata_extractor
        self.series_detector = series_detector
        self.threshold = config.get('operation', 'threshold')
        self.method = config.get('operation', 'grouping_method')
        self.grouping_mode = config.get('metadata', 'grouping_mode') if config.get('metadata') else 'filename\''''

content = content.replace(old_grouper, new_grouper)

# Write back
with open('comic_sorter.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("✓ Fixed all three issues:")
print("  1. Added extract_metadata alias")
print("  2. Fixed _fallback_metadata to replace underscores")
print("  3. Updated FileGrouper.__init__ signature")
