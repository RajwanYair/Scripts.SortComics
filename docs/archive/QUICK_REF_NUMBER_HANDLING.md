# Quick Reference: Number Handling

## Default Behavior (move_numbers_to_end: true)

### Files
- Leading numbers → moved to end and padded
- `5 Batman.cbz` → `batman_0005.cbz`
- `Spider-Man Vol 2 #15.cbr` → `spider_man_vol_0002_0015.cbr`

### Directories
- Leading numbers → moved to end and padded
- `5_batman/` → `batman_0005/`
- Pure numbers → prefixed with 'Series_'
- `123/` → `Series_0123/`

## Configuration

Edit `comic_sorter_config.yaml`:

```yaml
normalization:
  move_numbers_to_end: true   # Move numbers to end (default)
  # OR
  move_numbers_to_end: false  # Keep numbers in place
```

## Examples

```bash
# Organize comics (numbers moved to end)
python comic_sorter.py --source /comics --destination /sorted

# Files will be organized like:
# /sorted/
#   ├── batman_0005/
#   │   ├── batman_0001.cbz
#   │   ├── batman_0002.cbz
#   │   └── batman_0005.cbz
#   ├── spider_man_vol_0002_0015/
#   │   └── spider_man_vol_0002_0015.cbr
#   └── x_men_0010/
#       └── x_men_0010.cbz
```

## Empty Directories

Empty directories are automatically cleaned up if:
- Directory was created but no files were moved
- All files in a group failed to process

## Pure Numeric Names

If a directory would be named only with numbers (e.g., "123"), it's automatically prefixed:
- `123` → `Series_0123`

This ensures directories are always searchable and identifiable.
