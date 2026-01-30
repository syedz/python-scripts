#!/usr/bin/env python3
"""
Script to extract file names from a folder recursively.
For .mp4 and .mkv files, extracts the title (filename without extension).
Outputs all file names to a .txt file.

Usage:
    python extract_file_names_for_movies.py /path/to/folder -o output.txt
    python extract_file_names_for_movies.py /path/to/folder -o output.txt --sort date_modified --limit 10
    python extract_file_names_for_movies.py /path/to/folder -o output.txt --dry-run

Arguments:
    folder       Path to the folder to traverse
    -o, --output Path to the output .txt file (default: file_names.txt)
    --sort       Sort by: alpha, date_created, date_modified, size (default: alpha)
    --order      Sort direction: asc (ascending) or desc (descending) (default: asc)
    --limit, -n  If set, only extract the first N files (after sorting)
    --dry-run    If set, no file is written; only the intended result is printed

"""

import os
import argparse
import stat
from pathlib import Path

SORT_CHOICES = ("alpha", "date_created", "date_modified", "size")
ORDER_CHOICES = ("asc", "desc")


def _sort_key_alpha(path):
    return path.name.lower()


def _sort_key_date_created(path):
    try:
        st = path.stat()
        return getattr(st, "st_birthtime", st.st_ctime)
    except OSError:
        return 0.0


def _sort_key_date_modified(path):
    try:
        return path.stat().st_mtime
    except OSError:
        return 0.0


def _sort_key_size(path):
    try:
        return path.stat().st_size
    except OSError:
        return 0


def extract_file_names(folder_path, output_file, dry_run=False, sort_by="alpha", order="asc", limit=None):
    """
    Recursively traverse a folder and extract file names.
    For .mp4 and .mkv files, extract the title (filename without extension).
    Optionally sort by alpha, date_created, date_modified, or size; order asc or desc; limit to top N files.
    If dry_run is True, no file is written but the result is printed.

    Args:
        folder_path: Path to the folder to traverse
        output_file: Path to the output .txt file
        dry_run: If True, only print what would be written
        sort_by: One of 'alpha', 'date_created', 'date_modified', 'size'
        order: 'asc' (ascending) or 'desc' (descending)
        limit: If set, only include the first N files (after sorting)
    """
    folder_path = Path(folder_path)
    output_file = Path(output_file)

    if not folder_path.exists():
        print(f"Error: Folder '{folder_path}' does not exist.")
        return

    if not folder_path.is_dir():
        print(f"Error: '{folder_path}' is not a directory.")
        return

    file_names = []
    video_paths = []  # Path objects for .mp4/.mkv so we can sort and limit

    # Recursively walk through all directories
    for root, dirs, files in os.walk(folder_path):
        for file in files:
            file_path = Path(root) / file
            relative_path = file_path.relative_to(folder_path)

            file_names.append(str(relative_path))

            if file.lower().endswith((".mp4", ".mkv")):
                video_paths.append(file_path)

    # Sort video paths
    if sort_by == "alpha":
        video_paths.sort(key=_sort_key_alpha)
    elif sort_by == "date_created":
        video_paths.sort(key=_sort_key_date_created)
    elif sort_by == "date_modified":
        video_paths.sort(key=_sort_key_date_modified)
    elif sort_by == "size":
        video_paths.sort(key=_sort_key_size)

    if order == "desc":
        video_paths.reverse()

    # Apply limit
    if limit is not None:
        video_paths = video_paths[: limit]

    video_titles = [p.stem for p in video_paths]

    if dry_run:
        print(f"[DRY RUN] Would write {len(video_titles)} titles to: {output_file}")
        if video_titles:
            for title in video_titles:
                print(f"  {title}")
    else:
        with open(output_file, "w", encoding="utf-8") as f:
            for title in video_titles:
                f.write(f"{title}\n")

    print(f"Extracted {len(file_names)} file names.")
    if video_titles:
        print(f"Found {len(video_titles)} video files (.mp4/.mkv).")
    if limit is not None:
        print(f"Limited to first {limit} (sort: {sort_by}, order: {order}).")
    else:
        print(f"Sort: {sort_by}, order: {order}.")
    if dry_run:
        print(f"[DRY RUN] No file written.")
    else:
        print(f"Output written to: {output_file}")


def main():
    parser = argparse.ArgumentParser(
        description="Extract file names from a folder recursively. "
        "For .mp4 and .mkv files, extracts the title (filename without extension)."
    )
    parser.add_argument(
        "folder",
        type=str,
        help="Path to the folder to traverse",
    )
    parser.add_argument(
        "-o", "--output",
        type=str,
        default="file_names.txt",
        help="Output .txt file path (default: file_names.txt)",
    )
    parser.add_argument(
        "--sort",
        type=str,
        choices=SORT_CHOICES,
        default="alpha",
        help="Sort by: alpha, date_created, date_modified, size (default: alpha)",
    )
    parser.add_argument(
        "--order",
        type=str,
        choices=ORDER_CHOICES,
        default="asc",
        help="Sort direction: asc (ascending) or desc (descending) (default: asc)",
    )
    parser.add_argument(
        "--limit", "-n",
        type=int,
        default=None,
        metavar="N",
        help="Only extract the first N files (after sorting)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print what would be written without writing the file",
    )

    args = parser.parse_args()
    extract_file_names(
        args.folder,
        args.output,
        dry_run=args.dry_run,
        sort_by=args.sort,
        order=args.order,
        limit=args.limit,
    )


if __name__ == '__main__':
    main()
