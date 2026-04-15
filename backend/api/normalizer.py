"""
Normalizer API endpoints for testing filename/dirname normalization.
Allows users to configure and test normalization settings interactively.
"""

import os
import re
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

router = APIRouter(prefix="/normalizer", tags=["normalizer"])


class NormalizerConfig(BaseModel):
    """Normalization configuration options."""
    remove_leading_numbers: bool = Field(True, description="Remove leading numbers from filenames")
    move_numbers_to_end: bool = Field(True, description="Move numbers to end of filename")
    replace_special_chars: bool = Field(True, description="Replace special characters with spaces")
    collapse_underscores: bool = Field(True, description="Collapse multiple underscores into one")
    remove_single_letter_prefix: bool = Field(True, description="Remove single letter prefixes like 'a_'")
    pad_numbers: bool = Field(True, description="Pad numbers to fixed width")
    number_padding_width: int = Field(3, ge=1, le=10, description="Width for number padding")
    unwanted_prefixes: List[str] = Field(default_factory=list, description="Prefixes to remove")
    unwanted_postfixes: List[str] = Field(default_factory=list, description="Postfixes to remove")
    lowercase: bool = Field(False, description="Convert to lowercase")
    remove_brackets: bool = Field(True, description="Remove content in brackets")


class NormalizeRequest(BaseModel):
    """Request to normalize text."""
    text: str = Field(..., description="Filename or directory name to normalize")
    config: Optional[NormalizerConfig] = Field(None, description="Custom normalization config")


class NormalizeBatchRequest(BaseModel):
    """Request to normalize multiple texts."""
    texts: List[str] = Field(..., description="List of filenames or directory names to normalize")
    config: Optional[NormalizerConfig] = Field(None, description="Custom normalization config")


class NormalizeResponse(BaseModel):
    """Normalization result."""
    original: str
    normalized: str
    steps: List[Dict[str, str]]  # Step-by-step transformation log


class NormalizeBatchResponse(BaseModel):
    """Batch normalization result."""
    results: List[NormalizeResponse]
    config_used: NormalizerConfig


class Normalizer:
    """Interactive normalizer with step-by-step logging."""
    
    def __init__(self, config: NormalizerConfig):
        self.config = config
        self._patterns = self._compile_patterns()
    
    def _compile_patterns(self) -> dict:
        """Compile regex patterns."""
        return {
            'leading_numbers': re.compile(r'^\d+[_\-.\s]+'),
            'special_chars': re.compile(r'[_\-]+'),
            'multiple_spaces': re.compile(r'\s{2,}'),
            'number_sequences': re.compile(r'(\d+)'),
            'brackets': re.compile(r'[\[\(][^\]\)]*[\]\)]'),
            'unsafe_chars': re.compile(r'[<>:"|?*\\\/]'),
            'single_letter_prefix': re.compile(r'^[a-zA-Z]_'),
        }
    
    def normalize(self, text: str) -> NormalizeResponse:
        """Normalize text with step-by-step logging."""
        original = text
        steps = []
        
        # Extract extension if present
        stem, ext = os.path.splitext(text)
        result = stem
        
        def log_step(name: str, before: str, after: str):
            if before != after:
                steps.append({"step": name, "before": before, "after": after})
        
        # Step 1: Remove unwanted prefixes
        if self.config.unwanted_prefixes:
            before = result
            for prefix in self.config.unwanted_prefixes:
                if result.lower().startswith(prefix.lower()):
                    result = result[len(prefix):]
                    break
            log_step("Remove unwanted prefix", before, result)
        
        # Step 2: Remove unwanted postfixes
        if self.config.unwanted_postfixes:
            before = result
            for postfix in self.config.unwanted_postfixes:
                if result.lower().endswith(postfix.lower()):
                    result = result[:-len(postfix)]
                    break
            log_step("Remove unwanted postfix", before, result)
        
        # Step 3: Remove single letter prefix
        if self.config.remove_single_letter_prefix:
            before = result
            result = self._patterns['single_letter_prefix'].sub('', result)
            log_step("Remove single letter prefix", before, result)
        
        # Step 4: Remove leading numbers
        if self.config.remove_leading_numbers:
            before = result
            result = self._patterns['leading_numbers'].sub('', result)
            log_step("Remove leading numbers", before, result)
        
        # Step 5: Remove brackets content
        if self.config.remove_brackets:
            before = result
            result = self._patterns['brackets'].sub('', result)
            log_step("Remove brackets", before, result)
        
        # Step 6: Replace special chars
        if self.config.replace_special_chars:
            before = result
            result = self._patterns['special_chars'].sub(' ', result)
            log_step("Replace special chars", before, result)
        
        # Step 7: Collapse spaces
        if self.config.collapse_underscores:
            before = result
            result = self._patterns['multiple_spaces'].sub(' ', result).strip()
            result = re.sub(r'_+', '_', result)
            log_step("Collapse spaces/underscores", before, result)
        
        # Step 8: Move numbers to end
        if self.config.move_numbers_to_end:
            before = result
            result = self._move_numbers_to_end(result)
            log_step("Move numbers to end", before, result)
        
        # Step 9: Pad numbers
        if self.config.pad_numbers:
            before = result
            result = self._pad_numbers(result)
            log_step("Pad numbers", before, result)
        
        # Step 10: Sanitize unsafe chars
        before = result
        result = self._patterns['unsafe_chars'].sub('_', result)
        log_step("Sanitize unsafe chars", before, result)
        
        # Step 11: Lowercase
        if self.config.lowercase:
            before = result
            result = result.lower()
            log_step("Convert to lowercase", before, result)
        
        # Final trim
        result = result.strip()
        
        # Add extension back
        normalized = f"{result}{ext}" if ext else result
        
        return NormalizeResponse(
            original=original,
            normalized=normalized,
            steps=steps
        )
    
    def _move_numbers_to_end(self, text: str) -> str:
        """Move number sequences to end of string."""
        numbers = self._patterns['number_sequences'].findall(text)
        text_without_numbers = self._patterns['number_sequences'].sub('', text).strip()
        text_without_numbers = re.sub(r'\s+', ' ', text_without_numbers).strip()
        
        if numbers and text_without_numbers:
            return f"{text_without_numbers} {' '.join(numbers)}"
        return text
    
    def _pad_numbers(self, text: str) -> str:
        """Pad number sequences to fixed width."""
        width = self.config.number_padding_width
        
        def pad_match(match):
            return match.group(1).zfill(width)
        
        return self._patterns['number_sequences'].sub(pad_match, text)


def get_default_config() -> NormalizerConfig:
    """Get default normalization config."""
    return NormalizerConfig(
        remove_leading_numbers=True,
        move_numbers_to_end=True,
        replace_special_chars=True,
        collapse_underscores=True,
        remove_single_letter_prefix=True,
        pad_numbers=True,
        number_padding_width=3,
        unwanted_prefixes=["chapter_"],
        unwanted_postfixes=["_epub", "_pdf", "_cbr", "_cbz", "_zip", "_rar"],
        lowercase=False,
        remove_brackets=True
    )


@router.get("/config")
async def get_normalizer_config() -> NormalizerConfig:
    """Get current/default normalization configuration."""
    return get_default_config()


@router.post("/test")
async def test_normalization(request: NormalizeRequest) -> NormalizeResponse:
    """
    Test normalization on a single filename/dirname.
    
    Returns the normalized result with step-by-step transformation log.
    """
    config = request.config or get_default_config()
    normalizer = Normalizer(config)
    return normalizer.normalize(request.text)


@router.post("/batch")
async def test_batch_normalization(request: NormalizeBatchRequest) -> NormalizeBatchResponse:
    """
    Test normalization on multiple filenames/dirnames.
    
    Returns all results with the configuration used.
    """
    config = request.config or get_default_config()
    normalizer = Normalizer(config)
    
    results = [normalizer.normalize(text) for text in request.texts]
    
    return NormalizeBatchResponse(
        results=results,
        config_used=config
    )


@router.post("/preview-config")
async def preview_config_changes(
    texts: List[str],
    current_config: NormalizerConfig,
    new_config: NormalizerConfig
) -> Dict[str, Any]:
    """
    Preview the difference between two configurations.
    
    Returns before/after comparison for each text.
    """
    current_normalizer = Normalizer(current_config)
    new_normalizer = Normalizer(new_config)
    
    comparisons = []
    for text in texts:
        current_result = current_normalizer.normalize(text)
        new_result = new_normalizer.normalize(text)
        
        comparisons.append({
            "original": text,
            "with_current_config": current_result.normalized,
            "with_new_config": new_result.normalized,
            "changed": current_result.normalized != new_result.normalized
        })
    
    return {
        "comparisons": comparisons,
        "changes_count": sum(1 for c in comparisons if c["changed"]),
        "total": len(comparisons)
    }
