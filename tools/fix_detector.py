#!/usr/bin/env python3
"""Fix SmartSeriesDetector to use pattern types"""
import re

# Read file
with open('comic_sorter.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Find the detect method
detect_start = content.find('    def detect(self, filename):')
detect_end = content.find('    def extract_series_name(self, filename):')

if detect_start == -1 or detect_end == -1:
    print("ERROR: Could not find detect method")
    exit(1)

# Replacement detect method
new_detect = '''    def detect(self, filename):
        """Detect series information from filename."""
        stem = Path(filename).stem
        
        result = {
            'series': '',
            'volume': None,
            'issue': None,
            'year': None,
            'issue_padded': None,
            'confidence': 0.0
        }
        
        # Extract year (4 digits in parentheses or brackets) - but not as issue
        year_match = re.search(r'[\\(\\[](\d{4})[\\)\\]]', stem)
        if year_match:
            result['year'] = year_match.group(1)
        
        # Try each pattern
        for pattern, ptype in self.compiled_patterns:
            match = pattern.search(stem)
            if match:
                groups = match.groups()
                
                if ptype == 'vol_issue':
                    result['volume'] = groups[0]
                    result['issue'] = groups[1]
                    result['confidence'] = 0.95
                elif ptype == 'year_issue':
                    result['year'] = groups[0]
                    result['issue'] = groups[1]
                    result['confidence'] = 0.9
                elif ptype == 'issue':
                    result['issue'] = groups[0]
                    result['confidence'] = 0.85
                elif ptype == 'issue_total':
                    result['issue'] = groups[0]
                    result['confidence'] = 0.7
                
                # Pad issue number to 4 digits
                if result['issue']:
                    result['issue_padded'] = result['issue'].zfill(4)
                
                # Extract series name (everything before the match)
                series_end = match.start()
                result['series'] = stem[:series_end].strip(' _-')
                
                break
        
        # If no pattern matched, treat entire filename as series
        if not result['series']:
            result['series'] = stem
            result['confidence'] = 0.3
        
        return result
    
'''

# Replace detect method
new_content = content[:detect_start] + new_detect + content[detect_end:]

# Also fix PATTERNS and __init__
patterns_start = content.find('    # Common patterns for issue/volume detection')
init_end = content.find('    def detect(self, filename):')

new_patterns_init = '''    # Common patterns for issue/volume detection
    PATTERNS = [
        (r'(?:vol\\.?|volume)\\s*(\\d+)\\s*#?(\\d+)', 'vol_issue'),
        (r'v(\\d+)\\s*#(\\d+)', 'vol_issue'),
        (r'\\((\\d{4})\\)\\s*(\\d+)', 'year_issue'),
        (r'(?:issue\\s*)?#(\\d+)', 'issue'),
        (r'[_\\-\\s](\\d{3,4})(?:\\.|$)', 'issue'),
        (r'(\\d+)\\s*of\\s*(\\d+)', 'issue_total'),
    ]
    
    def __init__(self):
        self.compiled_patterns = [(re.compile(p, re.IGNORECASE), t) for p, t in self.PATTERNS]
    
'''

new_content2 = new_content[:patterns_start] + new_patterns_init + new_content[init_end:]

# Write file
with open('comic_sorter.py', 'w', encoding='utf-8') as f:
    f.write(new_content2)

print("✓ Fixed SmartSeriesDetector")
print(f"Original: {len(content)} chars")
print(f"New: {len(new_content2)} chars")
