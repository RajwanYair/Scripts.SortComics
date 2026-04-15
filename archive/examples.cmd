@echo off
REM Comic Book Sorter - Windows Example Scripts
REM ============================================

echo Comic Book Sorter - Example Usage
echo.

REM Example 1: Basic demo mode
echo Example 1: Preview organization (demo mode)
echo Command: python comic_sorter.py --source "C:\Comics\Unsorted" --destination "C:\Comics\Organized" --demo
echo.

REM Example 2: Actually move files
echo Example 2: Move and organize files
echo Command: python comic_sorter.py --source "C:\Comics\Unsorted" --destination "C:\Comics\Organized"
echo.

REM Example 3: Copy mode with configuration
echo Example 3: Copy files using config file
echo Command: python comic_sorter.py --source "C:\Comics\Unsorted" --destination "C:\Comics\Organized" --mode copy --config comic_sorter_config.yaml
echo.

REM Example 4: Verbose mode with duplicate detection
echo Example 4: Verbose output with duplicate detection
echo Command: python comic_sorter.py --source "C:\Comics\Unsorted" --destination "C:\Comics\Organized" --verbose --dedupe
echo.

REM Example 5: Word-based grouping with high threshold
echo Example 5: Word-based grouping, strict matching
echo Command: python comic_sorter.py --source "C:\Comics\Unsorted" --destination "C:\Comics\Organized" --grouping-method word_based --threshold 90
echo.

echo To run any example, copy the command after "Command:" and modify the paths as needed.
echo.
pause
