"""
Entry point for running comic_sorter as a module.

Usage:
    python -m comic_sorter --help
    python -m comic_sorter organize /comics /organized
    python -m comic_sorter find-duplicates /comics
"""

from comic_sorter.cli.main import main

if __name__ == "__main__":
    main()
