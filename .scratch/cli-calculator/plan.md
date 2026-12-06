# Implementation plan: CLI calculator with the four basic operations (Python)

## Task

> CLI Calculator mit 4 Grundrechenarten in python

## Summary

Add a command-line calculator written in Python 3, using only the standard
library. A new module `calculator.py` provides the four basic operations
(`add`, `subtract`, `multiply`, `divide`) and a CLI entry point that takes an
operator and two operands, e.g. `python3 calculator.py add 2 3`, and prints the
result. Unit tests in `test_calculator.py` (stdlib `unittest`) cover both the
functions and the CLI (exit codes, stdout, stderr). The existing JavaScript
calculator (`calc.js`, `calc.test.js`, `package.json`) and the existing
`.board/check.sh` stay untouched; the Python calculator lives next to them.

## Repository context (needed to implement without the description)

- The repo currently contains only a JavaScript calculator: `calc.js`
  (`add`), `calc.test.js` (`node:test`), `package.json`
  (`"test": "node --test"`), `README.md`, `.github/workflows/ci.yml`.
- `.github/workflows/ci.yml` runs on `pull_request`: `npm test` and then
  `test -f CHANGELOG.md` — a pull request fails if `CHANGELOG.md` is missing.
  `CHANGELOG.md` does not exist yet, so it has to be created.
- `.board/check.sh` already exists and runs `npm test` only. It must not be
  changed (see "Checks" for the resulting deviation).
- Tooling on this machine: `python3` 3.15.2 (`/opt/homebrew/bin/python3`),
  `node` 26.13.0, `npm` 12.2.2, `uv`/`uvx` 0.13.7. `pytest` and `ruff` are
  **not** installed globally.
- No `GLOSSARY.md` and no `docs/adr/` exist; no new terminology is introduced.

## Files

| File                | Action  | Task                                                                 |
| ------------------- | ------- | -------------------------------------------------------------------- |
| `calculator.py`     | new     | Four operation functions, operator table, CLI (`main`), entry point. |
| `test_calculator.py`| new     | `unittest` tests for the functions and the CLI.                      |
| `README.md`         | changed | Add a short "Python CLI calculator" usage section.                   |
| `CHANGELOG.md`      | new     | Short entry; required by `.github/workflows/ci.yml`.                 |
| `.gitignore`        | new     | Ignore `__pycache__/` and `.ruff_cache/` (created by build/lint).    |

Do **not** change `calc.js`, `calc.test.js`, `package.json`,
`.github/workflows/ci.yml` or any file under `.board/`.

### `calculator.py` — required interface

```python
OPERATIONS: dict[str, Callable[[float, float], float]]  # "add", "sub", "mul", "div"
ALIASES: dict[str, str]  # "+" -> "add", "-" -> "sub", "*" -> "mul", "/" -> "div"

def add(a: float, b: float) -> float
def subtract(a: float, b: float) -> float
def multiply(a: float, b: float) -> float
def divide(a: float, b: float) -> float   # raises ValueError("division by zero") if b == 0

def format_result(value: float) -> str
def main(argv: list[str] | None = None) -> int
```

Behaviour of `main`:

- `argparse` with three positional arguments: `operator` (accepted values:
  `add`, `sub`, `mul`, `div` plus the aliases `+`, `-`, `*`, `/`), `a`, `b`
  (both parsed as `float`).
- On success: print `format_result(result)` followed by a newline to stdout,
  return `0`.
- On `ValueError` from `divide`: print `error: division by zero` to stderr,
  return `2`.
- Unknown operator and non-numeric operands are rejected by `argparse`
  (exit code `2`, message on stderr) — no extra code needed.
- `format_result(value)`: if `value.is_integer()` return `str(int(value))`
  (`2 + 3` → `"5"`), otherwise return `repr(value)` (`1 / 3` →
  `"0.3333333333333333"`). `inf`/`nan` are not integers, so they fall through to
  `repr` and do not crash.
- Bottom of file: `if __name__ == "__main__": sys.exit(main())`.

## Steps

Each step is one red/green cycle: write the failing test(s) first, then make
them pass.

1. **`add`**
   Create `test_calculator.py` with a `TestOperations` class containing
   `test_add` (`add(2, 3) == 5`, `add(-1.5, 0.5) == -1.0`). Create
   `calculator.py` with `add` and the `OPERATIONS`/`ALIASES` tables.
   *Acceptance:* `python3 -m unittest discover -s . -p 'test_*.py'` passes;
   `add` returns the sum for ints and floats.

2. **`subtract`**
   Add `test_subtract` (`subtract(5, 3) == 2`, `subtract(0.5, 1.25) == -0.75`),
   implement `subtract` and register `"sub"`/`"-"`.
   *Acceptance:* subtraction works via function and is registered in
   `OPERATIONS`; tests green.

3. **`multiply`**
   Add `test_multiply` (`multiply(3, 4) == 12`, `multiply(-2, 2.5) == -5.0`),
   implement `multiply`, register `"mul"`/`"*"`.
   *Acceptance:* multiplication works via function and is registered; tests
   green.

4. **`divide` including division by zero**
   Add `test_divide` (`divide(6, 3) == 2`, `divide(1, 4) == 0.25`) and
   `test_divide_by_zero` (`assertRaises(ValueError)` for `divide(1, 0)` and
   `divide(0, 0)`), implement `divide`, register `"div"`/`"/"`.
   *Acceptance:* division works, `divide` by `0` raises `ValueError` with
   message `"division by zero"`; tests green.

5. **CLI (`format_result` + `main`)**
   Add a `TestCli` class that runs the module in a subprocess from the repo
   root, using `sys.executable` and `pathlib.Path(__file__).resolve().parent`:
   - `add 2 3` → return code `0`, stdout `"5\n"`, stderr empty.
   - `div 1 4` → return code `0`, stdout `"0.25\n"`.
   - `div 1 0` → return code `2`, stderr contains `"division by zero"`, stdout
     empty.
   - `mul 2 2.5` → return code `0`, stdout `"5\n"` (integer formatting).
   - `foo 1 2` and `add one 2` → return code `2` (argparse error).
   Implement `format_result`, `main` and the `__main__` guard.
   *Acceptance:* all four operations are reachable from the CLI, output is
   formatted as specified, invalid input and division by zero exit with `2`.

6. **Docs and repo hygiene**
   Add the `README.md` usage section
   (`python3 calculator.py <add|sub|mul|div|+|-|*|/> <a> <b>`, one example
   output), create `CHANGELOG.md` with a single "Added" entry for the Python
   CLI calculator, and create `.gitignore` with `__pycache__/` and
   `.ruff_cache/`.
   *Acceptance:* `test -f CHANGELOG.md` succeeds, `git status` shows no
   untracked `__pycache__`/`.ruff_cache`.

7. **Full verification**
   Run `.board/build.sh`, `.board/lint.sh`, the Python tests and
   `.board/check.sh` (see "Checks").
   *Acceptance:* all four commands exit `0`.

## Tests

New file `test_calculator.py`, stdlib `unittest` only (no dependencies):

- `TestOperations`: `test_add`, `test_subtract`, `test_multiply`, `test_divide`,
  `test_divide_by_zero` — call the functions directly.
- `TestCli`: subprocess tests for `add`, `div` (float result), `div 1 0`
  (error path), `mul` (integer formatting), unknown operator, non-numeric
  operand.

Run them from the repo root:

```sh
python3 -m unittest discover -s . -p 'test_*.py' -v
```

The existing JS tests stay unchanged and keep running with `npm test`.

## Checks

| Script            | Command                 | State                                                    |
| ----------------- | ----------------------- | -------------------------------------------------------- |
| `.board/build.sh` | `python3 -m compileall -q .` | Created by this plan run. Verified: exit `0` (also on the current, Python-free repo). |
| `.board/lint.sh`  | `uvx ruff check .`      | Created by this plan run. Verified: exit `0` ("All checks passed!"). |
| `.board/check.sh` | `npm test` (`node --test`) | **Already existed — left unchanged.** Verified: exit `0`, also with `PI_BOARD_ALLOW_NO_TESTS=1`. |

Deviation from the "Checks" convention, named here explicitly:

- `.board/check.sh` runs **only** `npm test`, i.e. the JavaScript tests. It does
  **not** run the Python tests, and it is not allowed to be changed. Therefore
  the Python tests must be run explicitly with
  `python3 -m unittest discover -s . -p 'test_*.py' -v` before delivery, and
  they are not part of `.board/check.sh`. The same holds for
  `.github/workflows/ci.yml`, which only runs `npm test` (plus the
  `CHANGELOG.md` existence check).
- `.board/build.sh` leaves `__pycache__/` directories behind; `.gitignore`
  (step 6) keeps them out of git.
- `ruff` is not installed on this machine, so `lint.sh` uses the available
  runner `uvx` (0.13.7), which downloads ruff on first use (network). Default
  ruff rules only (`E4`, `E7`, `E9`, `F`), no configuration needed.
- Tooling found on this machine: `python3` 3.15.2, `node` 26.13.0, `npm`
  12.2.2, `uv`/`uvx` 0.13.7. `pytest` and `ruff` are not installed, which is
  why tests use `unittest` and linting goes through `uvx`.

## Open points

The description leaves the following open; these are the assumptions this plan
makes:

1. **CLI shape:** operator + two operands as positional arguments
   (`python3 calculator.py add 2 3`), not an interactive REPL and not an
   expression parser (`2 + 3` as one string). Assumption: the positional form
   is the intended "CLI calculator".
2. **Operator names:** canonical names `add`, `sub`, `mul`, `div`, plus the
   symbol aliases `+`, `-`, `*`, `/`. Assumption: both spellings are accepted.
3. **Number type:** `float` for all operands and results (integers work too),
   not `Decimal` and no arbitrary precision.
4. **Output formatting:** integral results print without a decimal point
   (`"5"`), other results use Python's `repr` of the float
   (`"0.3333333333333333"`). Assumption: readable, deterministic output.
5. **Division by zero:** reported as `error: division by zero` on stderr with
   exit code `2`, not a traceback and not `inf`.
6. **Exit codes:** `0` on success, `2` for usage errors (unknown operator,
   non-numeric operand) and division by zero — argparse's default for usage
   errors, kept consistent for the division-by-zero case.
7. **Scope:** no history, no memory, no precedence handling, no unit tests for
   the JavaScript module, no packaging (`pyproject.toml`) — plain module in the
   repo root.
8. **`CHANGELOG.md`:** required by the existing CI workflow but not mentioned in
   the description. Assumption: create it with one short entry so the pull
   request passes CI.
9. **`.board/check.sh` gap:** the existing script cannot be changed, so the
   Python tests are not part of the automated board check. Assumption: running
   them manually (as written above) is enough.
