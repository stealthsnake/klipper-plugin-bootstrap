#!/usr/bin/env bash
# Symlink my_plugin into Klipper's klippy/extras directory.
#
# Usage: [KLIPPER_PATH=~/klipper] ./install.sh [--restart]
set -euo pipefail

PLUGIN_NAME="my_plugin"
REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SOURCE="$REPO_DIR/$PLUGIN_NAME/$PLUGIN_NAME.py"
KLIPPER_PATH="${KLIPPER_PATH:-$HOME/klipper}"
RESTART=0

for arg in "$@"; do
    case "$arg" in
        --restart) RESTART=1 ;;
        -h|--help)
            echo "Usage: [KLIPPER_PATH=~/klipper] $0 [--restart]"
            exit 0
            ;;
        *) echo "Unknown argument: $arg" >&2; exit 1 ;;
    esac
done

EXTRAS_DIR="$KLIPPER_PATH/klippy/extras"
TARGET="$EXTRAS_DIR/$PLUGIN_NAME.py"
EXCLUDE_FILE="$KLIPPER_PATH/.git/info/exclude"
EXCLUDE_ENTRY="klippy/extras/$PLUGIN_NAME.py"

if [ ! -d "$EXTRAS_DIR" ]; then
    echo "Klipper extras directory not found: $EXTRAS_DIR" >&2
    echo "Set KLIPPER_PATH to your Klipper checkout." >&2
    exit 1
fi

if [ -L "$TARGET" ] && [ "$(readlink -f "$TARGET")" = "$(readlink -f "$SOURCE")" ]; then
    echo "Already linked: $TARGET"
elif [ -e "$TARGET" ] || [ -L "$TARGET" ]; then
    echo "Refusing to overwrite existing file: $TARGET" >&2
    exit 1
else
    ln -s "$SOURCE" "$TARGET"
    echo "Linked $TARGET -> $SOURCE"
fi

# Keep Klipper's git tree clean.
if [ -d "$(dirname "$EXCLUDE_FILE")" ]; then
    touch "$EXCLUDE_FILE"
    if ! grep -qxF "$EXCLUDE_ENTRY" "$EXCLUDE_FILE"; then
        echo "$EXCLUDE_ENTRY" >> "$EXCLUDE_FILE"
    fi
fi

if [ "$RESTART" -eq 1 ]; then
    sudo systemctl restart klipper
fi
