#!/bin/bash
# Bear Notes Graph Viewer - Launcher Script
# This script starts the Bear Notes Graph visualization server

set -e

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Check if Python 3 is available
if command -v python3 &> /dev/null; then
    PYTHON=python3
elif command -v python &> /dev/null; then
    PYTHON=python
else
    echo "Error: Python 3 is required but not found."
    echo "Please install Python 3 from https://www.python.org/downloads/"
    exit 1
fi

# Check Python version
PY_VERSION=$($PYTHON -c 'import sys; print(sys.version_info.major)')
if [ "$PY_VERSION" -lt 3 ]; then
    echo "Error: Python 3 is required (found Python $PY_VERSION)"
    exit 1
fi

echo "Starting Bear Notes Graph Viewer..."
$PYTHON bear_graph.py "$@"
