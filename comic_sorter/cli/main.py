"""
CLI main entry point for Comic Book Sorter v3.0.0.
"""

import argparse
import asyncio
import logging
import sys
from pathlib import Path


def setup_logging(verbose: bool = False):
    """Configure logging."""
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(levelname)s - %(message)s',
        datefmt='%H:%M:%S'
    )


def main() -> None:
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        prog="comic-sorter",
        description="Comic Book Sorter v3.0.0 - Modern comic organizer with AI/ML",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Organize comics with ML grouping
  comic-sorter organize /comics /organized --algorithm ml_based
  
  # Find perceptual duplicates
  comic-sorter find-duplicates /comics --method perceptual --algorithm phash
  
  # Detect series automatically
  comic-sorter detect-series /comics --method ml
  
  # Extract covers
  comic-sorter extract-covers /comics --output /covers
  
  # Use a specific profile
  comic-sorter organize /comics /organized --profile speed
        """
    )
    
    parser.add_argument(
        "--version",
        action="version",
        version="Comic Book Sorter v3.0.0"
    )
    
    parser.add_argument(
        "--config",
        type=str,
        help="Path to TOML config file"
    )
    
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Enable verbose output"
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Commands")
    
    # Organize command
    organize_parser = subparsers.add_parser("organize", help="Organize comic files")
    organize_parser.add_argument("source", type=Path, help="Source directory")
    organize_parser.add_argument("dest", type=Path, help="Destination directory")
    organize_parser.add_argument(
        "--algorithm",
        choices=["simple", "union_find", "word_based", "ml_based"],
        default="word_based",
        help="Grouping algorithm"
    )
    organize_parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview without making changes"
    )
    organize_parser.add_argument(
        "--profile",
        choices=["speed", "quality", "conservative", "minimal"],
        help="Configuration profile"
    )
    
    # Find duplicates command
    dupes_parser = subparsers.add_parser("find-duplicates", help="Find duplicate files")
    dupes_parser.add_argument("directory", type=Path, help="Directory to scan")
    dupes_parser.add_argument(
        "--method",
        choices=["content", "perceptual"],
        default="perceptual",
        help="Detection method"
    )
    dupes_parser.add_argument(
        "--algorithm",
        choices=["dhash", "phash", "ahash", "whash"],
        default="phash",
        help="Hash algorithm (perceptual only)"
    )
    dupes_parser.add_argument(
        "--threshold",
        type=int,
        default=10,
        help="Hamming distance threshold (0-64, perceptual only)"
    )
    
    # Detect series command
    series_parser = subparsers.add_parser("detect-series", help="Detect comic series")
    series_parser.add_argument("directory", type=Path, help="Directory to scan")
    series_parser.add_argument(
        "--method",
        choices=["ml", "rules"],
        default="ml",
        help="Detection method"
    )
    series_parser.add_argument(
        "--model",
        default="all-MiniLM-L6-v2",
        help="Sentence transformer model (ML only)"
    )
    series_parser.add_argument(
        "--threshold",
        type=float,
        default=0.5,
        help="Distance threshold (ML only)"
    )
    series_parser.add_argument(
        "--min-size",
        type=int,
        default=2,
        help="Minimum files per series"
    )
    
    # Extract covers command
    covers_parser = subparsers.add_parser("extract-covers", help="Extract cover images")
    covers_parser.add_argument("directory", type=Path, help="Directory to scan")
    covers_parser.add_argument(
        "--output",
        type=Path,
        required=True,
        help="Output directory for covers"
    )
    covers_parser.add_argument(
        "--format",
        choices=["webp", "jpeg", "png"],
        default="webp",
        help="Output format"
    )
    covers_parser.add_argument(
        "--size",
        type=int,
        nargs=2,
        default=[300, 450],
        metavar=("WIDTH", "HEIGHT"),
        help="Thumbnail size"
    )
    
    args = parser.parse_args()
    
    setup_logging(args.verbose)
    
    if not args.command:
        parser.print_help()
        sys.exit(0)
    
    # Execute command
    try:
        if args.command == "organize":
            from comic_sorter.operations import organize
            
            print(f"🚀 Organizing comics...")
            print(f"   Source: {args.source}")
            print(f"   Destination: {args.dest}")
            print(f"   Algorithm: {args.algorithm}")
            if args.dry_run:
                print("   Mode: DRY RUN (preview only)")
            
            stats = organize(
                args.source,
                args.dest,
                algorithm=args.algorithm,
                dry_run=args.dry_run,
                profile=args.profile,
                config_file=args.config
            )
            
            print(f"\n✅ Complete!")
            print(f"   Files processed: {stats['files_processed']}")
            print(f"   Groups created: {stats['groups_created']}")
            
        elif args.command == "find-duplicates":
            from comic_sorter.operations import find_duplicates
            
            print(f"🔍 Finding duplicates...")
            print(f"   Directory: {args.directory}")
            print(f"   Method: {args.method}")
            if args.method == "perceptual":
                print(f"   Algorithm: {args.algorithm}")
                print(f"   Threshold: {args.threshold}")
            
            duplicates = find_duplicates(
                args.directory,
                method=args.method,
                algorithm=args.algorithm,
                threshold=args.threshold
            )
            
            if duplicates:
                print(f"\n⚠️  Found {len(duplicates)} duplicate groups:")
                for i, group in enumerate(duplicates, 1):
                    print(f"\n   Group {i} (similarity: {group.similarity:.2%}):")
                    print(f"      Keep: {group.representative.name}")
                    print(f"      Remove ({len(group.duplicates)} files):")
                    for dup in group.duplicates[:3]:  # Show first 3
                        print(f"         - {dup.name}")
                    if len(group.duplicates) > 3:
                        print(f"         ... and {len(group.duplicates) - 3} more")
            else:
                print(f"\n✅ No duplicates found!")
        
        elif args.command == "detect-series":
            from comic_sorter.operations import detect_series_async
            
            print(f"🔬 Detecting series...")
            print(f"   Directory: {args.directory}")
            print(f"   Method: {args.method}")
            if args.method == "ml":
                print(f"   Model: {args.model}")
                print(f"   Threshold: {args.threshold}")
            
            series = asyncio.run(detect_series_async(
                args.directory,
                method=args.method,
                model_name=args.model,
                distance_threshold=args.threshold,
                min_cluster_size=args.min_size
            ))
            
            if series:
                print(f"\n📚 Detected {len(series)} series:")
                for s in series:
                    print(f"\n   {s.series_name} ({len(s.files)} files, confidence: {s.confidence:.2%})")
                    for file in s.files[:3]:  # Show first 3
                        print(f"      - {file.name}")
                    if len(s.files) > 3:
                        print(f"      ... and {len(s.files) - 3} more")
            else:
                print(f"\n✅ No series detected!")
        
        elif args.command == "extract-covers":
            from comic_sorter.extractors import extract_covers_batch
            
            print(f"🖼️  Extracting covers...")
            print(f"   Directory: {args.directory}")
            print(f"   Output: {args.output}")
            print(f"   Format: {args.format}")
            
            # Find comic files
            comic_extensions = {'.cbz', '.cbr', '.cb7', '.pdf', '.epub'}
            files = [
                f for f in args.directory.rglob('*')
                if f.is_file() and f.suffix.lower() in comic_extensions
            ]
            
            if not files:
                print(f"\n❌ No comic files found!")
                sys.exit(1)
            
            print(f"   Found {len(files)} comic files")
            
            results = asyncio.run(extract_covers_batch(
                files,
                args.output
            ))
            
            success = sum(1 for r in results if r['cover_extracted'])
            failed = len(results) - success
            
            print(f"\n✅ Extracted {success} covers")
            if failed:
                print(f"⚠️  Failed: {failed}")
    
    except KeyboardInterrupt:
        print("\n\n❌ Cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Error: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
