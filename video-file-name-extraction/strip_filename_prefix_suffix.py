#!/usr/bin/env python3
"""
Strip a prefix and suffix from all filenames in a season folder.
Accepts a season folder and two strings: removes the 1st from the start
of each filename and the 2nd from the end of each filename (stem only; extension unchanged).

Usage:
    python strip_filename_prefix_suffix.py --season-folder /path/to/season_folder --prefix [prefix] --suffix [suffix]
    python strip_filename_prefix_suffix.py --season-folder /path --prefix "x" --suffix "y" --dry-run

Description:
    Removes a specified prefix from the start and/or a specified suffix from the end 
    of all filenames in the given season folder (excluding hidden files). 
    By default only top-level files are processed; use --recursive to process all subfolders.
    Renames only if the new name is different and does not overwrite existing files.

Arguments:
    --season-folder   Path to the folder containing the files to rename
    --prefix          String to remove from the beginning of each filename (optional)
    --suffix          String to remove from the end of each filename (optional)
    --recursive, -r   If set, process files in all subfolders recursively (default: top-level only)
    --dry-run         If set, no renames are performed; only the intended result is printed

Example:
    python strip_filename_prefix_suffix.py --season-folder "/path/to/Season 01" --prefix "S01E" --suffix " 1080p"
    python strip_filename_prefix_suffix.py -s "/path/to/Season 01" -p "S01E" -u " 1080p" --recursive
    python strip_filename_prefix_suffix.py -s "/path/to/Season 01" -p "S01E" -u " 1080p" --dry-run

"""

import argparse
from pathlib import Path


def strip_prefix_suffix(season_folder, prefix_to_remove, suffix_to_remove, dry_run=False, recursive=False):
    """
    Find all files in season_folder (excluding hidden files). For each file,
    remove prefix_to_remove from the beginning of the filename and
    suffix_to_remove from the end of the filename (stem only), then rename if changed.
    If recursive is True, process files in all subfolders; otherwise only top-level files.
    If dry_run is True, no renames are performed but the result is printed.
    """
    season_path = Path(season_folder)

    if not season_path.exists() or not season_path.is_dir():
        print(f"Error: Season folder '{season_path}' does not exist or is not a directory.")
        return

    if recursive:
        files = sorted(
            p for p in season_path.rglob("*")
            if p.is_file() and not p.name.startswith(".")
        )
    else:
        files = [
            p
            for p in season_path.iterdir()
            if p.is_file() and not p.name.startswith(".")
        ]

    renamed = 0
    print(f"Prefix: {prefix_to_remove}")
    print(f"Suffix: {suffix_to_remove}")

    for file_path in files:
        # Work on the stem only (filename without extension) so suffix matches correctly
        stem = file_path.stem
        ext = file_path.suffix
        new_stem = stem
        # Remove prefix from beginning of stem
        if prefix_to_remove and new_stem.startswith(prefix_to_remove):
            new_stem = new_stem[len(prefix_to_remove) :]
        # Remove suffix from end of stem
        if suffix_to_remove and new_stem.endswith(suffix_to_remove):
            new_stem = new_stem[: -len(suffix_to_remove)]

        name = new_stem + ext
        if name == file_path.name:
            continue

        new_path = file_path.parent / name
        if new_path.exists():
            print(f"Warning: Skipping '{file_path.name}' -> '{name}' (target exists).")
            continue

        if not dry_run:
            try:
                file_path.rename(new_path)
                renamed += 1
            except Exception as e:
                print(f"Error renaming '{file_path.name}': {e}")
                continue
        else:
            renamed += 1
        rel = file_path.relative_to(season_path)
        new_rel = rel.parent / name
        print(f"  {rel}  ->  {new_rel}")

    if dry_run:
        print(f"\n[DRY RUN] Would have renamed {renamed} files.")
    else:
        print(f"\nRenamed {renamed} files.")


def main():
    parser = argparse.ArgumentParser(
        description="Remove a prefix from the start and a suffix from the end "
        "of every filename in a season folder. Use --recursive to process all subfolders."
    )
    parser.add_argument(
        "--season-folder", "-s",
        type=str,
        required=True,
        help="Path to folder containing the files to rename",
    )
    parser.add_argument(
        "--prefix", "-p",
        type=str,
        default="",
        help="Text to remove from the beginning of each filename",
    )
    parser.add_argument(
        "--suffix", "-u",
        type=str,
        default="",
        help="Text to remove from the end of each filename",
    )
    parser.add_argument(
        "--recursive", "-r",
        action="store_true",
        help="Process files in all subfolders recursively (default: top-level only)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print what would be renamed without making changes",
    )
    args = parser.parse_args()
    strip_prefix_suffix(
        args.season_folder,
        args.prefix,
        args.suffix,
        dry_run=args.dry_run,
        recursive=args.recursive,
    )


if __name__ == "__main__":
    main()
