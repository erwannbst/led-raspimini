#!/bin/bash

# File watcher that automatically syncs changes to Raspberry Pi
# Requires fswatch: brew install fswatch

PI_USER="erwann"
PI_HOST="raspiminiroute"
PI_PATH="/home/erwann/"
LOCAL_PATH="."

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Check if fswatch is installed
if ! command -v fswatch &> /dev/null; then
    echo -e "${YELLOW}fswatch not found. Installing with Homebrew...${NC}"
    if command -v brew &> /dev/null; then
        brew install fswatch
    else
        echo "❌ Please install fswatch manually:"
        echo "   brew install fswatch"
        exit 1
    fi
fi

echo -e "${BLUE}Starting file watcher for automatic sync to Pi...${NC}"
echo -e "${YELLOW}Watching: $LOCAL_PATH${NC}"
echo -e "${YELLOW}Target: $PI_USER@$PI_HOST:$PI_PATH${NC}"
echo ""
echo "Press Ctrl+C to stop watching"
echo ""

# Function to sync files
sync_files() {
    echo -e "${BLUE}File changed, syncing...${NC}"
    rsync -avz --quiet \
      --exclude='.git/' \
      --exclude='__pycache__/' \
      --exclude='*.pyc' \
      --exclude='.DS_Store' \
      --exclude='venv/' \
      "$LOCAL_PATH/" "$PI_USER@$PI_HOST:$PI_PATH/"
    
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}✓ Synced at $(date)${NC}"
    else
        echo "❌ Sync failed at $(date)"
    fi
}

# Initial sync
sync_files

# Watch for changes
fswatch -o "$LOCAL_PATH" --exclude='\.git' --exclude='__pycache__' --exclude='\.DS_Store' | while read num
do
    sync_files
done 