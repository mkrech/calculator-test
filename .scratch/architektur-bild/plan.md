# Implementation plan: Architecture diagram in SVG

## Task

> ArchitekurBild in svg

## Summary

Add a hand-written, static SVG architecture diagram of this repository at
`docs/architecture.svg`. It shows the Python CLI flow
(`python3 calculator.py` → `argparse` → `OPERATIONS` → operation functions →
`format_result` → stdout), the divide-by-zero error path (stderr, exit 2), the
Python and JavaScript test suites, the local `.board` checks and the GitHub
Actions CI workflow. A new stdlib `unittest` file (`test_architecture_svg.py`)
validates the SVG as XML and checks its structure, labels, edges, safety and
accessibility, so the diagram cannot silently drift or become invalid. The
README links the diagram and the CHANGELOG gets one entry.

## Repository context (needed to implement without the description)

- The repo is a small, working calculator project:
  - `calculator.py` — Python CLI: `argparse` parses `operator`, `a`, `b`;
    `OPERATIONS` maps `add`/`sub`/`mul`/`div` to functions; `divide` raises
    `ValueError("division by zero")`; `main` prints `format_result(...)` to
    stdout and returns `0`, or prints `error: ...` to stderr and returns `2`.
  - `test_calculator.py` — stdlib `unittest`: function tests plus subprocess
    CLI tests.
  - `calc.js` — JavaScript module exporting `add(a, b)`.
  - `calc.test.js` — `node:test` test for `calc.js`.
  - `package.json` — `{"type":"module","scripts":{"test":"node --test"}}`.
  - `.github/workflows/ci.yml` — on `pull_request`: `npm test`, then
    `test -f CHANGELOG.md` (fails if `CHANGELOG.md` is missing).
  - `CHANGELOG.md` — exists, has an `## Unreleased` / `### Added` section.
  - `README.md` — project description and Python CLI usage.
- `.board/build.sh` (`python3 -m compileall -q .`), `.board/lint.sh`
  (`uvx ruff check .`) and `.board/check.sh` (`npm test` + Python
  `unittest discover`) **already exist and must not be changed**. The new
  `test_*.py` file is picked up by `check.sh` automatically.
- Tooling on this machine: `python3` 3.15.2, `node` 26.13.0, `npm` 12.2.2,
  `uvx` 0.13.7 (`ruff` itself is not installed), `xmllint` (libxml 2.9.13) and
  macOS `qlmanage` for an optional visual check.
- No `GLOSSARY.md` and no `docs/adr/` exist. This plan introduces no new domain
  terminology, so neither is created.

## Files

| File                          | Action  | Task                                                                 |
| ----------------------------- | ------- | -------------------------------------------------------------------- |
| `docs/architecture.svg`       | new     | Static SVG 1.1 architecture diagram (flow, error path, tests, checks, CI). |
| `test_architecture_svg.py`    | new     | Stdlib `unittest` checks: XML validity, structure, labels, edges, safety, docs. |
| `README.md`                   | changed | Add an "Architecture" section with a link/embed of the diagram.       |
| `CHANGELOG.md`                | changed | One `### Added` entry for the diagram.                                |

Do **not** change `calculator.py`, `test_calculator.py`, `calc.js`,
`calc.test.js`, `package.json`, `.github/workflows/ci.yml` or anything under
`.board/`. The diagram documents the existing architecture; it does not change
it.

## SVG specification (normative)

The SVG is hand-written and committed as-is (no generator, no build step). It
is pure SVG 1.1/2: no `<script>`, no `<image>`, no `<foreignObject>`, no
`<style>` element, no external fonts, no URLs — styling only via presentation
attributes. Text is ASCII-only and English (matching the repo docs).

### Root element and accessibility

```svg
<svg xmlns="http://www.w3.org/2000/svg" width="1320" height="820"
     viewBox="0 0 1320 820" role="img" aria-labelledby="title desc">
  <title id="title">Calculator repository architecture</title>
  <desc id="desc">Architecture diagram of the calculator repository: the CLI
  flow from calculator.py through argparse and OPERATIONS to stdout, the
  divide-by-zero error path, the Python and JavaScript test suites, the local
  .board checks and the GitHub Actions CI workflow.</desc>
  ...
</svg>
```

`viewBox` must be `0 0 1320 820`; `width`/`height` must be positive numbers.

### Canvas and palette

White background `<rect width="1320" height="820" fill="#ffffff"/>` directly
after `<defs>`. Colors:

| Element kind              | fill      | stroke    |
| ------------------------- | --------- | --------- |
| application flow boxes    | `#eef2ff` | `#4f46e5` |
| error path box            | `#fef2f2` | `#dc2626` |
| test boxes                | `#f0fdf4` | `#16a34a` |
| local checks / CI boxes   | `#fffbeb` | `#d97706` |
| edges (lines)             | —         | `#64748b` (width 2) |

Text: `font-family="sans-serif"`, title line `font-size="16"`,
`font-weight="bold"`, fill `#0f172a`; sub-label `font-size="13"`, fill
`#334155`; `text-anchor="middle"`.

### Components

Each component is one `<g id="...">` containing exactly one `<rect rx="10">`
and one or more `<text>` elements. Ids, main labels and sub-labels are
normative; coordinates are the suggested layout (adjust only if text
overflows, keeping the drawing readable and non-overlapping).

| id            | main label                 | sub-label(s)                                  | suggested x, y, w, h |
| ------------- | -------------------------- | --------------------------------------------- | -------------------- |
| `cli`         | `CLI`                      | `python3 calculator.py add 2 3`               | 40, 90, 200, 110     |
| `argparse`    | `argparse`                 | `operator, a, b (float)`                      | 300, 90, 200, 110    |
| `dispatch`    | `OPERATIONS`               | `add / sub / mul / div`                       | 560, 90, 200, 110    |
| `operations`  | `operations`               | `add / subtract`, `multiply / divide`         | 820, 90, 200, 110    |
| `output`      | `format_result`            | `stdout, exit 0`                              | 1080, 90, 200, 110   |
| `error-path`  | `divide by zero`           | `ValueError -> stderr, exit 2`                | 820, 260, 200, 100   |
| `python-tests`| `test_calculator.py`       | `unittest`                                    | 40, 430, 220, 100    |
| `js-tests`    | `calc.test.js`             | `node:test`                                   | 320, 430, 200, 100   |
| `js-module`   | `calc.js`                  | `add(a, b)`                                   | 580, 430, 200, 100   |
| `local-checks`| `.board/check.sh`          | `npm test + unittest`                         | 40, 620, 220, 100    |
| `ci`          | `.github/workflows/ci.yml` | `npm test + CHANGELOG.md`                     | 320, 620, 240, 100   |
| `changelog`   | `CHANGELOG.md`             | `release notes`                               | 620, 620, 160, 100   |

### Edges

`<defs>` contains exactly one arrow marker:

```svg
<marker id="arrow" markerWidth="10" markerHeight="7"
        refX="9" refY="3.5" orient="auto">
  <path d="M0,0 L10,3.5 L0,7 Z" fill="#64748b"/>
</marker>
```

Every connector is a `<line class="edge">` with `data-from` and `data-to`
component ids, `stroke="#64748b"`, `stroke-width="2"` and
`marker-end="url(#arrow)"`. Exactly these 11 edges (source → target), with
suggested endpoints:

| data-from      | data-to       | line (x1,y1 → x2,y2)   |
| -------------- | ------------- | ---------------------- |
| `cli`          | `argparse`    | 240,145 → 300,145      |
| `argparse`     | `dispatch`    | 500,145 → 560,145      |
| `dispatch`     | `operations`  | 760,145 → 820,145      |
| `operations`   | `output`      | 1020,145 → 1080,145    |
| `operations`   | `error-path`  | 920,200 → 920,260      |
| `python-tests` | `cli`         | 150,430 → 150,200      |
| `js-tests`     | `js-module`   | 520,480 → 580,480      |
| `local-checks` | `python-tests`| 150,620 → 150,530      |
| `local-checks` | `js-tests`    | 260,640 → 340,530      |
| `ci`           | `js-tests`    | 420,620 → 420,530      |
| `ci`           | `changelog`   | 560,670 → 620,670      |

No other edges. Note: `ci` deliberately points only at `js-tests` (CI runs
`npm test` and the CHANGELOG check), while `.board/check.sh` points at both
test suites.

## Tests

New file `test_architecture_svg.py` in the repo root (discovered by
`python3 -m unittest discover -p 'test_*.py'`). Standard library only:
`unittest`, `xml.etree.ElementTree`, `pathlib`. Module constants:
`ROOT = Path(__file__).resolve().parent`, `SVG_PATH = ROOT / "docs" / "architecture.svg"`,
`SVG_NS = "http://www.w3.org/2000/svg"`.

Test classes and assertions:

1. `TestSvgFile`
   - `test_file_exists` — `SVG_PATH.is_file()`.
   - `test_is_well_formed_xml` — `ET.parse(SVG_PATH)` does not raise.
   - `test_root_is_svg_with_viewbox` — `root.tag == f"{{{SVG_NS}}}svg"`;
     `viewBox` has 4 numeric parts; `width`/`height` parse as floats > 0.
   - `test_accessible_title_and_desc` — `role == "img"`;
     `aria-labelledby == "title desc"`; `<title id="title">` and
     `<desc id="desc">` exist with non-empty text.
2. `TestSvgSafety`
   - `test_no_script_image_foreign_object_or_style` — none of
     `script`, `image`, `foreignObject`, `style` appear in the SVG namespace.
   - `test_no_external_references` — no attribute value contains `http://` or
     `https://`.
3. `TestSvgStructure`
   - `test_component_ids_unique_and_complete` — collect all `<g id="...">`;
     ids are unique; the 12 ids from the table above are all present.
   - `test_each_component_is_a_box_with_label` — for every required id: the
     `<g>` contains exactly one `<rect>` and at least one `<text>`; the rect
     has `fill`, `stroke` and `rx`; every text has `font-family` and a numeric
     `font-size`; the concatenated group text contains the main label.
   - `test_sub_labels_present` — the concatenated text of the whole SVG
     contains `python3 calculator.py`, `operator, a, b`, `stdout`, `exit 0`,
     `stderr`, `exit 2`, `unittest`, `node:test`, `npm test`,
     `add / subtract`, `multiply / divide`, `release notes`.
4. `TestSvgEdges`
   - `test_arrow_marker_defined` — a `<marker id="arrow">` exists and contains
     a `<path>` with a `d` attribute.
   - `test_edges_are_lines_with_marker` — every element whose `class` contains
     the token `edge` is a `<line>` with `marker-end="url(#arrow)"`,
     `stroke`, and `data-from`/`data-to` values that are known component ids.
   - `test_edges_match_required_flow` — the set of `(data-from, data-to)` pairs
     equals exactly the 11 pairs in the table above.
5. `TestDocs`
   - `test_readme_links_diagram` — `README.md` text contains
     `docs/architecture.svg`.
   - `test_changelog_mentions_diagram` — `CHANGELOG.md` text contains
     `docs/architecture.svg`.

Run:

```sh
python3 -m unittest test_architecture_svg -v
python3 -m unittest discover -s . -p 'test_*.py' -v
```

The existing JS tests stay unchanged (`npm test`).

## Steps

Each step is one red/green cycle: add the failing test first, then the change.

1. **SVG skeleton, metadata and safety**
   Create `test_architecture_svg.py` with `TestSvgFile` and `TestSvgSafety`;
   run it → red (file missing). Create `docs/architecture.svg` with the root
   element, `<title>`, `<desc>`, white background rect and nothing else.
   *Acceptance:* the file parses; root is `svg` with the correct `viewBox`,
   `width`, `height`, `role` and `aria-labelledby`; title/desc non-empty; no
   script/image/foreignObject/style and no external URLs; tests green.

2. **Component boxes**
   Add `TestSvgStructure` → red. Add the 12 `<g id="...">` boxes with their
   rects and labels per the component table, using the palette above.
   *Acceptance:* all 12 ids present and unique; each is a `<rect>`+`<text>`
   box with the required label and styling attributes; all sub-labels present;
   tests green.

3. **Arrows and edges**
   Add `TestSvgEdges` → red. Add the `<defs>` arrow marker and exactly the 11
   `<line class="edge">` connectors from the edge table.
   *Acceptance:* marker `arrow` exists; every edge is a line with
   `marker-end="url(#arrow)"` and valid `data-from`/`data-to`; the edge set
   matches exactly; tests green.

4. **README link**
   Add `TestDocs.test_readme_links_diagram` → red. Add an `## Architecture`
   section to `README.md` with a short sentence (CLI flow, error path, tests,
   local checks, CI) and a link/embed:
   `![Architecture diagram](docs/architecture.svg)`.
   *Acceptance:* README contains `docs/architecture.svg`; the link resolves to
   the committed file; tests green.

5. **CHANGELOG entry**
   Add `TestDocs.test_changelog_mentions_diagram` → red. Add under
   `## Unreleased` → `### Added`:
   `- Architecture diagram in SVG (docs/architecture.svg).`
   *Acceptance:* CHANGELOG mentions `docs/architecture.svg`;
   `test -f CHANGELOG.md` passes; tests green.

6. **Full verification**
   Run `.board/build.sh`, `.board/lint.sh`, the full Python test discovery,
   `npm test` and `.board/check.sh` (see "Checks"). Optionally validate the XML
   with `xmllint --noout docs/architecture.svg` and render a thumbnail with
   `qlmanage -t -s 1200 -o /tmp docs/architecture.svg` to check legibility.
   *Acceptance:* all commands exit `0`; the rendered diagram is readable (no
   overlapping boxes or clipped text).

## Checks

| Script            | Command                                    | State                                                    |
| ----------------- | ------------------------------------------ | -------------------------------------------------------- |
| `.board/build.sh` | `python3 -m compileall -q .`               | **Already exists — left unchanged.** Verified: exit `0`. |
| `.board/lint.sh`  | `uvx ruff check .`                         | **Already exists — left unchanged.** Verified: exit `0` ("All checks passed!"). |
| `.board/check.sh` | `npm test` then `python3 -m unittest discover -p 'test_*.py' -v` | **Already exists — left unchanged.** Verified: exit `0` (1 JS test pass, 9 Python tests OK). |

No deviation from the "Checks" convention: the new `test_architecture_svg.py`
matches `test_*.py` and is therefore executed by `.board/check.sh`
automatically; `PI_BOARD_ALLOW_NO_TESTS=1` is not needed because tests exist.
`lint.sh` lints the new Python test file with ruff's default rules (`E4`, `E7`,
`E9`, `F`) — keep the file free of unused imports/variables. `build.sh` compiles
it as part of the repo.

Tooling found on this machine: `python3` 3.15.2, `node` 26.13.0, `npm`
12.2.2, `uvx` 0.13.7 (ruff is downloaded on first use; not installed globally),
`xmllint` (libxml 2.9.13), `qlmanage` (optional rendering check). No ESLint
config or installed ESLint, so no JS linting is added.

## Open points

The description leaves the following open; these are the assumptions this plan
makes:

1. **Subject of the diagram:** the whole repository architecture (Python CLI
   flow, error path, both test suites, local `.board` checks, CI), not a UML
   class diagram of `calculator.py` alone and not the pi-board harness internals
   (`.board/workflows/*`).
2. **Placement and format:** a static, hand-written SVG committed as
   `docs/architecture.svg`; no generator (Graphviz, Mermaid, D3), no build step
   and no external assets.
3. **Language and style:** English labels (the repo docs are English), light
   theme, sans-serif, landscape 1320×820; no dark-mode variant.
4. **Scope of the picture:** includes `.board/check.sh` and
   `.github/workflows/ci.yml` because they are part of how the repo is verified;
   CI is drawn as running only `npm test` plus the CHANGELOG check, matching the
   actual workflow.
5. **Verification depth:** structural/XML validation and content assertions via
   stdlib `unittest`; no pixel or visual-regression comparison and no browser
   automation in the check. Legibility is checked manually (step 6).
6. **Documentation integration:** the README gets an inline image/link; there
   is no separate docs site and no ADR, since no architectural decision is
   changed.
7. **Accessibility:** `<title>`, `<desc>` and `role="img"` with
   `aria-labelledby`; no longer text alternative beyond the description.
8. **CHANGELOG:** the description does not ask for it, but the repo keeps a
   changelog and CI requires the file. Assumption: add one short `Added` entry.
