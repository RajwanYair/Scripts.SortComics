#!/usr/bin/env python3
"""
Performance Profiling Script for Comic Book Sorter
===================================================

Profiles comic_sorter.py to identify performance bottlenecks using cProfile.

Usage:
    python profile_performance.py [--files N] [--output profile.stats]

Options:
    --files N       Number of test files to create (default: 1000)
    --output FILE   Output file for profiling statistics (default: profile.stats)

Outputs:
    1. profile.stats - Binary profiling data
    2. profile_report.txt - Human-readable analysis
    3. performance_metrics.json - JSON metrics for tracking
"""

import cProfile
import pstats
import io
import tempfile
import shutil
import json
import time
from pathlib import Path
import sys
import os
from typing import Dict, Any

# Add parent directory to path
parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, parent_dir)

from comic_sorter import (
    Config, FileScanner, Normalizer, FileGrouper,
    DuplicateDetector, MetadataExtractor, SmartSeriesDetector,
    SystemUtils
)


class PerformanceProfiler:
    """Profile comic sorter operations and identify bottlenecks."""
    
    def __init__(self, num_files: int = 1000, output_dir: Path = None):
        """Initialize profiler with test parameters.
        
        Args:
            num_files: Number of test files to create
            output_dir: Directory for output files (default: temp)
        """
        self.num_files = num_files
        self.output_dir = output_dir or Path(tempfile.mkdtemp())
        self.test_dir = Path(tempfile.mkdtemp())
        self.dest_dir = Path(tempfile.mkdtemp())
        self.config = Config()
        self.metrics: Dict[str, Any] = {}
        
    def setup_test_files(self) -> None:
        """Create test files with various naming patterns."""
        print(f"Creating {self.num_files} test files...")
        
        patterns = [
            "Batman_{:04d}.cbz",
            "Superman_v{:02d}_#_{:03d}.cbr",
            "Wonder_Woman_{:04d}_of_100.pdf",
            "The_Flash_Volume_{:02d}_Issue_{:03d}.cbz",
            "Green_Lantern_(2020)_#{:03d}.cbz",
            "Justice_League_{:04d}_(Digital).cbr",
            "Aquaman_Annual_{:04d}.cbz",
            "Teen_Titans_{:04d}_[Variant].cbr"
        ]
        
        for i in range(self.num_files):
            pattern = patterns[i % len(patterns)]
            filename = pattern.format(i // len(patterns) + 1, i % 100)
            file_path = self.test_dir / filename
            
            # Create file with some content
            file_path.write_bytes(b"PK" + b"\x00" * 100)  # Minimal ZIP header
            
        print(f"✓ Created {self.num_files} test files in {self.test_dir}")
    
    def cleanup(self) -> None:
        """Remove temporary directories."""
        shutil.rmtree(self.test_dir, ignore_errors=True)
        shutil.rmtree(self.dest_dir, ignore_errors=True)
    
    def profile_file_scanning(self) -> None:
        """Profile file scanning performance."""
        print("\n[1/5] Profiling file scanning...")
        
        scanner = FileScanner(self.config)
        
        start = time.time()
        files = scanner.scan(self.test_dir)
        duration = time.time() - start
        
        self.metrics['file_scanning'] = {
            'duration': duration,
            'files_found': len(files),
            'files_per_second': len(files) / duration if duration > 0 else 0
        }
        
        print(f"  ✓ Scanned {len(files)} files in {duration:.3f}s ({self.metrics['file_scanning']['files_per_second']:.1f} files/s)")
    
    def profile_normalization(self) -> None:
        """Profile filename normalization performance."""
        print("\n[2/5] Profiling normalization...")
        
        normalizer = Normalizer(self.config)
        scanner = FileScanner(self.config)
        files = scanner.scan(self.test_dir)
        
        filenames = [f.name for f in files]
        
        # Profile normalization with caching
        start = time.time()
        normalized = [normalizer.normalize_filename(name) for name in filenames]
        duration = time.time() - start
        
        # Profile again to measure cache hit performance
        start_cached = time.time()
        normalized_cached = [normalizer.normalize_filename(name) for name in filenames]
        duration_cached = time.time() - start_cached
        
        cache_speedup = duration / duration_cached if duration_cached > 0 else 0
        
        self.metrics['normalization'] = {
            'duration': duration,
            'duration_cached': duration_cached,
            'cache_speedup': cache_speedup,
            'files_per_second': len(filenames) / duration if duration > 0 else 0,
            'cached_files_per_second': len(filenames) / duration_cached if duration_cached > 0 else 0
        }
        
        print(f"  ✓ Normalized {len(filenames)} filenames in {duration:.3f}s ({self.metrics['normalization']['files_per_second']:.1f} files/s)")
        print(f"  ✓ Cached normalization: {duration_cached:.3f}s ({cache_speedup:.1f}x speedup)")
    
    def profile_grouping(self) -> None:
        """Profile file grouping algorithms."""
        print("\n[3/5] Profiling grouping algorithms...")
        
        normalizer = Normalizer(self.config)
        scanner = FileScanner(self.config)
        files = scanner.scan(self.test_dir)
        
        grouper = FileGrouper(self.config, normalizer)
        
        methods = ['simple', 'union_find', 'word_based']
        
        for method in methods:
            start = time.time()
            groups = grouper.group_files([str(f) for f in files], method=method)
            duration = time.time() - start
            
            self.metrics[f'grouping_{method}'] = {
                'duration': duration,
                'groups_created': len(groups),
                'files_per_second': len(files) / duration if duration > 0 else 0
            }
            
            print(f"  ✓ {method}: {duration:.3f}s → {len(groups)} groups ({self.metrics[f'grouping_{method}']['files_per_second']:.1f} files/s)")
    
    def profile_duplicate_detection(self) -> None:
        """Profile duplicate file detection."""
        print("\n[4/5] Profiling duplicate detection...")
        
        scanner = FileScanner(self.config)
        files = scanner.scan(self.test_dir)
        
        detector = DuplicateDetector(self.config)
        
        # Profile size grouping
        start = time.time()
        size_groups = detector.group_by_size([str(f) for f in files])
        duration_size = time.time() - start
        
        self.metrics['duplicate_detection'] = {
            'duration_size_grouping': duration_size,
            'size_groups': len(size_groups),
            'files_per_second': len(files) / duration_size if duration_size > 0 else 0
        }
        
        print(f"  ✓ Size grouping: {duration_size:.3f}s → {len(size_groups)} groups ({self.metrics['duplicate_detection']['files_per_second']:.1f} files/s)")
    
    def profile_metadata_extraction(self) -> None:
        """Profile metadata extraction."""
        print("\n[5/5] Profiling metadata extraction...")
        
        extractor = MetadataExtractor(self.config)
        scanner = FileScanner(self.config)
        files = scanner.scan(self.test_dir)
        
        # Sample first 100 files for metadata extraction
        sample_files = files[:min(100, len(files))]
        
        start = time.time()
        metadata_list = [extractor.extract_from_file(f) for f in sample_files]
        duration = time.time() - start
        
        self.metrics['metadata_extraction'] = {
            'duration': duration,
            'files_processed': len(sample_files),
            'files_per_second': len(sample_files) / duration if duration > 0 else 0
        }
        
        print(f"  ✓ Extracted metadata from {len(sample_files)} files in {duration:.3f}s ({self.metrics['metadata_extraction']['files_per_second']:.1f} files/s)")
    
    def run_profiling(self, output_file: str = 'profile.stats') -> None:
        """Run complete profiling suite with cProfile."""
        print("="*70)
        print("Comic Book Sorter - Performance Profiling")
        print("="*70)
        
        resources = SystemUtils.get_system_resources()
        print(f"\nSystem Resources:")
        print(f"  CPUs: {resources['cpu_count']}")
        print(f"  Memory: {resources['memory_available_gb']:.1f}GB available")
        print(f"  Optimal Workers: {resources['optimal_workers']}")
        
        self.setup_test_files()
        
        # Create profiler
        profiler = cProfile.Profile()
        
        # Run profiling
        profiler.enable()
        
        try:
            self.profile_file_scanning()
            self.profile_normalization()
            self.profile_grouping()
            self.profile_duplicate_detection()
            self.profile_metadata_extraction()
        finally:
            profiler.disable()
        
        # Save profiling statistics
        output_path = self.output_dir / output_file
        profiler.dump_stats(str(output_path))
        print(f"\n✓ Profiling data saved to: {output_path}")
        
        # Generate human-readable report
        self.generate_report(profiler)
        
        # Save metrics as JSON
        self.save_metrics()
        
        self.cleanup()
    
    def generate_report(self, profiler: cProfile.Profile) -> None:
        """Generate human-readable profiling report."""
        report_path = self.output_dir / 'profile_report.txt'
        
        # Create string buffer for stats
        s = io.StringIO()
        ps = pstats.Stats(profiler, stream=s)
        
        # Sort by cumulative time and print top 50 functions
        ps.sort_stats('cumulative')
        ps.print_stats(50)
        
        # Also sort by time per call
        s.write("\n\n" + "="*70 + "\n")
        s.write("TOP FUNCTIONS BY TIME PER CALL\n")
        s.write("="*70 + "\n\n")
        ps.sort_stats('time')
        ps.print_stats(30)
        
        # Write report
        report_content = s.getvalue()
        report_path.write_text(report_content)
        
        print(f"✓ Detailed report saved to: {report_path}")
        
        # Print top hotspots
        print("\n" + "="*70)
        print("TOP 10 HOTSPOTS (by cumulative time)")
        print("="*70)
        
        ps = pstats.Stats(profiler)
        ps.sort_stats('cumulative')
        
        # Extract top 10
        s2 = io.StringIO()
        ps.stream = s2
        ps.print_stats(10)
        lines = s2.getvalue().splitlines()
        
        for line in lines[5:15]:  # Skip header lines
            if line.strip():
                print(line)
    
    def save_metrics(self) -> None:
        """Save performance metrics as JSON."""
        metrics_path = self.output_dir / 'performance_metrics.json'
        
        # Add summary
        total_duration = sum(
            m.get('duration', 0) for m in self.metrics.values()
            if isinstance(m, dict) and 'duration' in m
        )
        
        summary = {
            'test_configuration': {
                'num_files': self.num_files,
                'test_dir': str(self.test_dir),
                'timestamp': time.strftime('%Y-%m-%d %H:%M:%S')
            },
            'summary': {
                'total_duration': total_duration,
                'files_processed': self.num_files,
                'overall_throughput': self.num_files / total_duration if total_duration > 0 else 0
            },
            'metrics': self.metrics
        }
        
        metrics_path.write_text(json.dumps(summary, indent=2))
        print(f"✓ Metrics saved to: {metrics_path}")
        
        # Print summary
        print("\n" + "="*70)
        print("PERFORMANCE SUMMARY")
        print("="*70)
        print(f"Total Files: {self.num_files}")
        print(f"Total Time: {total_duration:.2f}s")
        print(f"Overall Throughput: {summary['summary']['overall_throughput']:.1f} files/s")
        print("="*70)


def main():
    """Main entry point for profiling script."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Profile Comic Book Sorter performance')
    parser.add_argument('--files', type=int, default=1000,
                        help='Number of test files to create (default: 1000)')
    parser.add_argument('--output', type=str, default='profile.stats',
                        help='Output file for profiling statistics')
    parser.add_argument('--output-dir', type=Path, default=None,
                        help='Directory for all output files')
    
    args = parser.parse_args()
    
    # Use specified output dir or current directory
    output_dir = args.output_dir or Path.cwd()
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Run profiling
    profiler = PerformanceProfiler(num_files=args.files, output_dir=output_dir)
    
    try:
        profiler.run_profiling(output_file=args.output)
    except KeyboardInterrupt:
        print("\n\nProfiling interrupted by user")
        profiler.cleanup()
        return 1
    except Exception as e:
        print(f"\n\nError during profiling: {e}")
        import traceback
        traceback.print_exc()
        profiler.cleanup()
        return 1
    
    return 0


if __name__ == '__main__':
    sys.exit(main())
