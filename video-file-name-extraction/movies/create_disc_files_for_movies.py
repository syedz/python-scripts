#!/usr/bin/env python3
"""
Script to create .disc files from a list of file names in a text file.
Reads each line from the input file and creates a folder for each item,
then places a .disc file inside that folder.

Usage:
    python create_disc_files_for_movies.py file_names.txt -o ./output
    python create_disc_files_for_movies.py file_names.txt -o ./output --dry-run

Arguments:
    input_file   Path to the text file containing file names (one per line)
    -o, --output Path to the output folder where folders and .disc files will be created
    --dry-run    If set, no folders or files are created; only the intended result is printed
"""

import argparse
from pathlib import Path


def create_disc_files(input_file, output_folder, dry_run=False):
    """
    Read file names from a text file and create a folder for each,
    then place a .disc file inside that folder.
    If dry_run is True, no folders or files are created but the result is printed.
    
    Args:
        input_file: Path to the text file containing file names (one per line)
        output_folder: Path to the output folder where folders and .disc files will be created
        dry_run: If True, only print what would be done
    """
    # Handle @ prefix for file paths
    input_path_str = input_file.lstrip('@')
    input_path = Path(input_path_str)
    
    if not input_path.exists():
        print(f"Error: Input file '{input_path}' does not exist.")
        return
    
    if not input_path.is_file():
        print(f"Error: '{input_path}' is not a file.")
        return
    
    # Create output directory if it doesn't exist (unless dry run)
    output_path = Path(output_folder)
    if output_path.exists() and not output_path.is_dir():
        print(f"Error: Output path '{output_path}' exists but is not a directory.")
        return
    
    if not dry_run:
        output_path.mkdir(parents=True, exist_ok=True)
    print(f"Output folder: {output_path}")
    
    disc_files_created = 0
    disc_files_skipped = 0
    errors = []
    
    # Read file names from input file
    with open(input_path, 'r', encoding='utf-8') as f:
        for line_num, line in enumerate(f, 1):
            # Strip whitespace and skip empty lines
            item_name = line.strip()
            if not item_name:
                continue
            
            # Create folder for this item
            item_folder = output_path / item_name
            disc_file_name = f"{item_name}.disc"
            disc_file_path = item_folder / disc_file_name
            
            # Skip if .disc file already exists
            if disc_file_path.exists():
                print(f"{disc_file_name} already exists in {item_name}/")
                disc_files_skipped += 1
                continue
            
            if dry_run:
                print(f"  Would create: {item_name}/{disc_file_name}")
                disc_files_created += 1
            else:
                try:
                    # Create the folder if it doesn't exist
                    item_folder.mkdir(parents=True, exist_ok=True)
                    # Create the .disc file inside the folder
                    disc_file_path.touch()
                    disc_files_created += 1
                except Exception as e:
                    error_msg = f"Line {line_num}: Could not create folder/.disc file for '{item_name}': {e}"
                    errors.append(error_msg)
                    print(f"Warning: {error_msg}")
    
    # Print summary
    print(f"\n=== Summary ===")
    if dry_run:
        print(f"[DRY RUN] Would have created {disc_files_created} .disc files.")
    else:
        print(f"Created {disc_files_created} .disc files.")
    if disc_files_skipped > 0:
        print(f"Skipped {disc_files_skipped} files (.disc already exists).")
    if errors:
        print(f"Encountered {len(errors)} errors.")


def main():
    parser = argparse.ArgumentParser(
        description="Create folders and .disc files from a list of file names in a text file. "
                    "Each line in the input file becomes a folder with a .disc file inside it."
    )
    parser.add_argument(
        'input_file',
        type=str,
        help='Path to the text file containing file names (one per line). '
             'Can use @ prefix (e.g., @file-name-extraction/file_names.txt)'
    )
    parser.add_argument(
        '-o', '--output',
        type=str,
        required=True,
        help='Output folder path where folders and .disc files will be created'
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Print what would be created without making changes'
    )
    
    args = parser.parse_args()
    create_disc_files(args.input_file, args.output, dry_run=args.dry_run)


if __name__ == '__main__':
    main()
