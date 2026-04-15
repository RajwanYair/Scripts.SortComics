"""
Advanced search and filtering for comic collections.

Provides flexible search with regex patterns, metadata queries,
tag-based filtering, and natural language queries.
"""

import asyncio
import logging
import re
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Pattern, Set, Tuple

try:
    from fuzzywuzzy import fuzz
except ImportError:
    fuzz = None


@dataclass
class SearchQuery:
    """Search query specification."""
    text: Optional[str] = None  # Text search (filename/metadata)
    regex: Optional[str] = None  # Regex pattern
    series: Optional[str] = None  # Series name
    publisher: Optional[str] = None  # Publisher
    year_min: Optional[int] = None  # Min publication year
    year_max: Optional[int] = None  # Max publication year
    issue_min: Optional[int] = None  # Min issue number
    issue_max: Optional[int] = None  # Max issue number
    format: Optional[str] = None  # File format (cbz, pdf, etc.)
    tags: Optional[Set[str]] = None  # Tag filter
    size_min: Optional[int] = None  # Min file size (bytes)
    size_max: Optional[int] = None  # Max file size (bytes)
    modified_after: Optional[datetime] = None  # Modified after date
    modified_before: Optional[datetime] = None  # Modified before date
    fuzzy_threshold: int = 80  # Fuzzy match threshold (0-100)


@dataclass
class SearchResult:
    """Search result item."""
    file_path: Path
    score: float  # Relevance score (0-1)
    matches: Dict[str, Any]  # What matched and why
    metadata: Dict[str, Any]  # File metadata


class AdvancedSearchEngine:
    """Advanced search engine with multiple query types."""
    
    def __init__(self, use_fuzzy: bool = True):
        """Initialize search engine.
        
        Args:
            use_fuzzy: Enable fuzzy string matching
        """
        self.use_fuzzy = use_fuzzy and (fuzz is not None)
        
        if use_fuzzy and fuzz is None:
            logging.warning(
                "fuzzywuzzy not available, fuzzy matching disabled. "
                "Install with: pip install fuzzywuzzy python-Levenshtein"
            )
    
    def _fuzzy_match(self, text1: str, text2: str, threshold: int = 80) -> bool:
        """Check if strings match fuzzily.
        
        Args:
            text1: First string
            text2: Second string
            threshold: Match threshold (0-100)
        
        Returns:
            True if match score >= threshold
        """
        if not self.use_fuzzy:
            return text1.lower() == text2.lower()
        
        score = fuzz.partial_ratio(text1.lower(), text2.lower())
        return score >= threshold
    
    def _match_text(
        self,
        target: str,
        query: str,
        fuzzy: bool = False,
        threshold: int = 80
    ) -> Tuple[bool, float]:
        """Match text with optional fuzzy matching.
        
        Args:
            target: Text to search in
            query: Query string
            fuzzy: Use fuzzy matching
            threshold: Fuzzy match threshold
        
        Returns:
            Tuple of (matched, score)
        """
        if not target or not query:
            return False, 0.0
        
        target_lower = target.lower()
        query_lower = query.lower()
        
        # Exact substring match
        if query_lower in target_lower:
            return True, 1.0
        
        # Fuzzy match
        if fuzzy and self.use_fuzzy:
            score = fuzz.partial_ratio(target_lower, query_lower)
            if score >= threshold:
                return True, score / 100.0
        
        return False, 0.0
    
    def _match_regex(self, target: str, pattern: str) -> Tuple[bool, List[str]]:
        """Match regex pattern.
        
        Args:
            target: Text to search in
            pattern: Regex pattern
        
        Returns:
            Tuple of (matched, captured_groups)
        """
        try:
            compiled = re.compile(pattern, re.IGNORECASE)
            match = compiled.search(target)
            if match:
                return True, list(match.groups())
            return False, []
        except re.error as e:
            logging.error(f"Invalid regex pattern '{pattern}': {e}")
            return False, []
    
    def _match_range(
        self,
        value: Optional[int],
        min_val: Optional[int],
        max_val: Optional[int]
    ) -> bool:
        """Check if value is in range.
        
        Args:
            value: Value to check
            min_val: Minimum (inclusive)
            max_val: Maximum (inclusive)
        
        Returns:
            True if in range
        """
        if value is None:
            return True  # No value to filter
        
        if min_val is not None and value < min_val:
            return False
        
        if max_val is not None and value > max_val:
            return False
        
        return True
    
    def _match_date_range(
        self,
        date: Optional[datetime],
        after: Optional[datetime],
        before: Optional[datetime]
    ) -> bool:
        """Check if date is in range.
        
        Args:
            date: Date to check
            after: After date (inclusive)
            before: Before date (inclusive)
        
        Returns:
            True if in range
        """
        if date is None:
            return True
        
        if after and date < after:
            return False
        
        if before and date > before:
            return False
        
        return True
    
    def match_file(
        self,
        file_path: Path,
        metadata: Dict[str, Any],
        query: SearchQuery
    ) -> Optional[SearchResult]:
        """Check if file matches search query.
        
        Args:
            file_path: File path
            metadata: File metadata
            query: Search query
        
        Returns:
            SearchResult if match, None otherwise
        """
        score = 0.0
        max_score = 0.0
        matches = {}
        
        # Text search (filename + metadata)
        if query.text:
            max_score += 1.0
            
            # Check filename
            matched, text_score = self._match_text(
                file_path.stem,
                query.text,
                fuzzy=True,
                threshold=query.fuzzy_threshold
            )
            
            if matched:
                score += text_score
                matches['text_filename'] = file_path.stem
            
            # Check series
            elif metadata.get('series'):
                matched, text_score = self._match_text(
                    metadata['series'],
                    query.text,
                    fuzzy=True,
                    threshold=query.fuzzy_threshold
                )
                if matched:
                    score += text_score
                    matches['text_series'] = metadata['series']
        
        # Regex search
        if query.regex:
            max_score += 1.0
            matched, groups = self._match_regex(file_path.stem, query.regex)
            if matched:
                score += 1.0
                matches['regex'] = {'pattern': query.regex, 'groups': groups}
        
        # Series filter
        if query.series:
            max_score += 1.0
            series = metadata.get('series', '')
            if series:
                matched, series_score = self._match_text(
                    series,
                    query.series,
                    fuzzy=True,
                    threshold=query.fuzzy_threshold
                )
                if matched:
                    score += series_score
                    matches['series'] = series
        
        # Publisher filter
        if query.publisher:
            max_score += 1.0
            publisher = metadata.get('publisher', '')
            if publisher:
                matched, pub_score = self._match_text(
                    publisher,
                    query.publisher,
                    fuzzy=True,
                    threshold=query.fuzzy_threshold
                )
                if matched:
                    score += pub_score
                    matches['publisher'] = publisher
        
        # Year range
        if query.year_min or query.year_max:
            max_score += 1.0
            year = metadata.get('year', 0)
            if self._match_range(year, query.year_min, query.year_max):
                score += 1.0
                matches['year'] = year
        
        # Issue range
        if query.issue_min or query.issue_max:
            max_score += 1.0
            issue = metadata.get('issue', 0)
            if self._match_range(issue, query.issue_min, query.issue_max):
                score += 1.0
                matches['issue'] = issue
        
        # Format filter
        if query.format:
            max_score += 1.0
            file_ext = file_path.suffix.lstrip('.')
            if file_ext.lower() == query.format.lower():
                score += 1.0
                matches['format'] = file_ext
        
        # Tag filter
        if query.tags:
            max_score += 1.0
            file_tags = set(metadata.get('tags', []))
            if query.tags & file_tags:  # Any tag match
                score += 1.0
                matches['tags'] = list(query.tags & file_tags)
        
        # Size range
        if query.size_min or query.size_max:
            max_score += 1.0
            try:
                size = file_path.stat().st_size
                if self._match_range(size, query.size_min, query.size_max):
                    score += 1.0
                    matches['size'] = size
            except OSError:
                pass
        
        # Modified date range
        if query.modified_after or query.modified_before:
            max_score += 1.0
            try:
                mtime = datetime.fromtimestamp(file_path.stat().st_mtime)
                if self._match_date_range(mtime, query.modified_after, query.modified_before):
                    score += 1.0
                    matches['modified'] = mtime
            except OSError:
                pass
        
        # Calculate normalized score
        if max_score > 0 and score > 0:
            normalized_score = score / max_score
            
            return SearchResult(
                file_path=file_path,
                score=normalized_score,
                matches=matches,
                metadata=metadata
            )
        
        return None
    
    async def search(
        self,
        files: List[Path],
        metadata_map: Dict[Path, Dict[str, Any]],
        query: SearchQuery,
        max_results: Optional[int] = None
    ) -> List[SearchResult]:
        """Search files with query.
        
        Args:
            files: List of files to search
            metadata_map: Dict mapping files to metadata
            query: Search query
            max_results: Max results to return
        
        Returns:
            List of search results, sorted by score
        """
        results = []
        
        for file_path in files:
            metadata = metadata_map.get(file_path, {})
            result = self.match_file(file_path, metadata, query)
            if result:
                results.append(result)
        
        # Sort by score (descending)
        results.sort(key=lambda r: r.score, reverse=True)
        
        # Limit results
        if max_results:
            results = results[:max_results]
        
        return results


class QueryBuilder:
    """Build complex search queries from natural language."""
    
    # Keywords for different query types
    KEYWORDS = {
        'series': ['series:', 'title:', 'name:'],
        'publisher': ['publisher:', 'pub:', 'by:'],
        'year': ['year:', 'date:', 'published:'],
        'issue': ['issue:', '#', 'number:'],
        'format': ['format:', 'type:', 'ext:'],
        'tag': ['tag:', 'tags:'],
    }
    
    @classmethod
    def parse_natural_language(cls, query_text: str) -> SearchQuery:
        """Parse natural language query into SearchQuery.
        
        Args:
            query_text: Natural language query
        
        Returns:
            SearchQuery object
        
        Examples:
            "batman series:detective year:1939-1945"
            "spider-man publisher:marvel format:cbz"
            "issue:1-50 tag:first_appearance"
        """
        query = SearchQuery()
        remaining_text = query_text
        
        # Extract series
        for keyword in cls.KEYWORDS['series']:
            if keyword in remaining_text.lower():
                idx = remaining_text.lower().index(keyword)
                end_idx = cls._find_next_keyword(remaining_text, idx + len(keyword))
                value = remaining_text[idx + len(keyword):end_idx].strip()
                query.series = value
                remaining_text = remaining_text[:idx] + remaining_text[end_idx:]
                break
        
        # Extract publisher
        for keyword in cls.KEYWORDS['publisher']:
            if keyword in remaining_text.lower():
                idx = remaining_text.lower().index(keyword)
                end_idx = cls._find_next_keyword(remaining_text, idx + len(keyword))
                value = remaining_text[idx + len(keyword):end_idx].strip()
                query.publisher = value
                remaining_text = remaining_text[:idx] + remaining_text[end_idx:]
                break
        
        # Extract year range
        for keyword in cls.KEYWORDS['year']:
            if keyword in remaining_text.lower():
                idx = remaining_text.lower().index(keyword)
                end_idx = cls._find_next_keyword(remaining_text, idx + len(keyword))
                value = remaining_text[idx + len(keyword):end_idx].strip()
                
                # Parse range (1939-1945) or single year
                if '-' in value:
                    parts = value.split('-')
                    if len(parts) == 2:
                        try:
                            query.year_min = int(parts[0])
                            query.year_max = int(parts[1])
                        except ValueError:
                            pass
                else:
                    try:
                        year = int(value)
                        query.year_min = year
                        query.year_max = year
                    except ValueError:
                        pass
                
                remaining_text = remaining_text[:idx] + remaining_text[end_idx:]
                break
        
        # Extract issue range
        for keyword in cls.KEYWORDS['issue']:
            if keyword in remaining_text.lower():
                idx = remaining_text.lower().index(keyword)
                end_idx = cls._find_next_keyword(remaining_text, idx + len(keyword))
                value = remaining_text[idx + len(keyword):end_idx].strip()
                
                # Parse range or single issue
                if '-' in value:
                    parts = value.split('-')
                    if len(parts) == 2:
                        try:
                            query.issue_min = int(parts[0])
                            query.issue_max = int(parts[1])
                        except ValueError:
                            pass
                else:
                    try:
                        issue = int(value)
                        query.issue_min = issue
                        query.issue_max = issue
                    except ValueError:
                        pass
                
                remaining_text = remaining_text[:idx] + remaining_text[end_idx:]
                break
        
        # Extract format
        for keyword in cls.KEYWORDS['format']:
            if keyword in remaining_text.lower():
                idx = remaining_text.lower().index(keyword)
                end_idx = cls._find_next_keyword(remaining_text, idx + len(keyword))
                value = remaining_text[idx + len(keyword):end_idx].strip()
                query.format = value
                remaining_text = remaining_text[:idx] + remaining_text[end_idx:]
                break
        
        # Extract tags
        for keyword in cls.KEYWORDS['tag']:
            if keyword in remaining_text.lower():
                idx = remaining_text.lower().index(keyword)
                end_idx = cls._find_next_keyword(remaining_text, idx + len(keyword))
                value = remaining_text[idx + len(keyword):end_idx].strip()
                
                # Split by comma or space
                tags = [t.strip() for t in re.split(r'[,\s]+', value) if t.strip()]
                query.tags = set(tags)
                
                remaining_text = remaining_text[:idx] + remaining_text[end_idx:]
                break
        
        # Remaining text is general search
        remaining_text = remaining_text.strip()
        if remaining_text:
            query.text = remaining_text
        
        return query
    
    @staticmethod
    def _find_next_keyword(text: str, start_pos: int) -> int:
        """Find position of next keyword."""
        # Find next space or end of string
        next_space = text.find(' ', start_pos)
        if next_space == -1:
            return len(text)
        
        # Check if there's a keyword marker after the space
        keywords_flat = [
            kw for kw_list in QueryBuilder.KEYWORDS.values() 
            for kw in kw_list
        ]
        
        for i in range(next_space, len(text)):
            for keyword in keywords_flat:
                if text[i:].lower().startswith(keyword):
                    return i
        
        return len(text)


async def search_collection(
    files: List[Path],
    metadata_map: Dict[Path, Dict[str, Any]],
    query_text: str,
    max_results: int = 100,
    use_fuzzy: bool = True
) -> List[SearchResult]:
    """High-level search function.
    
    Args:
        files: List of files to search
        metadata_map: File metadata mapping
        query_text: Natural language query
        max_results: Max results
        use_fuzzy: Enable fuzzy matching
    
    Returns:
        List of search results
    
    Examples:
        >>> results = await search_collection(
        ...     files,
        ...     metadata,
        ...     "batman series:detective year:1939-1950"
        ... )
    """
    # Parse query
    query = QueryBuilder.parse_natural_language(query_text)
    
    # Create search engine
    engine = AdvancedSearchEngine(use_fuzzy=use_fuzzy)
    
    # Execute search
    results = await engine.search(
        files,
        metadata_map,
        query,
        max_results=max_results
    )
    
    return results


__all__ = [
    "SearchQuery",
    "SearchResult",
    "AdvancedSearchEngine",
    "QueryBuilder",
    "search_collection",
]
