#!/usr/bin/env python3
"""
Capitalize the names of all files and folders (non-recursive) in a given folder.
Each name is converted to title case (first letter of each word capitalized).
Contents of subfolders are not changed. Hidden files/folders (starting with a dot)
are skipped.

Usage:
    python capitalize_names.py --folder /path/to/folder
    python capitalize_names.py --folder /path/to/folder --dry-run

Description:
    For each top-level file and folder in the specified folder (excluding hidden ones),
    renames it so that the name is in title case. Only operates on the given folder:
    does not rename contents within subfolders. Handles case-insensitive filesystems
    with a two-step rename if only the case changes.

Arguments:
    --folder    Path to the folder whose immediate contents should be renamed.
    --dry-run   If set, no renames are performed; only the intended result is printed.

Example:
    python capitalize_names.py --folder "/path/to/Season 01"
    python capitalize_names.py --folder "/path/to/Season 01" --dry-run

"""

import argparse
from pathlib import Path

TEMP_SUFFIX = "._cap_tmp"


def capitalize_names(folder_path, dry_run=False):
    """
    Rename only the top-level files and folders in folder_path (excluding hidden).
    Does not recurse into subfolders. Rename each to a title-cased name. On
    case-insensitive filesystems, uses a two-step rename when only the case
    changes. If dry_run is True, no renames are performed but the result is printed.
    """
    root = Path(folder_path)

    if not root.exists() or not root.is_dir():
        print(f"Error: Folder '{root}' does not exist or is not a directory.")
        return

    items = [
        p
        for p in root.iterdir()
        if not p.name.startswith(".")
    ]

    renamed = 0
    for path in sorted(items, key=lambda p: p.name):
        name = path.name
        new_name = name.title()
        if new_name == name:
            continue

        new_path = path.parent / new_name

        # Case-only change on a case-insensitive FS: rename via temp name
        if name.lower() == new_name.lower():
            if not dry_run:
                temp_path = path.parent / (name + TEMP_SUFFIX)
                try:
                    path.rename(temp_path)
                    temp_path.rename(new_path)
                    renamed += 1
                except Exception as e:
                    print(f"Error renaming '{name}': {e}")
                    continue
            else:
                renamed += 1
            print(f"  {name}  ->  {new_name}")
        else:
            if new_path.exists():
                print(f"Warning: Skipping '{name}' -> '{new_name}' (target exists).")
                continue
            if not dry_run:
                try:
                    path.rename(new_path)
                    renamed += 1
                except Exception as e:
                    print(f"Error renaming '{name}': {e}")
                    continue
            else:
                renamed += 1
            print(f"  {name}  ->  {new_name}")

    if dry_run:
        print(f"\n[DRY RUN] Would have renamed {renamed} items.")
    else:
        print(f"\nRenamed {renamed} items.")


def main():
    parser = argparse.ArgumentParser(
        description="Capitalize the names of top-level files and folders in a folder (title case). "
        "Does not recurse into subfolders.",
    )
    parser.add_argument(
        "--folder",
        type=str,
        help="Path to the folder containing items to rename",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print what would be renamed without making changes",
    )
    args = parser.parse_args()
    capitalize_names(args.folder, dry_run=args.dry_run)


if __name__ == "__main__":
    main()
