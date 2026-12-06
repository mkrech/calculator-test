#!/bin/sh
# Lint: ruff with its default rule set, run through uvx
# (ruff is not installed globally; uvx downloads it on the first run).
set -e
uvx ruff check .
