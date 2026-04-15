"""
Comic Book Sorter v3.0.0 - Configuration Models
Modern type-safe configuration using Pydantic

Features:
- Full type validation with Pydantic
- Environment variable overrides
- Profile switching
- Auto-documentation
- Default values with validation
"""

from __future__ import annotations

import os
from enum import Enum
from pathlib import Path
from typing import Any, Literal, Optional

try:
    import tomllib  # Python 3.11+
except ImportError:
    import tomli as tomllib  # Fallback for Python 3.10

from pydantic import (
    BaseModel,
    Field,
    field_validator,
    model_validator,
    ConfigDict,
)
from pydantic_settings import BaseSettings, SettingsConfigDict


# =============================================================================
# ENUMS
# =============================================================================


class OperationMode(str, Enum):
    """File operation mode."""

    MOVE = "move"
    COPY = "copy"


class LogLevel(str, Enum):
    """Logging level."""

    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


class GroupingAlgorithm(str, Enum):
    """File grouping algorithm."""

    SIMPLE = "simple"
    UNION_FIND = "union_find"
    WORD_BASED = "word_based"
    ML_BASED = "ml_based"


class CaseNormalization(str, Enum):
    """Case normalization style."""

    TITLE = "title"
    LOWER = "lower"
    UPPER = "upper"
    NONE = "none"


class HashAlgorithm(str, Enum):
    """File hashing algorithm."""

    MD5 = "md5"
    SHA1 = "sha1"
    SHA256 = "sha256"
    XXHASH = "xxhash"


class PerceptualHashAlgorithm(str, Enum):
    """Perceptual hashing algorithm."""

    DHASH = "dhash"
    PHASH = "phash"
    AHASH = "ahash"
    WHASH = "whash"


class ConflictStrategy(str, Enum):
    """File conflict resolution strategy."""

    SKIP = "skip"
    OVERWRITE = "overwrite"
    RENAME = "rename"
    PROMPT = "prompt"


class DatabaseType(str, Enum):
    """Database backend type."""

    SQLITE = "sqlite"
    POSTGRES = "postgres"
    MYSQL = "mysql"


# =============================================================================
# CONFIGURATION MODELS
# =============================================================================


class GeneralConfig(BaseModel):
    """General application settings."""

    app_name: str = "Comic Book Sorter"
    version: str = "3.0.0"
    operation_mode: OperationMode = OperationMode.MOVE
    log_level: LogLevel = LogLevel.INFO
    log_file: Optional[str] = "comic_sorter.log"
    max_workers: int = Field(default=0, ge=0)
    dry_run: bool = False

    model_config = ConfigDict(use_enum_values=True)


class ProgressConfig(BaseModel):
    """Progress bar settings."""

    enabled: bool = True
    style: Literal["smooth", "ascii", "unicode"] = "smooth"
    update_interval_ms: int = Field(default=100, ge=10, le=1000)


class ScanningConfig(BaseModel):
    """File scanning settings."""

    formats: list[str] = ["cbz", "cbr", "pdf", "epub", "cb7", "cbt"]
    recursive: bool = True
    follow_symlinks: bool = False
    include_hidden: bool = False
    exclude_patterns: list[str] = Field(
        default=[
            "**/.*",
            "**/__MACOSX/**",
            "**/Thumbs.db",
            "**/.DS_Store",
        ]
    )
    min_file_size: int = Field(default=1024, ge=0)
    max_file_size: int = Field(default=0, ge=0)
    progress: ProgressConfig = Field(default_factory=ProgressConfig)

    @field_validator("formats")
    @classmethod
    def validate_formats(cls, v: list[str]) -> list[str]:
        """Ensure formats are lowercase without dots."""
        return [fmt.lower().lstrip(".") for fmt in v]


class NormalizationCacheConfig(BaseModel):
    """Normalization cache settings."""

    enabled: bool = True
    max_entries: int = Field(default=10000, ge=100)
    ttl_seconds: int = Field(default=3600, ge=60)


class NormalizationConfig(BaseModel):
    """Filename normalization settings."""

    enabled: bool = True
    remove_leading_numbers: bool = True
    replace_special_chars: bool = True
    special_char_replacements: list[str] = ["_", ".", "-", ","]
    collapse_spaces: bool = True
    move_numbers_to_end: bool = True
    pad_numbers: bool = True
    padding_width: int = Field(default=3, ge=1, le=10)
    remove_prefixes: list[str] = ["scans_daily", "comixology", "marvel", "dc"]
    normalize_case: CaseNormalization = CaseNormalization.TITLE
    cache: NormalizationCacheConfig = Field(default_factory=NormalizationCacheConfig)

    model_config = ConfigDict(use_enum_values=True)


class WordBasedGroupingConfig(BaseModel):
    """Word-based grouping algorithm settings."""

    min_word_length: int = Field(default=3, ge=1)
    stopwords: list[str] = Field(
        default=["the", "a", "an", "of", "and", "or", "but", "in", "on", "at", "to", "for"]
    )
    fuzzy_matching: bool = True
    fuzzy_threshold: float = Field(default=0.85, ge=0.0, le=1.0)


class MLBasedGroupingConfig(BaseModel):
    """ML-based grouping algorithm settings."""

    model: str = "sentence-transformers/all-MiniLM-L6-v2"
    clustering: Literal["hierarchical", "kmeans", "dbscan"] = "hierarchical"
    n_clusters: int = Field(default=0, ge=0)
    cache_embeddings: bool = True
    cache_path: str = ".comic_sorter_cache/embeddings"


class GroupingConfig(BaseModel):
    """File grouping settings."""

    algorithm: GroupingAlgorithm = GroupingAlgorithm.WORD_BASED
    threshold: float = Field(default=0.6, ge=0.0, le=1.0)
    min_group_size: int = Field(default=2, ge=1)
    max_group_size: int = Field(default=500, ge=1)
    word_based: WordBasedGroupingConfig = Field(default_factory=WordBasedGroupingConfig)
    ml_based: MLBasedGroupingConfig = Field(default_factory=MLBasedGroupingConfig)

    model_config = ConfigDict(use_enum_values=True)


class CoverConfig(BaseModel):
    """Cover image settings."""

    generate_thumbnails: bool = True
    thumbnail_size: tuple[int, int] = (300, 450)
    thumbnail_format: Literal["webp", "jpeg", "png"] = "webp"
    thumbnail_quality: int = Field(default=85, ge=1, le=100)


class ComicInfoConfig(BaseModel):
    """ComicInfo.xml settings."""

    fields: list[str] = Field(
        default=[
            "Series",
            "Number",
            "Volume",
            "Title",
            "Summary",
            "Publisher",
            "PublishDate",
            "Writer",
            "Artist",
            "Genre",
            "PageCount",
        ]
    )
    auto_generate: bool = False


class PDFMetadataConfig(BaseModel):
    """PDF metadata settings."""

    extract_text: bool = False
    max_text_length: int = Field(default=10000, ge=100)


class EPUBMetadataConfig(BaseModel):
    """EPUB metadata settings."""

    parse_manifest: bool = True
    extract_cover: bool = True


class MetadataCacheConfig(BaseModel):
    """Metadata cache settings."""

    enabled: bool = True
    max_entries: int = Field(default=5000, ge=100)
    ttl_seconds: int = Field(default=7200, ge=60)


class MetadataConfig(BaseModel):
    """Metadata extraction settings."""

    enabled: bool = True
    sources: list[str] = ["comicinfo", "filename", "epub_opf", "pdf_info"]
    extract_covers: bool = True
    cover_output_dir: str = "covers"
    covers: CoverConfig = Field(default_factory=CoverConfig)
    comicinfo: ComicInfoConfig = Field(default_factory=ComicInfoConfig)
    pdf: PDFMetadataConfig = Field(default_factory=PDFMetadataConfig)
    epub: EPUBMetadataConfig = Field(default_factory=EPUBMetadataConfig)
    cache: MetadataCacheConfig = Field(default_factory=MetadataCacheConfig)


class SQLiteConfig(BaseModel):
    """SQLite database settings."""

    path: str = "comic_sorter.db"
    pool_size: int = Field(default=5, ge=1, le=20)
    timeout: float = Field(default=30.0, ge=1.0)
    wal_mode: bool = True


class PostgresConfig(BaseModel):
    """PostgreSQL database settings."""

    host: str = "localhost"
    port: int = Field(default=5432, ge=1, le=65535)
    database: str = "comic_sorter"
    user: str = "comic_user"
    password: str = Field(default="", exclude=True)  # Use env var


class DatabasePoolConfig(BaseModel):
    """Database connection pool settings."""

    min_size: int = Field(default=2, ge=1)
    max_size: int = Field(default=10, ge=1)
    max_queries: int = Field(default=50000, ge=100)
    max_inactive_time: int = Field(default=300, ge=60)


class DatabaseMaintenanceConfig(BaseModel):
    """Database maintenance settings."""

    auto_vacuum: bool = True
    retention_days: int = Field(default=90, ge=0)


class DatabaseConfig(BaseModel):
    """Database settings."""

    type: DatabaseType = DatabaseType.SQLITE
    sqlite: SQLiteConfig = Field(default_factory=SQLiteConfig)
    postgres: PostgresConfig = Field(default_factory=PostgresConfig)
    pool: DatabasePoolConfig = Field(default_factory=DatabasePoolConfig)
    maintenance: DatabaseMaintenanceConfig = Field(default_factory=DatabaseMaintenanceConfig)

    model_config = ConfigDict(use_enum_values=True)


class HashDuplicateConfig(BaseModel):
    """Hash-based duplicate detection."""

    algorithm: HashAlgorithm = HashAlgorithm.XXHASH
    cache_hashes: bool = True

    model_config = ConfigDict(use_enum_values=True)


class PerceptualDuplicateConfig(BaseModel):
    """Perceptual hash duplicate detection."""

    algorithm: PerceptualHashAlgorithm = PerceptualHashAlgorithm.PHASH
    threshold: int = Field(default=5, ge=0, le=64)
    covers_only: bool = True

    model_config = ConfigDict(use_enum_values=True)


class MetadataDuplicateConfig(BaseModel):
    """Metadata-based duplicate detection."""

    compare_fields: list[str] = ["series", "number", "volume", "publisher"]
    fuzzy_threshold: float = Field(default=0.9, ge=0.0, le=1.0)


class DuplicatesConfig(BaseModel):
    """Duplicate detection settings."""

    enabled: bool = True
    methods: list[str] = ["hash", "perceptual", "metadata"]
    hash: HashDuplicateConfig = Field(default_factory=HashDuplicateConfig)
    perceptual: PerceptualDuplicateConfig = Field(default_factory=PerceptualDuplicateConfig)
    metadata: MetadataDuplicateConfig = Field(default_factory=MetadataDuplicateConfig)


class OperationPromptsConfig(BaseModel):
    """Operation confirmation prompts."""

    confirm_delete: bool = True
    confirm_overwrite: bool = True
    confirm_bulk_operations: bool = True
    auto_confirm_below: int = Field(default=10, ge=0)


class OperationBackupConfig(BaseModel):
    """Operation backup settings."""

    enabled: bool = True
    backup_dir: str = ".comic_sorter_backups"
    retention_days: int = Field(default=30, ge=0)
    compression: Literal["none", "zip", "tar.gz"] = "zip"


class OperationsConfig(BaseModel):
    """Operations and history settings."""

    log_operations: bool = True
    history_file: str = "comic_sorter_history.json"
    enable_undo: bool = True
    max_undo_stack: int = Field(default=100, ge=10)
    prompts: OperationPromptsConfig = Field(default_factory=OperationPromptsConfig)
    backup: OperationBackupConfig = Field(default_factory=OperationBackupConfig)


class BatchReportingConfig(BaseModel):
    """Batch processing reporting."""

    html_report: bool = True
    report_output: str = "batch_report.html"
    email_notifications: bool = False
    email_recipients: list[str] = Field(default=[])


class BatchConfig(BaseModel):
    """Batch processing settings."""

    enabled: bool = False
    input_file: str = "batch_config.json"
    parallel: bool = True
    max_parallel_batches: int = Field(default=4, ge=1)
    continue_on_error: bool = True
    reporting: BatchReportingConfig = Field(default_factory=BatchReportingConfig)


class OutputConflictsConfig(BaseModel):
    """Output file conflict handling."""

    strategy: ConflictStrategy = ConflictStrategy.RENAME
    rename_pattern: str = "{filename} ({counter})"

    model_config = ConfigDict(use_enum_values=True)


class OutputConfig(BaseModel):
    """Output organization settings."""

    structure: str = "{series}/{series} Vol.{volume}"
    filename: str = "{series} #{number} - {title}.{ext}"
    create_series_metadata: bool = True
    create_html_index: bool = True
    conflicts: OutputConflictsConfig = Field(default_factory=OutputConflictsConfig)


class AsyncIOConfig(BaseModel):
    """Async I/O performance settings."""

    buffer_size: int = Field(default=65536, ge=4096)
    max_concurrent_files: int = Field(default=50, ge=1)


class MemoryConfig(BaseModel):
    """Memory management settings."""

    max_memory_mb: int = Field(default=0, ge=0)
    profile_memory: bool = False
    gc_threshold: tuple[int, int, int] = (700, 10, 10)


class PerformanceConfig(BaseModel):
    """Performance optimization settings."""

    optimizations_enabled: bool = True
    async_io: AsyncIOConfig = Field(default_factory=AsyncIOConfig)
    memory: MemoryConfig = Field(default_factory=MemoryConfig)


class DeveloperConfig(BaseModel):
    """Developer and debugging options."""

    debug: bool = False
    verbose: bool = False
    profile_performance: bool = False
    profile_output: str = "performance_profile.json"
    strict_types: bool = True
    enable_experimental: bool = False


# =============================================================================
# MAIN CONFIGURATION
# =============================================================================


class ComicSorterConfig(BaseSettings):
    """
    Main configuration for Comic Book Sorter v3.0.0

    Supports:
    - TOML file loading
    - Environment variable overrides (COMIC_SORTER_* prefix)
    - Profile switching
    - Full type validation
    """

    general: GeneralConfig = Field(default_factory=GeneralConfig)
    scanning: ScanningConfig = Field(default_factory=ScanningConfig)
    normalization: NormalizationConfig = Field(default_factory=NormalizationConfig)
    grouping: GroupingConfig = Field(default_factory=GroupingConfig)
    metadata: MetadataConfig = Field(default_factory=MetadataConfig)
    database: DatabaseConfig = Field(default_factory=DatabaseConfig)
    duplicates: DuplicatesConfig = Field(default_factory=DuplicatesConfig)
    operations: OperationsConfig = Field(default_factory=OperationsConfig)
    batch: BatchConfig = Field(default_factory=BatchConfig)
    output: OutputConfig = Field(default_factory=OutputConfig)
    performance: PerformanceConfig = Field(default_factory=PerformanceConfig)
    dev: DeveloperConfig = Field(default_factory=DeveloperConfig)

    # Profile storage (not from config file)
    profiles: dict[str, dict[str, Any]] = Field(default={}, exclude=True)

    model_config = SettingsConfigDict(
        env_prefix="COMIC_SORTER_",
        env_nested_delimiter="__",
        case_sensitive=False,
        extra="ignore",
    )

    @classmethod
    def from_toml(cls, path: str | Path = "comic_sorter_config.toml") -> "ComicSorterConfig":
        """Load configuration from TOML file."""
        path = Path(path)
        if not path.exists():
            # Return defaults if no config file
            return cls()

        with open(path, "rb") as f:
            data = tomllib.load(f)

        # Extract profiles separately
        profiles = data.pop("profiles", {})

        # Create config from main data
        config = cls(**data)
        config.profiles = profiles

        return config

    def apply_profile(self, profile_name: str) -> None:
        """
        Apply a configuration profile.

        Args:
            profile_name: Name of profile (e.g., "speed", "quality")

        Raises:
            ValueError: If profile doesn't exist
        """
        if profile_name not in self.profiles:
            available = ", ".join(self.profiles.keys())
            raise ValueError(f"Profile '{profile_name}' not found. Available: {available}")

        profile_data = self.profiles[profile_name]

        # Apply profile settings (dot-notation)
        for key, value in profile_data.items():
            parts = key.split(".")
            obj = self

            # Navigate to parent object
            for part in parts[:-1]:
                obj = getattr(obj, part)

            # Set final value
            setattr(obj, parts[-1], value)

    @model_validator(mode="after")
    def validate_max_workers(self) -> "ComicSorterConfig":
        """Auto-detect CPU count if max_workers is 0."""
        if self.general.max_workers == 0:
            self.general.max_workers = os.cpu_count() or 4
        return self

    def to_toml(self, path: str | Path = "comic_sorter_config.toml") -> None:
        """
        Save configuration to TOML file.

        Note: Requires tomli-w package for writing.
        """
        try:
            import tomli_w
        except ImportError:
            raise ImportError("tomli-w package required for saving TOML. Install: pip install tomli-w")

        path = Path(path)
        data = self.model_dump(exclude={"profiles"}, mode="json")

        # Add profiles back
        if self.profiles:
            data["profiles"] = self.profiles

        with open(path, "wb") as f:
            tomli_w.dump(data, f)

    def __repr__(self) -> str:
        """Pretty representation."""
        return (
            f"ComicSorterConfig("
            f"mode={self.general.operation_mode.value}, "
            f"algorithm={self.grouping.algorithm.value}, "
            f"workers={self.general.max_workers})"
        )


# =============================================================================
# CONVENIENCE FUNCTIONS
# =============================================================================


def load_config(
    path: str | Path = "comic_sorter_config.toml",
    profile: Optional[str] = None,
) -> ComicSorterConfig:
    """
    Load configuration with optional profile.

    Args:
        path: Path to TOML config file
        profile: Optional profile name to apply

    Returns:
        Loaded and validated configuration

    Example:
        >>> config = load_config("config.toml", profile="speed")
        >>> print(config.grouping.algorithm)
        GroupingAlgorithm.SIMPLE
    """
    config = ComicSorterConfig.from_toml(path)

    if profile:
        config.apply_profile(profile)

    return config


def create_default_config(path: str | Path = "comic_sorter_config.toml") -> ComicSorterConfig:
    """
    Create a default configuration file.

    Args:
        path: Where to save the config file

    Returns:
        Default configuration
    """
    config = ComicSorterConfig()
    config.to_toml(path)
    return config


if __name__ == "__main__":
    # Example usage
    config = load_config()
    print(config)
    print(f"Operation mode: {config.general.operation_mode}")
    print(f"Grouping algorithm: {config.grouping.algorithm}")
    print(f"Max workers: {config.general.max_workers}")
