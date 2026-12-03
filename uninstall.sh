#!/usr/bin/env bash
# Remove the my_plugin symlink created by install.sh.
#
# Usage: [KLIPPER_PATH=~/klipper] ./uninstall.sh [--restart]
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

TARGET="$KLIPPER_PATH/klippy/extras/$PLUGIN_NAME.py"
EXCLUDE_FILE="$KLIPPER_PATH/.git/info/exclude"
EXCLUDE_ENTRY="klippy/extras/$PLUGIN_NAME.py"

if [ -L "$TARGET" ] && [ "$(readlink -f "$TARGET")" = "$(readlink -f "$SOURCE")" ]; then
    rm "$TARGET"
    echo "Removed $TARGET"
elif [ -e "$TARGET" ] || [ -L "$TARGET" ]; then
    echo "Not removing $TARGET: it was not created by this repo's install.sh" >&2
    exit 1
else
    echo "Nothing to remove: $TARGET"
fi

if [ -f "$EXCLUDE_FILE" ]; then
    tmp="$(mktemp)"
    grep -vxF "$EXCLUDE_ENTRY" "$EXCLUDE_FILE" > "$tmp" || true
    cat "$tmp" > "$EXCLUDE_FILE"
    rm -f "$tmp"
fi

if [ "$RESTART" -eq 1 ]; then
    sudo systemctl restart klipper
fi
