#!/bin/bash
# File watcher that automatically syncs changes to a Raspberry Pi.
# Requires fswatch: brew install fswatch
#
# Configure via environment variables or edit the defaults below:
#   PI_USER, PI_HOST, PI_PATH

PI_USER="${PI_USER:-pi}"
PI_HOST="${PI_HOST:-raspberrypi.local}"
PI_PATH="${PI_PATH:-/home/pi/tide-led}"
LOCAL_PATH="."

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

if ! command -v fswatch &> /dev/null; then
    echo -e "${YELLOW}fswatch not found. Installing with Homebrew...${NC}"
    if command -v brew &> /dev/null; then
        brew install fswatch
    else
        echo "Please install fswatch: brew install fswatch"
        exit 1
    fi
fi

echo -e "${BLUE}Watching ${LOCAL_PATH} → ${PI_USER}@${PI_HOST}:${PI_PATH}${NC}"
echo "Press Ctrl+C to stop"
echo ""

sync_files() {
    rsync -avz --quiet \
      --exclude='.git/' \
      --exclude='__pycache__/' \
      --exclude='*.pyc' \
      --exclude='.DS_Store' \
      --exclude='venv/' \
      --exclude='.env' \
      "$LOCAL_PATH/" "$PI_USER@$PI_HOST:$PI_PATH/"

    if [ $? -eq 0 ]; then
        echo -e "${GREEN}Synced at $(date '+%H:%M:%S')${NC}"
    else
        echo "Sync failed at $(date '+%H:%M:%S')"
    fi
}

sync_files

fswatch -o "$LOCAL_PATH" \
  --exclude='\.git' --exclude='__pycache__' --exclude='\.DS_Store' \
  | while read _; do sync_files; done
