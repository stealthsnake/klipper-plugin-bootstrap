#!/usr/bin/env python3
"""Rename the template plugin to a new snake_case name.

Usage: python scripts/rename.py NEW_NAME [--dry-run]

Replaces the placeholder in file contents (snake_case, CamelCase and
UPPER_CASE forms) and renames files and directories that contain it.
"""
import argparse
import keyword
import os
import re
import sys
from pathlib import Path

# Built by concatenation so this file is never matched by its own search.
OLD = "my_" + "plugin"
NAME_RE = re.compile(r"^[a-z][a-z0-9_]*$")
SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", ".ruff_cache", ".venv", "venv"}
ROOT = Path(__file__).resolve().parent.parent
SELF = Path(__file__).resolve()


def camel(snake):
    return "".join(part.capitalize() for part in snake.split("_") if part)


def build_replacer(new):
    mapping = {OLD: new, camel(OLD): camel(new), OLD.upper(): new.upper()}
    pattern = re.compile("|".join(re.escape(k) for k in mapping))
    return pattern, mapping


def collect(root):
    files, dirs = [], []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        base = Path(dirpath)
        dirs.extend(base / d for d in dirnames)
        files.extend(base / f for f in filenames)
    return files, dirs


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("name", help="new plugin name, snake_case")
    parser.add_argument("--dry-run", action="store_true", help="show changes only")
    args = parser.parse_args(argv)

    new = args.name
    if not NAME_RE.match(new) or keyword.iskeyword(new):
        print(
            "Invalid name %r: use lowercase letters, digits and underscores, "
            "starting with a letter." % new,
            file=sys.stderr,
        )
        return 1

    pattern, mapping = build_replacer(new)
    files, dirs = collect(ROOT)

    # 1. File contents
    for path in files:
        if path.resolve() == SELF:
            continue
        try:
            text = path.read_bytes().decode("utf-8")
        except UnicodeDecodeError:
            continue
        updated = pattern.sub(lambda m: mapping[m.group(0)], text)
        if updated != text:
            print("update  %s" % path.relative_to(ROOT))
            if not args.dry_run:
                path.write_bytes(updated.encode("utf-8"))

    # 2. Paths, deepest first so parents are renamed after their children
    paths = sorted(files + dirs, key=lambda p: len(p.parts), reverse=True)
    for path in paths:
        if path.resolve() == SELF or OLD not in path.name:
            continue
        target = path.with_name(path.name.replace(OLD, new))
        print("rename  %s -> %s" % (path.relative_to(ROOT), target.name))
        if not args.dry_run:
            path.rename(target)

    return 0


if __name__ == "__main__":
    sys.exit(main())
