#!/bin/sh
# Checks for pi-board runs (runs in the run's worktree). Adapt and commit.
# Convention: fails if tests fail or no tests are found;
# with PI_BOARD_ALLOW_NO_TESTS=1 (check in create-plan) missing tests are allowed.
set -e
npm test
