# Design specification: Reusable gadgets and font configuration borrowed from `trusted`

## Intent and why

When authoring a 60-slide scientific lecture deck in `trusted/main.typ` on top of `sci-brain-slides` v0.1.0, four built-in components went unused in slide bodies: `callout`, `data_table`, `portrait`, and `rail_pull` each had zero body calls. Instead, the talk defined local helpers that recurred dozens of times:

- Bordered, domain-colored cards appeared 79 times across `decision` and four minor variants.
- Prose comparison tables with custom column widths and a highlighted target column appeared 6 times via `compact-table`.
- Circular collaborator avatars and inline pill chips appeared 19 times via `avatar` and `avatar-chip`.
- Clickable semantic links distinguishing concept definitions from external citations appeared 132 times via `term` and `rlink`.
- Slide-bottom one-line takeaways, Touying-safe inline accent bolding, and `▸` source lines appeared 47 times via `say`, `hl`, and `cite-note`.
- Pure-Typst 100% stacked breakdown bars and `reflow: true` diagram height fitters appeared 19 times in `se-diagrams.typ`.
- Pure-Typst dialogue and prompt transcripts appeared on 14 slides via `pixel-chat.typ`.
- Framed QR live-demo and repository cards appeared 6 times.

Compiling those slides on macOS also exposed a setup friction point: the default `"DejaVu Sans"` font is absent on stock macOS, causing compiler warnings and serif fallback unless overridden.

This work brings all nine repeatable patterns upstream into `sci-brain-slides` while adapting their color math, typography, asset boundaries, and font configuration so they work across all five themes, including `dark` and `minimal`, on Typst 0.14.0 and 0.15.1.

## Goals, non-goals, and anti-goals

### Goals

- Upgrade `callout` and `data_table` in backwards-compatible ways so dense scientific decks do not need local replacements.
- Add `compare_table`, `avatar`, `avatar_chip`, `term`, `rlink`, `say`, `hl`, `cite_note`, `stacked_bar`, `fit_height`, and `qr_card` to `deck.gadgets` with zero external package dependencies.
- Add opt-in dialogue builders via `chat-gadgets(pal, sizes: ...)` returning `chat`, `msg`, and `chat_sys`, again with zero external package dependencies.
- Accept `font` directly in `setup(...)`, export platform font presets in `fonts`, support `--input font=...` in the starter and gallery, and allow `tests/check.py` to locate local `DejaVu Sans` font directories or accept `--font-path` on macOS.
- Keep all five themes `academic`, `dark`, `minimal`, `vibrant`, and `brand` legible and warning-free on Typst 0.14.0 and 0.15.1.
- Extend `gallery.typ`, `docs/layout-patterns.md`, `docs/style-tokens.md`, `README.md`, `CHANGELOG.md`, and `tests/` to cover every new capability and invalid-input assertion.

### Non-goals

- Do not bundle `@preview/tiaoma` or `@preview/pixel-family` as package dependencies. Callers pass rendered `qrcode(...)`, `image(...)`, or character functions from their own decks.
- Do not port talk-specific CeTZ physics illustrations or plots from `trusted/se-diagrams.typ`.
- Do not alter the six-slide starter content in `template/main.typ` beyond wiring the optional `font` CLI input, so the starter remains 6 pages at 20, 22, and 24 pt across all five themes.

### Anti-goals

- Never use `.lighten()` toward white on component backgrounds, which washes out text on the `dark` theme.
- Never resolve user image strings inside the package via `image(path)`, which would resolve paths relative to the installed package cache instead of the caller's talk directory.
- Never shadow Typst's built-in `sys` module `sys.inputs` with a gadget export named `sys`.
- Never put macOS-only or Linux-only font names together in the default `font` tuple, because Typst emits `warning: unknown font family` for every missing entry in a font fallback list even when an earlier entry is installed, which breaks zero-warning CI.

## Constraints

- **Compiler compatibility.** Every file must compile without warnings on Typst 0.14.0 and 0.15.1.
- **Color mixing.** Soft surface fills must mix accents into `pal.paper` using `_tint(pal, c, k) = color.mix((c, k), (pal.paper, 100% - k))`. Tinted foreground accents must mix into `pal.ink` using `_ink_tint(pal, c, k) = color.mix((c, k), (pal.ink, 100% - k))`.
- **Font weights.** Internal gadget emphasis must use `text(weight: "bold")`, never `*...*` markup that Touying alert rules can recolor and never `"semibold"`, which is absent in Ubuntu's `fonts-dejavu-core` `DejaVu Sans` family.
- **Type scale discipline.** Default font sizes inside gadgets must draw from the five bound `sizes` tokens `xlarge`, `large`, `normal`, `caption`, and `chrome`, with optional `size:` overrides where dense slides need explicit control, avoiding relative `em` font scaling that compounds when components nest.
- **Registry archive hygiene.** Add `"/docs/superpowers/"` to `exclude` in `typst.toml` so internal design specs and implementation plans do not ship in the Typst Universe tarball.

## Approaches considered

1. **Put everything in `deck.gadgets`, split across internal modules.** All new functions, including `chat`, `msg`, and `chat_sys`, live in `deck.gadgets`. This gives one destructuring statement for every deck, at the cost of expanding `deck.gadgets` from 25 to 38 keys with specialized chat helpers most non-AI talks do not use.
2. **Put general talk components in `deck.gadgets` and expose dialogue via `chat-gadgets(pal, sizes: ...)`.** Items `#1` through `#6` and `#8` live in `deck.gadgets` because any scientific talk can use cards, prose tables, co-author chips, semantic links, bottom takeaways, breakdown bars, height fitting, and QR cards. Item `#7` lives in `src/gadgets_chat.typ` and is loaded via `chat-gadgets(pal, sizes: deck.sizes)`, matching `cetz-gadgets` and `pin-gadgets` in `lib.typ`.
3. **Extend existing functions via boolean mode flags instead of adding `compare_table`, `avatar`, and `avatar_chip`.** Add `prose: true` to `data_table` and `circle: true, chip: true` to `portrait`. This minimizes new function names, but boolean mode flags fight opposite defaults between centered monospace tables and left-aligned prose tables, and between 64 pt full-width portraits and compact inline chips.

**Decision.** The user selected all nine items `#1` through `#9` and approved Approach 2.

## Calls made in this specification

These technical choices were settled during spec writing and can be overridden before implementation:

- **Renamed chat system helper from `sys` to `chat_sys`.** Prevents shadowing Typst's built-in `sys.inputs` dictionary used in `template/main.typ` and `gallery.typ`.
- **Used `"bold"` rather than `"semibold"` on `term` links.** `DejaVu Sans` in Ubuntu CI only ships Regular and Bold weights, so `"bold"` renders consistently across Linux and macOS.
- **Kept `callout` default `compact: false` and `compare_table` default `size: sizes.normal`.** Preserves existing 2x2 `height: 112pt` callout grids in `gallery.typ` and honors the package's five-token typography rule while offering `compact: true` and `size:` for dense slides.
- **Accepted both variadic records and a single array in `stacked_bar`.** Supports both `sci-brain-slides` variadic style and `trusted`'s array-of-segments style without breaking either.
- **Kept a white quiet-zone pad `qr-frame: true` by default in `qr_card`.** Guarantees QR scanners can read dark-on-light modules even when the deck uses the `dark` theme.
- **Excluded `/docs/superpowers/` in `typst.toml`.** Keeps internal specs and implementation plans out of the published `@preview/sci-brain-slides` package archive.

## Detailed component specifications

### Module layout in `src/`

To keep files focused and maintainable while returning one unified `deck.gadgets` dictionary:

- `src/gadgets.typ` retains shared helpers `_tint`, `_ink_tint`, `_clock`, and `_thm`, or imports pure-Typst helper constructors from `src/gadgets_prose.typ` and merges them in `make(pal, sizes: default-sizes)`. The exact internal file split between `src/gadgets.typ` and `src/gadgets_prose.typ` is left to the builder, provided `gadgets(pal, sizes: ...)` and `deck.gadgets` return the combined dictionary.
- `src/gadgets_chat.typ` implements `make(pal, sizes: default-sizes)` returning `chat`, `msg`, and `chat_sys`, exported from `lib.typ` as `chat-gadgets(pal, sizes: sizes)`.

### 1. Upgraded `callout` in `deck.gadgets`

Signature:

```typst
callout(label, body, kind: "info", color: none, compact: false, size: sizes.normal, height: auto)
```

Behavior:

- `kind` maps `"info"` to `pal.accent`, `"primary"` to `pal.primary`, `"secondary"` to `pal.secondary`, `"success"` to `pal.success`, `"warning"` to `pal.warning`, `"danger"` to `pal.warning.darken(18%)`, and `"accent"` to `pal.accent_deep`. Unrecognized `kind` strings continue to fall back to `pal.accent`.
- `color` accepts `none` or a `color` value, validated by `assert(color == none or type(color) == color, message: "callout color must be a color or none")`. Overrides `kind` when non-`none`.
- Validates `type(size) == length and size.em == 0 and size > 0pt` with message `"callout size must be a positive absolute length"`.
- Styling uses `radius: 4pt`, `fill: _tint(pal, c, 11%)`, and `stroke: (left: 3pt + c, rest: 0.5pt + _tint(pal, c, 30%))`.
- When `compact == false`, which is the default, `inset` is `10pt` with `v(2pt)` between title and body, preserving existing vertical metrics so existing 2x2 grids with `height: 112pt` fit unchanged.
- When `compact == true`, `inset` is `(x: 10pt, y: 7.5pt)`, and `body` sets `par(leading: 0.48em, spacing: 0.5em)` and `list(spacing: 0.45em)` for dense multi-bullet cards.
- Title uses `text(size, weight: "bold", fill: _ink_tint(pal, c, 55%))[#label]`, and body uses `text(size, fill: pal.text)[#body]`.

### 2. `compare_table` and `data_table` column highlight in `deck.gadgets`

`data_table` extension:

```typst
data_table(..rows, highlight: (), highlight-col: none)
```

- Preserves all existing assertions and layout when `highlight-col == none`.
- Validates `highlight-col == none or (type(highlight-col) == int and highlight-col >= 0 and highlight-col < ncols)` with message `"data_table highlight-col must be a valid zero-based column index"`.
- When `highlight-col != none`, body cells in column `highlight-col` receive background fill `_tint(pal, pal.primary, 10%)` and bold text in `_ink_tint(pal, pal.primary, 65%)`. If a cell also lies in a `highlight` row, row emphasis `pal.accent_deep` takes precedence for text color while keeping the tinted fill.

New `compare_table`:

```typst
compare_table(
  ..rows,
  columns: auto,
  align: left + horizon,
  highlight: (),
  highlight-col: none,
  stripe: true,
  size: sizes.normal,
)
```

- Positional `..rows` takes the header row first, followed by body rows. Validates `all.len() > 0 and all.first().len() > 0` with `"compare_table requires a nonempty header row"` and equal row lengths with `"compare_table rows must have the same number of cells"`.
- `columns` defaults to `(1fr,) * ncols` when `auto`; otherwise validates `type(columns) == array and columns.len() == ncols` with `"compare_table columns must match the number of table columns"`.
- Validates `highlight-col` with `"compare_table highlight-col must be a valid zero-based column index"` and `size` with `"compare_table size must be a positive absolute length"`.
- Uses the active proportional sans font, `par(leading: 0.48em)`, and `inset: (x: 8pt, y: 6.5pt)`.
- Rules use header bottom stroke `1.1pt + pal.ink`, body row bottom strokes `0.5pt + pal.hairline`, and no vertical strokes.
- Fills use `pal.paper_bg` on the header row; `_tint(pal, pal.primary, 11%)` on body cells in `highlight-col`; `_tint(pal, pal.accent_deep, 11%)` on body rows whose zero-based index is in `highlight`; otherwise, when `stripe == true`, `_tint(pal, pal.paper_bg, 55%)` on odd zero-based body rows.
- Text styling uses bold `pal.ink` on header cells and first-column cells, bold `_ink_tint(pal, pal.primary, 65%)` on `highlight-col` cells, bold `pal.accent_deep` on `highlight` rows, and regular `pal.text` on remaining cells.

### 3. `avatar` and `avatar_chip` in `deck.gadgets`

Signatures:

```typst
avatar(src, name, sub: none, size: 40pt)
avatar_chip(src, name, sub: none, size: 30pt)
```

Behavior:

- `avatar` validates `type(src) == content` with `"avatar expects content; pass image(\"photo.png\") from your deck"` and `type(size) == length and size.em == 0 and size > 0pt` with `"avatar size must be a positive absolute length"`.
- `avatar` renders a centered vertical stack: circular clipped box `width: size, height: size, radius: 50%, clip: true, stroke: 1pt + _tint(pal, pal.primary, 55%)` with `set image(width: size, height: size, fit: "cover")` applied around `src`, `name` in bold `sizes.caption` `pal.ink`, and optional `sub` in `sizes.chrome` `pal.text_soft`.
- `avatar_chip` accepts `src` as either `content` or a non-empty `array` where every element has `type(el) == content`; otherwise fails with `"avatar_chip expects content or a nonempty array of content; pass image(\"photo.png\") from your deck"`. Also validates `size` as a positive absolute length.
- `avatar_chip` renders an inline pill box `inset: (x: 8pt, y: 4.5pt), radius: size, fill: pal.paper_bg, stroke: 0.6pt + pal.hairline` containing a horizontal `ltr` avatar stack on the left, overlapping by `-0.2 * size` when multiple with a `1.2pt + pal.paper` ring and `fit: "cover"`, and a left-aligned `name` in bold `sizes.caption` `pal.ink` plus optional `sub` in `sizes.chrome` `pal.text_soft` on the right.

### 4. `term` and `rlink` in `deck.gadgets`

Signatures:

```typst
term(url, body)
rlink(url, body)
```

Behavior:

- Both validate `type(url) == str and url.len() > 0` with messages `"term url must be a nonempty string"` and `"rlink url must be a nonempty string"`.
- `term` wraps `#link(url, ...)` around an inline `box` with `stroke: (bottom: (paint: _tint(pal, pal.primary, 65%), thickness: 0.8pt, dash: "densely-dotted"))`, `outset: (bottom: 1.3pt)`, and `text(fill: _ink_tint(pal, pal.primary, 65%), weight: "bold")[#body]`.
- `rlink` wraps `#link(url, ...)` around `underline(stroke: 0.6pt + _tint(pal, pal.secondary, 62%), offset: 1.8pt, text(fill: _ink_tint(pal, pal.secondary, 68%))[#body])`.

### 5. `hl`, `say`, and `cite_note` in `deck.gadgets`

Signatures:

```typst
hl(body)
say(body, size: sizes.normal)
cite_note(body)
```

Behavior:

- `hl(body)` returns `text(fill: pal.accent_deep, weight: "bold")[#body]`.
- `say(body, size: sizes.normal)` validates `size` as a positive absolute length with `"say size must be a positive absolute length"` and renders `block(width: 100%, above: 8pt, text(size: size, fill: pal.ink)[#body])`.
- `cite_note(body)` renders `block(width: 100%, above: 5pt, text(size: sizes.caption, fill: pal.text_soft)[#text(size: sizes.chrome * 0.8, baseline: -0.8pt, fill: pal.accent_deep)[$triangle.filled.r$] #h(3pt) #body])`.

### 6. `stacked_bar` and `fit_height` in `deck.gadgets`

Signatures:

```typst
stacked_bar(title, ..segments, height: 14pt)
fit_height(target, body)
```

Behavior:

- `stacked_bar` accepts segments either variadically or as a single positional array argument, unwrapping a single array positional argument automatically.
- Validates at least one segment with `"stacked_bar requires at least one segment"`, positive absolute `height` with `"stacked_bar height must be a positive absolute length"`, and for each segment that it is a dictionary containing `"label"` and `"pct"` with numeric `pct > 0` with `"stacked_bar segment pct must be a positive number"`.
- Default segment color when `"color"` is omitted cycles through `pal.primary`, `pal.accent_deep`, `pal.secondary`, and `pal.text_soft`.
- Renders `title` in bold `sizes.caption` `pal.ink`, a proportional `grid` of `rect(width: 100%, height: height, radius: 2pt, fill: col)` cells showing bold `sizes.chrome` `on-color(col)` percentage text when `pct >= 12`, and a swatch legend row in `sizes.chrome` `pal.text_soft`.
- `fit_height(target, body)` validates `type(target) == length and target.em == 0 and target > 0pt` with `"fit_height target must be a positive absolute length"`, measures `body` inside `context`, and scales via `scale(target / m.height * 100%, reflow: true, body)` when `m.height > 0pt`.

### 7. Dialogue module `chat-gadgets` in `lib.typ` and `src/gadgets_chat.typ`

Top-level entrypoint in `lib.typ`:

```typst
#let chat-gadgets(pal, sizes: sizes) = {
  import "src/gadgets_chat.typ": make
  make(pal, sizes: sizes)
}
```

Returned dictionary keys:

- `msg(avatar, body, name: none, me: false)` validates `type(avatar) == content or type(avatar) == function` with `"msg avatar expects content or a character function; pass image(\"avatar.png\") or initials"` and `type(me) == bool`. Returns `(kind: "msg", avatar: avatar, body: body, name: name, me: me)`.
- `chat_sys(body)` returns `(kind: "sys", body: body)`.
- `chat(..items, width: 100%, compact: false, size: auto, avatar-size: auto, reserve: 10%)`:
  - Validates `items.pos().len() > 0` with `"chat requires at least one message"` and that each item is a dictionary with `kind in ("msg", "sys")`.
  - Default `size: auto` resolves to `if compact { sizes.caption } else { sizes.normal }`; explicit `size` must be a positive absolute length.
  - Default `avatar-size: auto` resolves to `if compact { 24pt } else { 30pt }`; explicit `avatar-size` must be a positive absolute length.
  - When `type(m.avatar) == function`, calls `(m.avatar)(size: resolved-avatar-size * 0.86)`; when `content`, sets `image(width: resolved-avatar-size, height: resolved-avatar-size, fit: "cover")` inside a clipped rounded square box with `radius: 4pt, fill: pal.paper_bg, stroke: 0.6pt + pal.hairline`.
  - Palette-safe surfaces use outer container fill `_tint(pal, pal.ink, 5%)` with `0.6pt + pal.hairline` stroke and `radius: 7pt`; `me: true` right bubble fill `_tint(pal, pal.primary, 16%)` with `0.5pt + _tint(pal, pal.primary, 38%)` stroke and right-pointing triangular `polygon` tail; `me: false` left bubble fill `pal.paper_bg` with `0.5pt + pal.hairline` stroke and left-pointing triangular `polygon` tail; `chat_sys` centered pill fill `_tint(pal, pal.ink, 10%)` with `sizes.chrome` `pal.text_soft` text; and sender `name` in `sizes.chrome` `pal.text_soft`.

### 8. `qr_card` in `deck.gadgets`

Signature:

```typst
qr_card(qr, title, url: none, url-label: auto, logo: none, horizontal: false, qr-frame: true)
```

Behavior:

- Validates `type(qr) == content` with `"qr_card expects content; pass qrcode(\"...\") or image(\"qr.svg\") from your deck"`, `logo == none or type(logo) == content` with `"qr_card logo must be content or none"`, and `url == none or (type(url) == str and url.len() > 0)` with `"qr_card url must be a nonempty string or none"`.
- When `qr-frame == true`, wraps `qr` in `box(fill: white, inset: 4pt, radius: 3pt, stroke: 0.5pt + pal.hairline)` so dark-theme slides retain a white QR quiet zone.
- When `url != none` and `url-label == auto`, strips leading `"https://"` or `"http://"` and trailing `"/"` and formats in monospace inside `rlink(url, ...)`; otherwise wraps `rlink(url, url-label)`.
- Outer card uses `block(width: 100%, inset: (x: 12pt, y: 10pt), radius: 5pt, fill: pal.paper_bg, stroke: 0.7pt + pal.hairline)`.
- Vertical mode `horizontal == false` centers `qr`, or a balanced 2-column row of `logo` and `qr` when `logo != none`, followed by bold `title` in `sizes.caption` `pal.ink` and optional clickable URL in `sizes.chrome`.
- Horizontal mode `horizontal == true` places `logo` and `qr` on the left with left-aligned `title` and clickable URL stacked on the right.

### 9. Font configuration in `setup(...)`, `fonts`, templates, and `tests/check.py`

- `setup` in `lib.typ` gains `font: "DejaVu Sans"`:
  ```typst
  #let setup(theme: "academic", primary: none, font: "DejaVu Sans", text-size: 20pt, sizes: (:))
  ```
  Validates `type(font) == str and font.len() > 0 or (type(font) == array and font.len() > 0 and font.all(f => type(f) == str and f.len() > 0))` with message `"font must be a nonempty font name or array of font names"`.
  Passes `font: font` into `apply.with(sizes: scale, font: font)` and includes `font: font` in the returned dictionary. Callers passing `font:` directly to `deck.theme.with(font: ...)` continue to override `setup`'s `font`.
- `fonts` in `src/lib.typ` preserves existing per-theme font dictionaries `academic`, `dark`, `minimal`, `vibrant`, and `brand`, and adds convenience presets:
  - `linux: "DejaVu Sans"`
  - `macos: "Avenir Next"`
  - `cjk_macos: ("Avenir Next", "Hiragino Sans GB")`
- `template/main.typ` and `gallery.typ` pass `font: sys.inputs.at("font", default: "DejaVu Sans")` to `setup(...)`, keeping default builds identical while enabling `--input font="Avenir Next"` on macOS without editing source files.
- `tests/check.py` gains `--font-path`:
  - When `--font-path` is supplied, forwards `--font-path <dir>` to `typst`.
  - When `--font-path` is not supplied and `"DejaVu Sans"` is missing from `typst fonts`, searches common local `DejaVuSans.ttf` directories, including Python's installed `matplotlib/mpl-data/fonts/ttf` and Homebrew font directories, and passes `--font-path` automatically when found while printing a notice. If still unavailable outside `GITHUB_ACTIONS`, raises a clear actionable message suggesting `brew install --cask font-dejavu` or `--font-path`.

## Documentation, gallery, and verification requirements

- `gallery.typ`: add concise demonstration slides covering upgraded `callout`, `compare_table` and `highlight-col`, `avatar` and `avatar_chip`, `term` and `rlink`, `say`, `hl`, and `cite_note`, `stacked_bar` and `fit_height`, `qr_card`, and `chat-gadgets`. Update `docs/gallery.pdf` and the expected gallery page count in `tests/check.py`.
- `tests/regression.typ` and `tests/check.py`: exercise every new component across themes including `dark`, verify `setup(font: ...)`, and add negative compile-error tests for invalid inputs across all new and updated functions.
- `docs/layout-patterns.md`, `docs/style-tokens.md`, `README.md`, and `CHANGELOG.md`: document every new and updated signature, `chat-gadgets`, `setup(font: ...)`, and macOS font setup, keeping all prose clean and direct.

## Left to the builder

- Exact internal file split between `src/gadgets.typ` and an internal helper module such as `src/gadgets_prose.typ`, provided `lib.typ` exports remain clean and `deck.gadgets` exposes the unified dictionary.
- Exact gallery slide grouping and final gallery page count, provided every new component is demonstrated legibly without crowding or page spill across all five themes.
- Minor pixel tuning of padding within `1pt` to `2pt` after visual inspection of compiled gallery pages in all five themes.
