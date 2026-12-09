#!/bin/sh
# Checks for pi-fab runs (runs in the run's worktree). Adapt and commit.
# Convention: fails if tests fail or no tests are found;
# with PI_FAB_ALLOW_NO_TESTS=1 (check in create-plan) missing tests are allowed.
set -e
# node --test without test files is green: detect "0 tests" in the TAP or spec summary
# (other reporters, e.g. dot or junit: adapt the pattern; Jest/Vitest fail without tests anyway)
set +e; out=$(npm test 2>&1); rc=$?; set -e
printf '%s\n' "$out"
# colours (FORCE_COLOR, e.g. under node --test in a terminal) would hide the summary from grep
esc=$(printf '\033')
if printf '%s\n' "$out" | sed "s/$esc\[[0-9;]*m//g" | grep -Eq '^(# tests 0|ℹ tests 0)$'; then
  if [ "${PI_FAB_ALLOW_NO_TESTS:-0}" = 1 ]; then exit 0; fi
  echo "FAIL: no tests found"
  exit 1
fi
if [ "$rc" -ne 0 ]; then exit $rc; fi

# Python tests (test_*.py); like npm test above: red without tests unless PI_FAB_ALLOW_NO_TESTS=1
set +e; py=$(python3 -m unittest discover -p 'test_*.py' -v 2>&1); prc=$?; set -e
printf '%s\n' "$py"
if printf '%s\n' "$py" | grep -q '^Ran 0 tests'; then
  if [ "${PI_FAB_ALLOW_NO_TESTS:-0}" = 1 ]; then exit 0; fi
  echo "FAIL: no Python tests found"
  exit 1
fi
exit $prc
