#!/usr/bin/env python3
"""Fix comic_sorter.py issues properly"""

with open('comic_sorter.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Find extract_from_file and rebuild it properly
for i, line in enumerate(lines):
    if 'def extract_from_file(self, file_path):' in line:
        # Replace the broken method with correct version
        new_method = [
            '    def extract_from_file(self, file_path):\n',
            '        """Extract metadata from any supported file type."""\n',
            '        ext = file_path.suffix.lower()\n',
            '        \n',
            '        if ext == \'.cbz\':\n',
            '            return self.extract_from_cbz(file_path)\n',
            '        elif ext == \'.cbr\':\n',
            '            return self.extract_from_cbr(file_path)\n',
            '        elif ext == \'.pdf\':\n',
            '            return self.extract_from_pdf(file_path)\n',
            '        elif ext == \'.epub\':\n',
            '            return self.extract_from_epub(file_path)\n',
            '        else:\n',
            '            return self._fallback_metadata(file_path)\n',
            '    \n',
            '    def extract_metadata(self, file_path):\n',
            '        """Alias for extract_from_file for backward compatibility."""\n',
            '        return self.extract_from_file(file_path)\n',
            '    \n'
        ]
        
        # Find the end of the broken method (next def)
        end_idx = i + 1
        while end_idx < len(lines) and not (lines[end_idx].strip().startswith('def ') and lines[end_idx][0:4] == '    '):
            end_idx += 1
        
        # Replace
        lines[i:end_idx] = new_method
        break

with open('comic_sorter.py', 'w', encoding='utf-8') as f:
    f.writelines(lines)

print("✓ Fixed extract_from_file and extract_metadata methods")
