#!/usr/bin/env python3
"""
Rename files in a season folder to match episode names from a file.
Reads episode names (one per line), lists files in the season folder,
and if the counts match, renames each file to the corresponding episode name
(preserving the original file extension).

Usage:
    python rename_episodes.py --episode-names episode_names.txt --season-folder /path/to/season_folder
    python rename_episodes.py -e episode_names.txt -s /path/to/season_folder --dry-run

Description:
    Rename video files in the specified season folder to match episode names listed
    in the provided episode names file (one per line). File extensions are preserved.

Arguments:
    --episode-names   Path to the file containing episode names (one per line)
    --season-folder   Path to the season folder containing files to rename
    --dry-run         If set, no renames are performed; only the intended result is printed

Example:
    python rename_episodes.py --episode-names batman-the-animated-series.txt --season-folder "/path/to/Batman The Animated Series (1992-1995)/Season 02"
    python rename_episodes.py -e batman-the-animated-series.txt -s "/path/to/Season 02" --dry-run
"""

import argparse
import re
from pathlib import Path


def natural_sort_key(path):
    """Sort key for natural ordering (e.g., 1, 2, 10 instead of 1, 10, 2)."""
    parts = re.split(r"(\d+)", path.name)
    return [int(part) if part.isdigit() else part.lower() for part in parts]


def rename_episodes(episode_names_file, season_folder, dry_run=False):
    """
    Read episode names, list files in season folder. If counts match,
    rename each file to the corresponding episode name (keeping extension).
    If dry_run is True, no renames are performed but the result is printed.
    """
    episode_path = Path(episode_names_file)
    season_path = Path(season_folder)

    if not episode_path.exists() or not episode_path.is_file():
        print(f"Error: Episode names file '{episode_path}' does not exist or is not a file.")
        return

    if not season_path.exists() or not season_path.is_dir():
        print(f"Error: Season folder '{season_path}' does not exist or is not a directory.")
        return

    # Read episode names (one per line, skip empty)
    with open(episode_path, "r", encoding="utf-8") as f:
        episode_names = [line.strip() for line in f if line.strip()]

    # List files only (no directories, no hidden files like .DS_Store), sorted naturally
    files = sorted(
        [
            p
            for p in season_path.iterdir()
            if p.is_file() and not p.name.startswith(".")
        ],
        key=natural_sort_key,
    )

    if len(episode_names) != len(files):
        print(
            f"Mismatch: {len(episode_names)} episode names vs {len(files)} files in folder."
        )
        print("No renames performed.")
        return

    # Rename each file to the corresponding episode name (preserve extension)
    for episode_name, file_path in zip(episode_names, files):
        new_name = episode_name + file_path.suffix
        new_path = file_path.parent / new_name

        if new_path == file_path:
            continue
        if new_path.exists():
            print(f"Warning: Skipping '{file_path.name}' -> '{new_name}' (target exists).")
            continue

        if not dry_run:
            try:
                file_path.rename(new_path)
            except Exception as e:
                print(f"Error renaming '{file_path.name}': {e}")
                continue
        print(f"  {file_path.name}  ->  {new_name}")

    if dry_run:
        print(f"\n[DRY RUN] Would have renamed {len(episode_names)} files.")
    else:
        print(f"\nRenamed {len(episode_names)} files.")


def main():
    parser = argparse.ArgumentParser(
        description="Rename files in a season folder to episode names. "
        "Episode names file has one name per line. "
        "Renames only if the number of names equals the number of files."
    )
    parser.add_argument(
        "--episode-names", "-e",
        type=str,
        required=True,
        help="Path to file with episode names (one per line)",
    )
    parser.add_argument(
        "--season-folder", "-s",
        type=str,
        required=True,
        help="Path to folder containing the episode files to rename",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print what would be renamed without making changes",
    )
    args = parser.parse_args()
    rename_episodes(args.episode_names, args.season_folder, dry_run=args.dry_run)


if __name__ == "__main__":
    main()
