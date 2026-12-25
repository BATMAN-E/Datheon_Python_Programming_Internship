"""Sort the files of a folder into category subfolders by extension."""

import argparse
import logging
import os
import shutil
from pathlib import Path

CATEGORIES = {
    "Documents": [".pdf", ".doc", ".docx", ".txt", ".md", ".xls", ".xlsx", ".ppt", ".pptx", ".csv"],
    "Images": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".svg"],
    "Videos": [".mp4", ".mkv", ".avi", ".mov", ".wmv", ".webm"],
    "Archives": [".zip", ".rar", ".7z", ".tar", ".gz"],
    "Code": [".py", ".js", ".html", ".css", ".java", ".c", ".cpp", ".json", ".sql"],
}
EXTENSION_MAP = {ext: name for name, exts in CATEGORIES.items() for ext in exts}
LOG_NAME = "organizer.log"


def unique_path(path):
    """Return a path that does not exist yet: file.txt, file (1).txt, ..."""
    candidate, number = path, 1
    while os.path.lexists(candidate):
        candidate = path.with_name(f"{path.stem} ({number}){path.suffix}")
        number += 1
    return candidate


def organize(folder, dry_run=False):
    """Move files into category folders. Returns counts of what happened."""
    stats = {"moved": 0, "skipped": 0, "failed": 0}
    with os.scandir(folder) as scan:
        entries = list(scan)  # read first, because the folder changes while moving

    for entry in entries:
        if not entry.is_file(follow_symlinks=False):
            continue
        source = Path(entry.path)
        category = EXTENSION_MAP.get(source.suffix.lower())
        own_file = source.name == LOG_NAME or source.resolve() == Path(__file__).resolve()
        if own_file or source.name.startswith(".") or category is None:
            stats["skipped"] += 1
            continue

        target_dir = folder / category
        try:
            target = unique_path(target_dir / source.name)
            if dry_run:
                logging.info("Would move %s -> %s/%s", source.name, category, target.name)
            else:
                target_dir.mkdir(exist_ok=True)
                shutil.move(str(source), str(target))
                logging.info("Moved %s -> %s/%s", source.name, category, target.name)
            stats["moved"] += 1
        except FileExistsError:
            logging.error("Cannot create %s: a file with that name already exists", target_dir)
            stats["failed"] += 1
        except PermissionError:
            logging.error("Permission denied (file may be open): %s", source.name)
            stats["failed"] += 1
        except OSError as error:
            logging.error("Could not move %s: %s", source.name, error)
            stats["failed"] += 1
    return stats


def main():
    parser = argparse.ArgumentParser(description="Organize a folder by file type.")
    parser.add_argument("folder", nargs="?", help="folder to organize")
    parser.add_argument("--dry-run", action="store_true", help="preview without moving anything")
    args = parser.parse_args()

    text = args.folder or input("Folder to organize: ").strip().strip('"')
    folder = Path(text).expanduser()
    if not text or not folder.is_dir():
        print("That folder does not exist.")
        return

    handlers = [logging.StreamHandler()]
    if not args.dry_run:
        try:
            handlers.append(logging.FileHandler(folder / LOG_NAME, encoding="utf-8"))
        except OSError:
            print("Could not create a log file; continuing without it.")
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
                        handlers=handlers)

    stats = organize(folder, args.dry_run)
    print("\n=== Summary ===")
    print(f"Files {'to move' if args.dry_run else 'relocated'}: {stats['moved']}")
    print(f"Files skipped : {stats['skipped']}")
    print(f"Files failed  : {stats['failed']}")


if __name__ == "__main__":
    main()
