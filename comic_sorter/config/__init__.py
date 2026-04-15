"""
Configuration module for Comic Book Sorter.

Exports configuration classes and loading utilities.
"""

from comic_sorter.config.models import (
    # Main config
    ComicSorterConfig,
    load_config,
    create_default_config,
    
    # Enums
    OperationMode,
    LogLevel,
    GroupingAlgorithm,
    CaseNormalization,
    HashAlgorithm,
    PerceptualHashAlgorithm,
    ConflictStrategy,
    DatabaseType,
    
    # Config sections
    GeneralConfig,
    ScanningConfig,
    NormalizationConfig,
    GroupingConfig,
    MetadataConfig,
    DatabaseConfig,
    DuplicatesConfig,
    OperationsConfig,
    BatchConfig,
    OutputConfig,
    PerformanceConfig,
    DeveloperConfig,
)

# For backward compatibility with old code
Config = ComicSorterConfig

__all__ = [
    "ComicSorterConfig",
    "Config",
    "load_config",
    "create_default_config",
    "OperationMode",
    "LogLevel",
    "GroupingAlgorithm",
    "CaseNormalization",
    "HashAlgorithm",
    "PerceptualHashAlgorithm",
    "ConflictStrategy",
    "DatabaseType",
    "GeneralConfig",
    "ScanningConfig",
    "NormalizationConfig",
    "GroupingConfig",
    "MetadataConfig",
    "DatabaseConfig",
    "DuplicatesConfig",
    "OperationsConfig",
    "BatchConfig",
    "OutputConfig",
    "PerformanceConfig",
    "DeveloperConfig",
]
