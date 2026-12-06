# Implementation plan: Stakeholder Presentation

## Task

> Stakeholder Presentation

## Summary

Build a stakeholder presentation as a self-contained HTML slide deck about the
calculator project in this repository. The deck is generated from a plain
Markdown source (`presentation/slides.md`) by a zero-dependency Node script, so
the content is versioned in git and the generated `presentation/index.html` can
be opened directly in any browser, offline, with keyboard navigation and a
print stylesheet. Unit tests cover the Markdown parser and the HTML renderer
(`node --test`), and one stdlib `unittest` file keeps the committed deck in sync
with its source. The Python test is not optional: the existing, unchangeable
`.board/check.sh` fails when no Python tests exist (see "Checks").

## Repository context (needed to implement without the description)

- The repo is a small JavaScript calculator project: `calc.js` exports `add`,
  `calc.test.js` tests it with `node:test`, `package.json` is
  `{"name":"calculator-test","type":"module","scripts":{"test":"node --test"}}`.
- `.github/workflows/ci.yml` runs on `pull_request`: `npm test` and then
  `test -f CHANGELOG.md`. `CHANGELOG.md` does **not** exist yet, so a pull
  request fails until it is created.
- `.board/build.sh`, `.board/lint.sh` and `.board/check.sh` already exist and
  must **not** be changed:
  - `build.sh`: `python3 -m compileall -q .` (Python syntax only).
  - `lint.sh`: `uvx ruff check .` (Python lint only; ruff is not installed
    globally, `uvx` downloads it on first use).
  - `check.sh`: `npm test`, then
    `python3 -m unittest discover -p 'test_*.py' -v`. It fails with
    `FAIL: no Python tests found` when the Python run reports `Ran 0 tests`,
    unless `PI_BOARD_ALLOW_NO_TESTS=1`. `verify.sh` runs it **without** that
    variable, so the implementation must add at least one Python test.
- Tooling on this machine: `python3` 3.15.2, `node` 26.13.0, `npm` 12.2.2,
  `uvx` 0.13.7. `ruff` is not installed. No ESLint config and no ESLint
  installed.
- No `GLOSSARY.md` and no `docs/adr/` exist; no new domain terminology is
  introduced by this plan.

## Files

| File                          | Action   | Task                                                                 |
| ----------------------------- | -------- | -------------------------------------------------------------------- |
| `presentation/slides.md`      | new      | Markdown source of the deck: 8 slides separated by `---`.            |
| `presentation/slides.mjs`     | new      | Pure parser/renderer plus `buildDeck` (file I/O) and default paths.   |
| `presentation/build.mjs`      | new      | CLI entry point: write the deck, or `--check` it against the source. |
| `presentation/slides.test.mjs`| new      | `node:test` tests for parser, renderer, builder and CLI.              |
| `presentation/index.html`     | new      | Generated, committed deck (self-contained CSS + JS, no network).      |
| `test_presentation.py`        | new      | `unittest` consistency check between source and generated deck.       |
| `package.json`                | changed  | Add `build:presentation` and `check:presentation` scripts.            |
| `README.md`                   | changed  | Short "Stakeholder presentation" section: edit, build, open, check.   |
| `CHANGELOG.md`                | new      | One "Added" entry; required by `.github/workflows/ci.yml`.            |

Do **not** change `calc.js`, `calc.test.js`, `.github/workflows/ci.yml` or any
file under `.board/`. `npm test` stays `node --test`; the new test file is
discovered automatically.

## Source format and interfaces

### `presentation/slides.md`

Plain Markdown with three constructs only:

- `# Title` — first line of a slide, required, exactly one per slide.
- `- item` — bullet; consecutive `- ` lines form one list.
- any other non-blank line — paragraph; consecutive lines are joined with a
  single space.
- a line whose trimmed content is exactly `---` separates slides.

No inline Markdown (no backticks, bold or links), so the renderer only has to
escape HTML. Slide content (8 slides, English, about five minutes):

```md
# Calculator — Stakeholder Update
A small, tested calculator library, delivered through pull requests

---

# Why we are here
- Share what the calculator project does today
- Show how a change reaches main: branch, pull request, CI, review
- Agree on the next operations to build
- Keep the update short: about five minutes

---

# What exists today
- calc.js exports one operation: add(a, b)
- calc.test.js checks add(2, 3) === 5 with the built-in Node test runner
- package.json runs the tests with npm test
- No runtime dependencies and no build step

---

# How a change lands
- One branch per task, merged through a pull request
- CI must be green before merge
- .github/workflows/ci.yml runs npm test and requires CHANGELOG.md
- main is the source of truth

---

# Quality checks
- npm test runs the Node test runner over every *.test.js and *.test.mjs file
- .board/check.sh runs the JavaScript and the Python tests
- .board/build.sh checks Python syntax, .board/lint.sh lints Python with ruff
- CI repeats the test run for every pull request

---

# Limits and risks
- Floating point results can surprise non-technical users, for example 0.1 + 0.2
- Only add is implemented; the other operations are still open
- Test coverage is one assertion per operation
- There is no packaged or published artifact yet

---

# Next steps
- Add subtract, multiply and divide with tests
- Agree on a CLI or library API for consumers
- Decide how results are formatted and how division by zero is reported
- Add a changelog entry for every user-visible change

---

# Questions
- Owner: the calculator team
- Source: this repository
- Feedback: open an issue or comment on the pull request
- Thank you
```

The content must stay factual for the repository state at implementation time.
If an operation from the "Next steps" slide already exists after merging the
base branch, move it to "What exists today" instead of leaving it as a proposal.

### `presentation/slides.mjs` — required interface

```js
// Slide = { title: string, blocks: Block[] }
// Block = { type: "paragraph", text: string }
//       | { type: "list", items: string[] }

export const DEFAULT_INPUT  // <dir of slides.mjs>/slides.md
export const DEFAULT_OUTPUT // <dir of slides.mjs>/index.html

export function parseSlides(markdown) // -> Slide[]; throws on empty input or a slide without "# " title
export function escapeHtml(text)      // -> string; & < > " ' escaped, & first
export function renderSlide(slide, index, total) // -> <section> HTML string
export function renderDeck(slides)    // -> complete HTML document; throws on empty array
export function buildDeck({ inputPath, outputPath, check = false })
// -> { slides: number, upToDate: boolean, outputPath: string }
```

Behaviour:

- `parseSlides`: normalize `\r\n` to `\n`, split on lines that trim to `---`,
  trim and drop empty chunks. First line of each chunk must start with `# `;
  otherwise throw ``Error(`slide ${n} has no "# " title`)`` (1-based). Throw
  `Error("no slides found")` for empty input. Paragraph lines are joined with
  one space; a blank line closes the current paragraph/list.
- `renderSlide`: `<section class="slide slide--title" ...>` for `index === 0`,
  otherwise `class="slide slide--content"`. Attributes:
  `id="slide-${index + 1}"`, `data-slide="${index + 1}"`,
  `aria-label="Slide ${index + 1} of ${total}"`. Title is `<h1>` on the title
  slide and `<h2>` on content slides, with class `slide-title`. Blocks render as
  `<p>…</p>` and `<ul><li>…</li></ul>`; every text is passed through
  `escapeHtml`.
- `renderDeck`: returns a document starting with `<!doctype html>`, with
  `<html lang="en">`, `<meta charset="utf-8">`,
  `<meta name="viewport" content="width=device-width, initial-scale=1">`, and
  `<title>` = escaped first slide title. It embeds one `<style>` block and one
  inline `<script>`; it must contain no `http://` or `https://` URL and no
  external `src`/`href`. Structure:
  `<main class="deck">` with all sections, then
  `<nav class="deck-nav" aria-label="Slide navigation">` containing
  `<button id="prev" type="button">Previous</button>`,
  `<span id="progress" aria-live="polite">1 / N</span>`,
  `<button id="next" type="button">Next</button>`.
  Also include `<noscript><style>.slide { display: block; }</style></noscript>`.
- CSS requirements: system font stack, no web fonts; only the slide with class
  `is-active` is visible; centered, max-width content; nav fixed at the bottom;
  `@media print` shows every slide (`display: block`, `page-break-after:
  always`) and hides `.deck-nav`.
- Inline script: `const slides = Array.from(document.querySelectorAll(".slide"))`;
  a `show(i)` function that clamps `i`, toggles `is-active`, updates
  `#progress` to `` `${current + 1} / ${slides.length}` `` and sets
  `location.hash = "slide-" + (current + 1)`. `#prev`/`#next` click handlers;
  `keydown` handler: `ArrowRight`, `ArrowDown`, `PageDown`, `" "` → next;
  `ArrowLeft`, `ArrowUp`, `PageUp` → previous; `Home` → first; `End` → last;
  `event.preventDefault()` for handled keys. On load, start at the slide from
  a `#slide-N` hash, otherwise the first slide.
- `buildDeck`: read `inputPath` as UTF-8, `parseSlides` + `renderDeck`,
  `mkdirSync(dirname(outputPath), { recursive: true })`. In `check` mode do not
  write; `upToDate` is `true` only if `outputPath` exists and its content equals
  the rendered HTML. In write mode write the file and return `upToDate: true`.
  Return the number of slides.

### `presentation/build.mjs` — CLI

- Accepts only `--check`; any other argument prints
  `error: unknown argument: <arg>` plus
  `usage: node presentation/build.mjs [--check]` to stderr and exits `2`.
- Calls `buildDeck` with `DEFAULT_INPUT` / `DEFAULT_OUTPUT` and the `check` flag.
- Write mode: stdout `wrote <outputPath> (<N> slides)`, exit `0`.
- Check mode, up to date: stdout `<outputPath> is up to date (<N> slides)`,
  exit `0`. Check mode, stale: stderr
  `error: <outputPath> is out of date; run npm run build:presentation`, exit `1`.
- Any thrown error: stderr `error: <message>`, exit `1`.
- Paths are resolved from the module directory (`import.meta.url`), so the CLI
  works from any working directory.

### `test_presentation.py` — required checks

Uses only the standard library (`unittest`, `pathlib`, `re`). Paths are resolved
from `Path(__file__).resolve().parent` (repo root). Tests:

- `test_files_exist`: `presentation/slides.md` and `presentation/index.html`
  exist.
- `test_slide_count_matches`: number of non-empty chunks from splitting
  `slides.md` on `^---$` (multiline) equals the number of
  `<section class="slide` occurrences in `index.html`.
- `test_titles_are_in_deck`: every `^# (.+)$` title from `slides.md` occurs in
  `index.html`.
- `test_deck_is_self_contained`: `index.html` contains no `http://` or
  `https://` match, contains `@media print`, and contains exactly one `<h1`.

Keep the file lint-clean under ruff's default rules (`E4`, `E7`, `E9`, `F`).

## Steps

Each step is one red/green cycle: write the failing test(s) first, then make
them pass. The description "Stakeholder Presentation" contains no acceptance
criteria of its own; the acceptance criteria below are the concrete
interpretation documented under "Open points".

1. **Markdown parser**
   Create `presentation/slides.test.mjs` with `parseSlides` tests: splits on
   `---`; drops empty chunks; extracts titles; builds paragraph blocks (joined
   lines); builds one list block from consecutive `- ` lines; closes a list on a
   blank line; throws on empty input; throws on a chunk whose first line is not
   `# …`. Then create `presentation/slides.mjs` with `parseSlides`.
   *Acceptance:* `node --test presentation/` is green; every parser test passes.

2. **Escaping and slide rendering**
   Add tests for `escapeHtml` (`&`, `<`, `>`, `"`, `'`, `&` replaced first) and
   `renderSlide` (title slide uses `<h1>` and `slide--title`; content slide uses
   `<h2>` and `slide--content`; paragraph and list markup; `id`, `data-slide`,
   `aria-label`; HTML in content is escaped). Implement both functions.
   *Acceptance:* all rendering tests green; a slide containing `<script>` is
   rendered as text, not markup.

3. **Deck rendering**
   Add `renderDeck` tests: starts with `<!doctype html>`, `lang="en"`, charset
   and viewport meta, `<title>` from the first slide, one `<section` per slide,
   `#prev`, `#next`, `#progress`, `is-active`, `ArrowRight` and `ArrowLeft` in
   the inline script, `<noscript>`, `@media print`, no `http://`/`https://`;
   throws on an empty array. Implement `renderDeck` with the embedded CSS and
   script from "Source format and interfaces".
   *Acceptance:* all deck tests green.

4. **Builder, CLI and source**
   Add `buildDeck` tests using `mkdtempSync(join(tmpdir(), "deck-"))` and
   `t.after`/`finally` cleanup: write mode creates the output file and returns
   the slide count; check mode reports `upToDate: true` after a build; check
   mode reports `false` after the source changed or when the output is missing.
   Implement `buildDeck`, create `presentation/build.mjs`, and add the 8-slide
   `presentation/slides.md` from "Source format and interfaces". Add the
   `package.json` scripts `"build:presentation": "node presentation/build.mjs"`
   and `"check:presentation": "node presentation/build.mjs --check"` (keep
   `"test": "node --test"` and valid JSON).
   *Acceptance:* `node --test presentation/` green; `node presentation/build.mjs`
   writes the deck; `node presentation/build.mjs --bogus` exits `2`.

5. **Generated deck and Python guard**
   Write `test_presentation.py` first and run
   `python3 -m unittest discover -p 'test_*.py' -v` — it must fail because
   `presentation/index.html` is missing (red). Then run
   `npm run build:presentation` and commit `presentation/index.html` (green).
   Add the CLI tests to `presentation/slides.test.mjs`: spawn
   `process.execPath` with `["presentation/build.mjs", "--check"]` and `cwd` =
   repo root, expect status `0` and stdout containing `up to date`; spawn with
   `["presentation/build.mjs", "--bogus"]`, expect status `2` and stderr
   containing `unknown argument`.
   *Acceptance:* the Python tests pass; `npm run check:presentation` exits `0`;
   the CLI tests pass.

6. **Docs and repo hygiene**
   Add the README section "Stakeholder presentation": where the source and the
   generated deck live, `npm run build:presentation` after editing
   `presentation/slides.md`, open `presentation/index.html` directly in a
   browser, and `npm run check:presentation` to detect a stale deck. Create
   `CHANGELOG.md` with an `# Changelog` heading, `## Unreleased` and one
   `### Added` entry for the stakeholder deck.
   *Acceptance:* `test -f CHANGELOG.md` succeeds; README mentions both npm
   scripts.

7. **Full verification**
   Run `.board/build.sh`, `.board/lint.sh`, `.board/check.sh` (plain, without
   `PI_BOARD_ALLOW_NO_TESTS`), `npm test`, the Python tests, and
   `npm run check:presentation` (see "Checks").
   *Acceptance:* every command exits `0`; `git status` shows no untracked
   `__pycache__/` or `.ruff_cache/`.

## Tests

New tests:

- `presentation/slides.test.mjs` (`node:test` + `node:assert/strict`, no
  dependencies): parser, escaping, slide rendering, deck rendering, `buildDeck`
  in temp directories, and the CLI `--check` / unknown-argument behaviour.
- `test_presentation.py` (stdlib `unittest`): source/deck consistency and
  self-containment. This file is also what makes `.board/check.sh` green, since
  that script requires at least one Python test.

Run them from the repo root:

```sh
npm test                                    # node --test, discovers presentation/slides.test.mjs
node --test presentation/                   # same tests, scoped to the deck
python3 -m unittest discover -p 'test_*.py' -v
```

The existing `calc.test.js` stays unchanged and keeps running with `npm test`.

## Checks

| Script            | Command                                   | State and verified result |
| ----------------- | ----------------------------------------- | ------------------------- |
| `.board/build.sh` | `python3 -m compileall -q .`              | **Already existed — left unchanged.** Verified: exit `0` (prints "No Python files found" on the current state; `test_presentation.py` is compiled after implementation). |
| `.board/lint.sh`  | `uvx ruff check .`                        | **Already existed — left unchanged.** Verified: exit `0`, "All checks passed!". |
| `.board/check.sh` | `npm test`, then `python3 -m unittest discover -p 'test_*.py' -v` | **Already existed — left unchanged.** Verified: plain run is **red** today (`FAIL: no Python tests found`, exit `1`); with `PI_BOARD_ALLOW_NO_TESTS=1` it exits `0`. After implementation the plain run must exit `0`. |

Deviations from the "Checks" convention, named explicitly:

- `.board/build.sh` only compiles Python; it does **not** syntax-check
  JavaScript. Manual substitute, to be run after implementation:
  `node --check presentation/slides.mjs` and
  `node --check presentation/build.mjs` (each must exit `0`).
- `.board/lint.sh` only lints Python with ruff; JavaScript is not linted,
  because there is no ESLint configuration and `lint.sh` must not be changed.
  The JS code is kept small and is exercised by the tests instead.
- `.board/check.sh` requires at least one Python test and cannot be changed.
  That is why `test_presentation.py` exists; without it, `verify.sh` (which runs
  `sh .board/check.sh` without `PI_BOARD_ALLOW_NO_TESTS`) fails immediately.
- `.github/workflows/ci.yml` runs `npm test` and requires `CHANGELOG.md`, so
  the changelog is created even though the description does not mention it.

Tooling found on this machine: `python3` 3.15.2, `node` 26.13.0, `npm` 12.2.2,
`uvx` 0.13.7. `ruff` is not installed globally, which is why `lint.sh` uses
`uvx` (downloads ruff on first use). No ESLint installed and no ESLint config,
so no JS lint script is added.

## Open points

The description "Stakeholder Presentation" leaves everything open. These are
the assumptions this plan makes:

1. **Subject and audience:** the deck is about the calculator project in this
   repository, for internal, non-technical stakeholders. It is not a
   company-wide or pi-board presentation.
2. **Format:** a self-contained HTML slide deck generated from Markdown, not
   PowerPoint, PDF or Google Slides. Reason: no dependencies, works offline,
   diffable in git, and one source of truth.
3. **Length and tone:** 8 slides, about five minutes, English, plain language.
4. **Content:** only facts visible in the repository; no invented metrics,
   dates, names or commitments. The "Next steps" slide is explicitly a
   proposal, and the content must be corrected if the repository state differs
   after merging the base branch.
5. **Interaction:** keyboard and button navigation, `#slide-N` deep links, print
   stylesheet, no speaker notes, no timer, no analytics.
6. **Generated file:** `presentation/index.html` is committed so stakeholders can
   open it without Node; `--check` keeps it in sync with `slides.md`.
7. **Python test:** exists only because the unchangeable `.board/check.sh`
   demands at least one Python test. It validates source/deck consistency, not
   presentation logic.
8. **`CHANGELOG.md`:** required by CI but not mentioned in the description;
   created with one short entry.
9. **No glossary or ADR:** neither `GLOSSARY.md` nor `docs/adr/` exists, and no
   new domain terminology is introduced, so no new glossary entry or ADR is
   added. The format decision is recorded here instead.
10. **No new dependencies:** no npm packages, no CDN assets, no web fonts; the
    deck and its builder stay dependency-free.
