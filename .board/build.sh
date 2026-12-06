#!/bin/sh
# Build check: compiles every Python file in the repo and fails on syntax errors.
# Leaves __pycache__/ directories behind (ignored via .gitignore).
set -e
python3 -m compileall -q .
