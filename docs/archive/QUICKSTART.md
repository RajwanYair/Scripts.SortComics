# Comic Book Sorter - Quick Start Guide

## Installation

### Step 1: Install Python Dependencies

Required:
```bash
pip install pyyaml
```

Recommended for better performance:
```bash
pip install rapidfuzz
```

Or install all at once:
```bash
pip install -r requirements.txt
```

### Step 2: Verify Installation

```bash
python test_install.py
```

This will check that all dependencies are properly installed.

## First Run

### Test with Demo Mode

Before organizing your actual files, test with demo mode to see what will happen:

```bash
python comic_sorter.py --source "C:\path\to\comics" --destination "C:\path\to\organized" --demo
```

Replace the paths with your actual directories. On Windows, use backslashes or quotes around paths with spaces.

### Review the Output

The demo mode will show you:
- How many files were found
- How they will be grouped
- Where each file will be moved
- What the new directory structure will look like

### Execute the Operation

If you're happy with the preview, run without `--demo`:

```bash
python comic_sorter.py --source "C:\path\to\comics" --destination "C:\path\to\organized"
```

## Common Scenarios

### Scenario 1: I have a messy comic collection

```bash
# Preview how files will be organized
python comic_sorter.py --source "C:\Downloads\Comics" --destination "C:\Comics\Organized" --demo --verbose

# If happy with preview, execute
python comic_sorter.py --source "C:\Downloads\Comics" --destination "C:\Comics\Organized"
```

### Scenario 2: I want to keep originals (copy instead of move)

```bash
python comic_sorter.py --source "C:\Comics" --destination "C:\Comics\Organized" --mode copy
```

### Scenario 3: I have many files with similar names

Use word-based grouping with a lower threshold:

```bash
python comic_sorter.py --source "C:\Comics" --destination "C:\Comics\Organized" --grouping-method word_based --threshold 75
```

### Scenario 4: I want to find and remove duplicates

```bash
# First, detect duplicates
python comic_sorter.py --source "C:\Comics" --destination "C:\Comics\Organized" --dedupe --demo

# Check duplicates.log in the destination directory
# Then organize without duplicates
python comic_sorter.py --source "C:\Comics" --destination "C:\Comics\Organized"
```

## Using Configuration File

### Step 1: Edit comic_sorter_config.yaml

Open `comic_sorter_config.yaml` and adjust settings:

```yaml
operation:
  mode: move                    # Change to 'copy' if you want to keep originals
  threshold: 85                 # Adjust similarity threshold
  grouping_method: word_based   # Most accurate method

advanced:
  skip_singletons: true         # Don't create folders for single files
  prune_empty_dirs: true        # Clean up empty folders
```

### Step 2: Run with config

```bash
python comic_sorter.py --source "C:\Comics" --destination "C:\Comics\Organized" --config comic_sorter_config.yaml
```

## Tips

1. **Always backup**: Make sure you have backups before running bulk operations
2. **Test with demo**: Use `--demo` first to preview changes
3. **Start small**: Test with a small subset of files before processing your entire collection
4. **Check logs**: Review the log files in the destination directory if something seems wrong
5. **Adjust threshold**: If files aren't grouping well, try lowering the threshold (e.g., 75 instead of 85)

## Troubleshooting

### No files found
- Check that your source path is correct
- Verify that files have supported extensions (.cbz, .cbr, .pdf, etc.)
- Use `--verbose` to see what's happening

### Files not grouping correctly
- Try `--grouping-method word_based` for better grouping
- Lower the `--threshold` to be more permissive (e.g., 75)
- Check filenames are reasonably structured

### Permission errors
- Make sure you have write permissions in the destination directory
- On Windows, run as Administrator if needed
- Check that files aren't open in another program

### Missing dependencies
```bash
# Install required packages
pip install pyyaml

# Install optional but recommended packages
pip install rapidfuzz
```

## Next Steps

Once you're comfortable with basic usage:

1. Explore different grouping methods
2. Customize the configuration file for your needs
3. Set up duplicate detection
4. Enable advanced features like metadata extraction

## Getting Help

Run the help command to see all available options:

```bash
python comic_sorter.py --help
```

Check the full README.md for detailed documentation and examples.
