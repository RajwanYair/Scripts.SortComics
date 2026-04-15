"""Fix remaining test failures."""
import re

with open('comic_sorter.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Fix 1: Format field should be uppercase without dot
old_format = """    def _fallback_metadata(self, file_path):
        \"\"\"Generate basic metadata from filename when no embedded metadata exists.\"\"\"
        return {
            'filename': file_path.name,
            'series': file_path.stem,
            'issue': '',
            'volume': '',
            'publisher': '',
            'year': '',
            'writer': '',
            'title': file_path.stem.replace('_', ' '),
            'page_count': '0',
            'summary': '',
            'source': 'filename',
            'file_path': str(file_path),
            'file_size': file_path.stat().st_size if file_path.exists() else 0,
            'format': file_path.suffix.lower()
        }"""

new_format = """    def _fallback_metadata(self, file_path):
        \"\"\"Generate basic metadata from filename when no embedded metadata exists.\"\"\"
        return {
            'filename': file_path.name,
            'series': file_path.stem,
            'issue': '',
            'volume': '',
            'publisher': '',
            'year': '',
            'writer': '',
            'title': file_path.stem.replace('_', ' '),
            'page_count': '0',
            'summary': '',
            'source': 'filename',
            'file_path': str(file_path),
            'file_size': file_path.stat().st_size if file_path.exists() else 0,
            'format': file_path.suffix.lstrip('.').upper() if file_path.suffix else 'UNKNOWN'
        }"""

content = content.replace(old_format, new_format)

# Fix 2: group_files should accept optional file_metadata parameter
old_sig = """    def group_files(self, files):
        \"\"\"Group files using the configured method.\"\"\"
        if self.method == 'simple':
            return self._group_simple(files)
        elif self.method == 'union_find':
            return self._group_union_find(files)
        else:  # word_based
            return self._group_word_based(files)"""

new_sig = """    def group_files(self, files, file_metadata=None):
        \"\"\"Group files using the configured method.
        
        Args:
            files: List of file paths to group
            file_metadata: Optional dict mapping file paths to metadata dicts
        \"\"\"
        # Use metadata-based grouping if enabled and metadata provided
        if file_metadata and self.grouping_mode == 'metadata':
            return self._group_by_metadata(files, file_metadata)
        
        # Otherwise use traditional similarity-based grouping
        if self.method == 'simple':
            return self._group_simple(files)
        elif self.method == 'union_find':
            return self._group_union_find(files)
        else:  # word_based
            return self._group_word_based(files)
    
    def _group_by_metadata(self, files, file_metadata):
        \"\"\"Group files by extracted metadata (series, volume).\"\"\"
        from collections import defaultdict
        groups_dict = defaultdict(list)
        
        for file_path in files:
            file_key = str(file_path)
            metadata = file_metadata.get(file_key, {})
            
            # Create grouping key from series and volume
            series = metadata.get('series', 'Unknown')
            volume = metadata.get('volume', '')
            group_key = f"{series}_v{volume}" if volume else series
            
            groups_dict[group_key].append(file_path)
        
        return list(groups_dict.values())"""

content = content.replace(old_sig, new_sig)

with open('comic_sorter.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("✓ Fixed format field to return uppercase extension")
print("✓ Fixed group_files to accept file_metadata parameter")
print("✓ Added _group_by_metadata method")

# Verify syntax
import py_compile
try:
    py_compile.compile('comic_sorter.py', doraise=True)
    print("✓ Syntax is valid")
except SyntaxError as e:
    print(f"Sorry: {e}")
