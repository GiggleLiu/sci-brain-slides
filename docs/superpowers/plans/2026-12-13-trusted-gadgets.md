# Trusted Talk Gadgets and Font Configuration Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox `- [ ]` syntax for tracking.

**Goal:** Upstream all nine repeatable talk patterns and macOS font configuration improvements from `trusted/main.typ` into `sci-brain-slides` across all five themes.

**Architecture:** Extend `setup(...)`, `fonts`, and `tests/check.py` for cross-platform font configuration and local `DejaVuSans.ttf` discovery; upgrade `callout` and `data_table` in `src/gadgets.typ`; implement pure-Typst talk helpers in `src/gadgets_prose.typ` merged into `deck.gadgets`; and expose opt-in dialogue components through `chat-gadgets(pal, sizes: ...)` backed by `src/gadgets_chat.typ`.

**Tech Stack:** Typst 0.14.0 and 0.15.1, Touying 0.7.4, Python 3.11+ standard-library test harness in `tests/check.py`.

**Spec:** `docs/superpowers/specs/2026-12-13-trusted-gadgets-design.md`

## Global Constraints

- Every file must compile without warnings on Typst 0.14.0 and 0.15.1.
- Soft surface fills must mix accents into `pal.paper` using `_tint(pal, c, k) = color.mix((c, k), (pal.paper, 100% - k))`, and tinted foreground accents must mix into `pal.ink` using `_ink_tint(pal, c, k) = color.mix((c, k), (pal.ink, 100% - k))`. Never use `.lighten()` toward white on backgrounds.
- Internal gadget emphasis must use `text(weight: "bold")`, never `*...*` markup and never `"semibold"`.
- Package helpers must never resolve user image strings via `image(path)`; image and QR parameters accept `content` or character functions and reject raw string paths.
- Default font sizes inside gadgets must draw from the five bound `sizes` tokens `xlarge`, `large`, `normal`, `caption`, and `chrome`, validating explicit length parameters as positive absolute lengths with `size.em == 0`.
- Never export a helper named `sys` that shadows Typst's built-in `sys.inputs`, and never place macOS-only and Linux-only fonts together in the default `font` tuple.
- Exclude `"/docs/superpowers/"` in `typst.toml` and keep the six-slide starter at 6 pages across all five themes at 20, 22, and 24 pt.

## Review Focus

- Dark-theme legibility and QR quiet-zone preservation: `callout`, `compare_table`, `term`, `rlink`, `qr_card`, and `chat` rendered under `setup(theme: "dark")` must compile cleanly with tinted dark fills and a white quiet-zone box around QR graphics. Pinned in Task 2, Task 3, and Task 4 tests.
- Relative `em` lengths passed to explicit size, height, or target parameters: `callout(size: 1em)`, `compare_table(size: 1em)`, `avatar(size: 2em)`, `stacked_bar(height: 1em)`, `fit_height(8em, ...)`, and `chat(size: 1em)` must fail with clear absolute-length assertions so nested scales cannot compound. Pinned in Task 2, Task 3, and Task 4 tests.
- `stacked_bar` non-100 percentage totals and >4 segments without explicit colors: rounded percentages summing to 101 and five segments omitting `color` must normalize via `pct * 1fr` and wrap the 4-color palette cycle via `calc.rem(i, 4)` without index errors. Pinned in Task 3 tests.
- Font override precedence between `setup(font: ...)` and `deck.theme.with(font: ...)`: passing `font` to `setup` must take effect on slides, while a subsequent `deck.theme.with(font: ...)` call must still override `setup`'s `font` without duplicate-argument errors. Pinned in Task 1 tests.
- `qr_card` URL formatting edge cases: `http://` and `https://` URLs with or without trailing slashes, `url: none`, `url-label` overrides, and `horizontal: true` with or without `logo` must render without string-slice panics. Pinned in Task 3 tests.

---

### Task 1: Font configuration, manifest exclusion, and macOS font discovery

**Files:**
- Modify: `typst.toml:12`
- Modify: `lib.typ:7-15`
- Modify: `src/lib.typ:31-38`
- Modify: `template/main.typ:4-7`
- Modify: `gallery.typ:3-6`
- Modify: `tests/typography.typ:1-38`
- Modify: `tests/check.py:21-54,121-143`

**Interfaces:**
- Consumes: `src/scale.typ:type-scale`, `src/themes/*.typ:theme`, `src/palettes/brand.typ:build`
- Produces:
  - `lib.typ`: `setup(theme: "academic", primary: none, font: "DejaVu Sans", text-size: 20pt, sizes: (:))` returning `(theme: ..., palette: ..., sizes: ..., font: ..., gadgets: ..., layouts: ...)`
  - `src/lib.typ`: `fonts` dictionary retaining `academic`, `dark`, `minimal`, `vibrant`, `brand` plus `linux: "DejaVu Sans"`, `macos: "Avenir Next"`, `cjk_macos: ("Avenir Next", "Hiragino Sans GB")`
  - `tests/check.py`: `--font-path` CLI flag and automatic `DejaVuSans.ttf` directory discovery when `"DejaVu Sans"` is absent from `typst fonts`

- [ ] **Step 1: Add failing font configuration assertions and negative font tests**

In `tests/typography.typ`, add assertions verifying `setup(font: "DejaVu Sans Mono").font == "DejaVu Sans Mono"`, `fonts.macos == "Avenir Next"`, `fonts.linux == "DejaVu Sans"`, `fonts.cjk_macos == ("Avenir Next", "Hiragino Sans GB")`, and that `setup(font: "DejaVu Sans Mono")` sets the rendered body font family while `deck.theme.with(font: ...)` still overrides it.

In `tests/check.py`:
- Add `--font-path` option and helper `resolve_font_args(typst_bin, explicit_path)` that checks `typst fonts`, and if `"DejaVu Sans"` is absent, searches `matplotlib` (`import matplotlib` / `sys.base_prefix` / `~/anaconda3` / `/opt/homebrew` / `/Library/Fonts` for `DejaVuSans.ttf`) and passes `--font-path <dir>` to `typst` commands (`compile` and `query`, not `init`).
- Add negative compile checks in the `errors.typ` loop:
  - `('#let d = setup(font: "")', "font must be")`
  - `('#let d = setup(font: ())', "font must be")`
  - `('#let d = setup(font: ("DejaVu Sans", ""))', "font must be")`
- Add an assertion checking `"/docs/superpowers/" in manifest["package"]["exclude"]` and testing `--input font=DejaVu Sans Mono` compilation on `entry`.

- [ ] **Step 2: Run `python3 tests/check.py` to verify RED**

Run: `python3 tests/check.py`
Expected: FAIL on `"/docs/superpowers/" in manifest["package"]["exclude"]` or unexpected argument `font` in `setup(...)`.

- [ ] **Step 3: Implement `typst.toml` exclusion, `setup(font: ...)`, `fonts` presets, and CLI `--input font`**

- In `typst.toml`, append `"/docs/superpowers/"` to `exclude`.
- In `src/lib.typ`, add `linux: "DejaVu Sans"`, `macos: "Avenir Next"`, and `cjk_macos: ("Avenir Next", "Hiragino Sans GB")` to `fonts`.
- In `lib.typ`, update `setup(theme: "academic", primary: none, font: "DejaVu Sans", text-size: 20pt, sizes: (:))` to validate `font` (`(type(font) == str and font.len() > 0) or (type(font) == array and font.len() > 0 and font.all(f => type(f) == str and f.len() > 0))`, message `"font must be a nonempty font name or array of font names"`), pass `font: font` to `apply.with(sizes: scale, font: font)`, and include `font: font` in the returned dictionary.
- In `template/main.typ` and `gallery.typ`, pass `font: sys.inputs.at("font", default: "DejaVu Sans")` inside `setup(...)`.

- [ ] **Step 4: Run `python3 tests/check.py` to verify GREEN**

Run: `python3 tests/check.py`
Expected: PASS across all 5 themes, starter sizes 20/22/24 pt, typography, vibrant, regression, and invalid-input checks with 0 warnings.

- [ ] **Step 5: Commit Task 1**

```bash
git add typst.toml lib.typ src/lib.typ template/main.typ gallery.typ tests/typography.typ tests/check.py
git commit -m "Add font configuration to setup and auto-discover DejaVu fonts in tests"
```

---

### Task 2: Upgraded `callout`, `data_table` column highlight, and `compare_table`

**Files:**
- Create: `src/gadgets_prose.typ`
- Modify: `src/gadgets.typ:27-73,189-218`
- Modify: `tests/regression.typ`
- Modify: `tests/check.py`

**Interfaces:**
- Consumes: `src/palettes/brand.typ:on-color`, `src/scale.typ:sizes`
- Produces:
  - `src/gadgets_prose.typ`: `_tint(pal, c, k)`, `_ink_tint(pal, c, k)`, `_valid_len(x)`, and `make(pal, sizes: default-sizes)` returning `("compare_table": ...)` (extended with more keys in Task 3)
  - `src/gadgets.typ` (`deck.gadgets`):
    - `callout(label, body, kind: "info", color: none, compact: false, size: sizes.normal, height: auto)`
    - `data_table(..rows, highlight: (), highlight-col: none)`
    - `compare_table(..rows, columns: auto, align: left + horizon, highlight: (), highlight-col: none, stripe: true, size: sizes.normal)`

- [ ] **Step 1: Write failing positive and negative tests for `callout`, `data_table(highlight-col:)`, and `compare_table`**

In `tests/regression.typ`, add a slide exercising:
- `callout` with `kind: "primary"`, `kind: "secondary"`, `color: rgb("#1d4ed8")`, `compact: true`, `size: 16pt`, and under `setup(theme: "dark").gadgets.callout`.
- `data_table(("Metric", "Base", "New"), ("Err", "180x", "1x"), highlight: (0,), highlight-col: 2)`.
- `compare_table(([Observable], [Legacy], [Target]), ([Lines], [CSV lookup], [Ab initio]), ([Pairs], [Diverges], [Non-perturbative]), columns: (1fr, 1.5fr, 1.2fr), highlight-col: 2, highlight: (1,), size: 16pt)`.
Update expected `regression.pdf` page count in `tests/check.py` from `10` to `11`.

In `tests/check.py`, add negative error cases:
- `('#let (callout,) = gadgets(palettes.academic)\n#callout([T], [B], color: "red")', "callout color must be")`
- `('#let (callout,) = gadgets(palettes.academic)\n#callout([T], [B], size: 1em)', "callout size must be")`
- `('#let (data_table,) = gadgets(palettes.academic)\n#data_table(("A", "B"), ("1", "2"), highlight-col: 2)', "data_table highlight-col must be")`
- `('#let (compare_table,) = gadgets(palettes.academic)\n#compare_table()', "compare_table requires")`
- `('#let (compare_table,) = gadgets(palettes.academic)\n#compare_table(("A", "B"), ("1",))', "compare_table rows must have")`
- `('#let (compare_table,) = gadgets(palettes.academic)\n#compare_table(("A", "B"), ("1", "2"), columns: (1fr,))', "compare_table columns must match")`
- `('#let (compare_table,) = gadgets(palettes.academic)\n#compare_table(("A", "B"), ("1", "2"), highlight-col: -1)', "compare_table highlight-col must be")`
- `('#let (compare_table,) = gadgets(palettes.academic)\n#compare_table(("A", "B"), ("1", "2"), size: 1em)', "compare_table size must be")`

- [ ] **Step 2: Run `python3 tests/check.py` to verify RED**

Run: `python3 tests/check.py`
Expected: FAIL when compiling `regression.typ` (missing `compare_table` and unexpected arguments `color` / `compact` on `callout`).

- [ ] **Step 3: Implement upgraded `callout`, `data_table(highlight-col:)`, and `compare_table`**

- Create `src/gadgets_prose.typ` defining `_tint(pal, c, k)`, `_ink_tint(pal, c, k)`, `_valid_len(x) = type(x) == length and x.em == 0 and x > 0pt`, and `make(pal, sizes: default-sizes)` containing `compare_table` with the exact assertions, fills, rules, and column/row emphasis specified in Sections 1 and 2 of the spec.
- Update `src/gadgets.typ` to import `_tint`, `_ink_tint`, `_valid_len`, and `make as make-prose` from `gadgets_prose.typ`, upgrade `callout` and `data_table(..., highlight-col: none)` per Sections 1 and 2 of the spec, and merge `+ make-prose(pal, sizes: sizes)` into the dictionary returned by `make(pal, sizes: default-sizes)`.

- [ ] **Step 4: Run `python3 tests/check.py` to verify GREEN**

Run: `python3 tests/check.py`
Expected: PASS across all themes, starter sizes, regression (11 pages), and negative assertions with 0 warnings.

- [ ] **Step 5: Commit Task 2**

```bash
git add src/gadgets.typ src/gadgets_prose.typ tests/regression.typ tests/check.py
git commit -m "Upgrade callout and data_table and add prose compare_table"
```

---

### Task 3: Avatars, semantic links, bottom synthesis, stacked bars, height fitting, and `qr_card`

**Files:**
- Modify: `src/gadgets_prose.typ`
- Modify: `tests/regression.typ`
- Modify: `tests/check.py`

**Interfaces:**
- Consumes: `src/gadgets_prose.typ:_tint`, `_ink_tint`, `_valid_len`, `src/palettes/brand.typ:on-color`
- Produces in `deck.gadgets`:
  - `avatar(src, name, sub: none, size: 40pt)`
  - `avatar_chip(src, name, sub: none, size: 30pt)`
  - `term(url, body)`
  - `rlink(url, body)`
  - `hl(body)`
  - `say(body, size: sizes.normal)`
  - `cite_note(body)`
  - `stacked_bar(title, ..segments, height: 14pt)`
  - `fit_height(target, body)`
  - `qr_card(qr, title, url: none, url-label: auto, logo: none, horizontal: false, qr-frame: true)`

- [ ] **Step 1: Add failing positive and negative tests for `#3`, `#4`, `#5`, `#6`, and `#8`**

In `tests/regression.typ`, add a slide exercising:
- `avatar(image("user-figure.svg"), [H. Shinaoka], sub: [tenferro-rs], size: 36pt)`
- `avatar_chip(image("user-figure.svg"), [Lei Wang], sub: [IOP-CAS])` and multi-image `avatar_chip((image("user-figure.svg"), image("user-figure.svg")), [X. Wang & X. Gao], sub: [Joint])`
- `term("https://example.org/concept", [Mechanism design])` and `rlink("https://arxiv.org/abs/2507.09089", [Becker et al.])` on both default and `dark` palettes
- `say[One takeaway with #hl[accent bold] text.]` and `cite_note[Source: NIST ASD.]`
- `stacked_bar` both in variadic form with 5 segments omitting `color` and summing to 101 (`36 + 48 + 10 + 4 + 3`), and in single-array form with explicit colors
- `fit_height(48pt, rect(width: 120pt, height: 96pt, fill: pal.primary))`
- `qr_card` in vertical mode with `logo: image("user-figure.svg")` and `url: "https://example.org/demo/"`, in horizontal mode on `dark` palette with `url: "http://example.org"`, and with `url-label: [Custom label]` and `url: none`
Update expected `regression.pdf` page count in `tests/check.py` from `11` to `12`.

In `tests/check.py`, add negative error cases:
- `('#let (avatar,) = gadgets(palettes.academic)\n#avatar("user-figure.svg", [N])', "avatar expects content")`
- `('#let (avatar,) = gadgets(palettes.academic)\n#avatar([], [N], size: 1em)', "avatar size must be")`
- `('#let (avatar_chip,) = gadgets(palettes.academic)\n#avatar_chip("user-figure.svg", [N])', "avatar_chip expects content")`
- `('#let (avatar_chip,) = gadgets(palettes.academic)\n#avatar_chip((), [N])', "avatar_chip expects content")`
- `('#let (avatar_chip,) = gadgets(palettes.academic)\n#avatar_chip(("bad",), [N])', "avatar_chip expects content")`
- `('#let (term,) = gadgets(palettes.academic)\n#term("", [X])', "term url must be")`
- `('#let (rlink,) = gadgets(palettes.academic)\n#rlink("", [X])', "rlink url must be")`
- `('#let (say,) = gadgets(palettes.academic)\n#say([X], size: 1em)', "say size must be")`
- `('#let (stacked_bar,) = gadgets(palettes.academic)\n#stacked_bar([T])', "stacked_bar requires")`
- `('#let (stacked_bar,) = gadgets(palettes.academic)\n#stacked_bar([T], (label: [A], pct: 0))', "stacked_bar segment pct must be")`
- `('#let (stacked_bar,) = gadgets(palettes.academic)\n#stacked_bar([T], (label: [A], pct: 50), height: 1em)', "stacked_bar height must be")`
- `('#let (fit_height,) = gadgets(palettes.academic)\n#fit_height(2em, [X])', "fit_height target must be")`
- `('#let (qr_card,) = gadgets(palettes.academic)\n#qr_card("qr.svg", [T])', "qr_card expects content")`
- `('#let (qr_card,) = gadgets(palettes.academic)\n#qr_card([], [T], logo: "logo.svg")', "qr_card logo must be")`
- `('#let (qr_card,) = gadgets(palettes.academic)\n#qr_card([], [T], url: "")', "qr_card url must be")`

- [ ] **Step 2: Run `python3 tests/check.py` to verify RED**

Run: `python3 tests/check.py`
Expected: FAIL when compiling `regression.typ` (missing `avatar`, `term`, `rlink`, `hl`, `say`, `cite_note`, `stacked_bar`, `fit_height`, `qr_card`).

- [ ] **Step 3: Implement all remaining core gadgets in `src/gadgets_prose.typ`**

Implement `avatar`, `avatar_chip`, `term`, `rlink`, `hl`, `say`, `cite_note`, `stacked_bar`, `fit_height`, and `qr_card` in `src/gadgets_prose.typ` matching Sections 3, 4, 5, 6, and 8 of the spec:
- Use `on-color(col)` from `palettes/brand.typ` for inline `stacked_bar` percentage text when `pct >= 12`, cycling omitted colors via `default-cols.at(calc.rem(i, default-cols.len()))`.
- In `qr_card`, strip leading `"https://"` or `"http://"` and trailing `"/"` safely using `trim(..., at: start, repeat: false)` or prefix/suffix checks without raw index panics, formatting auto URL labels in `"DejaVu Sans Mono"` inside `rlink(url, ...)`.

- [ ] **Step 4: Run `python3 tests/check.py` to verify GREEN**

Run: `python3 tests/check.py`
Expected: PASS across all themes, starter sizes, regression (12 pages), and all negative assertions with 0 warnings.

- [ ] **Step 5: Commit Task 3**

```bash
git add src/gadgets_prose.typ tests/regression.typ tests/check.py
git commit -m "Add avatars, semantic links, bottom takeaways, stacked bars, fit_height, and qr_card"
```

---

### Task 4: Opt-in `chat-gadgets` dialogue module

**Files:**
- Create: `src/gadgets_chat.typ`
- Modify: `lib.typ:18-25`
- Modify: `tests/regression.typ`
- Modify: `tests/check.py`

**Interfaces:**
- Consumes: `src/gadgets_prose.typ:_tint`, `_valid_len`, `src/scale.typ:sizes`
- Produces:
  - `lib.typ`: `chat-gadgets(pal, sizes: sizes)`
  - `src/gadgets_chat.typ`: `make(pal, sizes: default-sizes)` returning `(chat: ..., msg: ..., chat_sys: ...)`

- [ ] **Step 1: Add failing positive and negative tests for `chat-gadgets`**

In `tests/regression.typ`, add a slide importing `#let (chat, msg, chat_sys) = chat-gadgets(pal, sizes: deck.sizes)` and `#let dchat = chat-gadgets(setup(theme: "dark").palette, sizes: deck.sizes)`, rendering:
- Light-palette `chat` containing `chat_sys[Stage 1]`, `msg(image("user-figure.svg"), name: [You], me: true)[Prompt text]`, and a character-function avatar `msg(size => rect(width: size, height: size, fill: pal.primary), name: [Agent])[Reply text]`.
- Dark-palette `(dchat.chat)(compact: true, (dchat.chat_sys)[Audit], (dchat.msg)([AI], [Verified]))` while verifying `sys.inputs` remains accessible as Typst's standard-library `sys` module (`#assert(type(sys.inputs) == dictionary)`).
Update expected `regression.pdf` page count in `tests/check.py` from `12` to `13`.

In `tests/check.py`, add negative error cases:
- `('#let (chat,) = chat-gadgets(palettes.academic)\n#chat()', "chat requires at least one message")`
- `('#let (msg,) = chat-gadgets(palettes.academic)\n#msg("avatar.png", [Hi])', "msg avatar expects content")`
- `('#let (chat, msg) = chat-gadgets(palettes.academic)\n#chat(msg([A], [Hi]), size: 1em)', "chat size must be")`
- `('#let (chat, msg) = chat-gadgets(palettes.academic)\n#chat(msg([A], [Hi]), avatar-size: 1em)', "chat avatar-size must be")`

- [ ] **Step 2: Run `python3 tests/check.py` to verify RED**

Run: `python3 tests/check.py`
Expected: FAIL with unknown variable `chat-gadgets`.

- [ ] **Step 3: Implement `src/gadgets_chat.typ` and export `chat-gadgets` in `lib.typ`**

- Create `src/gadgets_chat.typ` implementing `make(pal, sizes: default-sizes)` with `msg`, `chat_sys`, and `chat` per Section 7 of the spec, including triangular `polygon` bubble tails, `_tint` palette-safe surfaces, and both `content` and `function` avatar rendering.
- Export `chat-gadgets(pal, sizes: sizes)` from `lib.typ`.

- [ ] **Step 4: Run `python3 tests/check.py` to verify GREEN**

Run: `python3 tests/check.py`
Expected: PASS across all themes, starter sizes, regression (13 pages), and negative assertions with 0 warnings.

- [ ] **Step 5: Commit Task 4**

```bash
git add lib.typ src/gadgets_chat.typ tests/regression.typ tests/check.py
git commit -m "Add palette-aware chat-gadgets dialogue module"
```

---

### Task 5: Gallery slides, `docs/gallery.pdf`, documentation, and changelog

**Files:**
- Modify: `gallery.typ`
- Modify: `docs/gallery.pdf`
- Modify: `docs/layout-patterns.md`
- Modify: `docs/style-tokens.md`
- Modify: `README.md`
- Modify: `CHANGELOG.md`
- Modify: `tests/check.py:71`

**Interfaces:**
- Consumes: All new exports from Tasks 1 through 4.
- Produces: Updated 50-page `gallery.typ` and `docs/gallery.pdf`, complete reference docs, and passing full verification suite.

- [ ] **Step 1: Add gallery demonstration slides and update expected gallery page count in `tests/check.py`**

In `gallery.typ`, bind the new gadgets and add 6 concise demonstration slides:
1. Under `= Callouts`: compact domain-colored `callout` cards (`primary`, `secondary`, `compact: true`) paired with `say`, `hl`, and `cite_note`.
2. Under `= Numbers and evidence`: `compare_table` with custom column widths and `highlight-col`, plus `stacked_bar`.
3. Under `= Small components`: `term` and `rlink` semantic links alongside `qr_card` (using pure-Typst procedural QR content).
4. Under `= Small components`: `avatar` and `avatar_chip` (single and overlapping co-author pills using procedural vector portraits).
5. Under `= Diagrams`: `fit_height` scaling a diagram cleanly into a fixed vertical slot.
6. A new `== Dialogue / structured transcripts` slide demonstrating `chat-gadgets(pal, sizes: sizes)` with `chat_sys` and left/right `msg` bubbles.

Update `expected` gallery page count in `tests/check.py` from `44` to `50`.

- [ ] **Step 2: Run `python3 tests/check.py` and visually inspect new gallery pages across `academic`, `vibrant`, and `dark`**

Run: `python3 tests/check.py`
Expected: PASS with 50 gallery pages across all 5 themes and 6 starter pages across 20, 22, and 24 pt with 0 warnings. Render the new gallery pages in `academic` and `dark` to PNG in a scratch folder and inspect them to confirm zero clipping, zero overflow, and legible contrast, then copy the compiled `previews/gallery-academic.pdf` to `docs/gallery.pdf`.

- [ ] **Step 3: Update `docs/layout-patterns.md`, `docs/style-tokens.md`, `README.md`, and `CHANGELOG.md`**

- Document upgraded `callout`, `data_table(..., highlight-col:)`, `compare_table`, `avatar`, `avatar_chip`, `term`, `rlink`, `hl`, `say`, `cite_note`, `stacked_bar`, `fit_height`, `qr_card`, and `chat-gadgets` in `docs/layout-patterns.md`.
- Document `setup(font: ...)`, `fonts` platform presets (`linux`, `macos`, `cjk_macos`), and `--input font=...` in `docs/style-tokens.md` and `README.md` (including `brew install --cask font-dejavu` for macOS and `--font-path` in `tests/check.py`).
- Record all additions under `## Unreleased` in `CHANGELOG.md`.
- Keep all prose direct, free of AI clichés, em dashes, en dashes, and prose parentheticals.

- [ ] **Step 4: Run full verification (`python3 tests/check.py` and `git diff --check`)**

Run: `python3 tests/check.py && git diff --check`
Expected: PASS on all checks (including `README.md`'s extracted Typst snippet) and exit code 0 from `git diff --check`.

- [ ] **Step 5: Commit Task 5**

```bash
git add gallery.typ docs/gallery.pdf docs/layout-patterns.md docs/style-tokens.md README.md CHANGELOG.md tests/check.py
git commit -m "Document new gadgets and font configuration and update component gallery"
```
