#!/usr/bin/env python3
"""Compile the installed template, gallery, and regression cases. No test dependencies."""
import argparse
import json
import os
import re
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import tomllib

ROOT = Path(__file__).resolve().parents[1]
THEMES = ("academic", "dark", "minimal", "vibrant", "brand")


def pdf_pages(path):
    """Count page objects in a PDF emitted by Typst."""
    return len(re.findall(rb"/Type\s*/Page\b", path.read_bytes()))


def resolve_font_args(typst_bin, explicit_path):
    """Return --font-path args when DejaVu Sans is absent from system fonts."""
    if explicit_path is not None:
        resolved = explicit_path.resolve()
        assert resolved.is_dir(), f"--font-path is not a directory: {resolved}"
        return ["--font-path", str(resolved)]
    listed = subprocess.run([typst_bin, "fonts"], capture_output=True, text=True, check=True)
    if "DejaVu Sans" in listed.stdout.splitlines():
        return []
    candidates = []
    try:
        import matplotlib  # type: ignore
        candidates.append(Path(matplotlib.__file__).resolve().parent / "mpl-data/fonts/ttf")
    except Exception:
        pass
    for root in (Path(sys.prefix), Path.home() / "anaconda3", Path.home() / "miniconda3",
                 Path("/opt/homebrew"), Path("/usr/local")):
        if root.exists():
            for match in root.glob("lib/python*/site-packages/matplotlib/mpl-data/fonts/ttf/DejaVuSans.ttf"):
                candidates.append(match.parent)
            for match in root.glob("envs/*/lib/python*/site-packages/matplotlib/mpl-data/fonts/ttf/DejaVuSans.ttf"):
                candidates.append(match.parent)
    for folder in candidates:
        if (folder / "DejaVuSans.ttf").is_file():
            print(f"Note: using local DejaVu Sans from {folder}")
            return ["--font-path", str(folder)]
    if os.environ.get("GITHUB_ACTIONS") != "true":
        raise RuntimeError(
            "DejaVu Sans is not installed; run `brew install --cask font-dejavu` or pass `--font-path <dir>`."
        )
    return []


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--typst", default="typst", help="Typst compiler executable")
    parser.add_argument("--output", type=Path, default=ROOT / "previews")
    parser.add_argument("--font-path", type=Path, default=None, help="Extra font directory for Typst")
    args = parser.parse_args()
    font_args = resolve_font_args(args.typst, args.font_path)
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    manifest = tomllib.loads((ROOT / "typst.toml").read_text())
    package = manifest["package"]
    assert "/docs/superpowers/" in package.get("exclude", []), "typst.toml must exclude /docs/superpowers/"
    spec = f'@preview/{package["name"]}:{package["version"]}'

    with tempfile.TemporaryDirectory(prefix="sci-brain-slides-") as tmp:
        tmp = Path(tmp)
        packages = tmp / "packages"
        install = packages / "preview" / package["name"] / package["version"]
        # Copy only what users receive; exclude development files and previews.
        shutil.copytree(ROOT / "src", install / "src")
        shutil.copytree(ROOT / "template", install / "template")
        for name in ("lib.typ", "typst.toml", "README.md", "LICENSE"):
            shutil.copy2(ROOT / name, install / name)

        def run(*command, error=None):
            extra = font_args if command and command[0] in ("compile", "query", "fonts") else []
            result = subprocess.run(
                [args.typst, *map(str, command), *extra, "--package-path", str(packages)],
                capture_output=True, text=True,
            )
            if error is not None:
                assert result.returncode != 0 and error in result.stderr, result.stderr
            else:
                assert result.returncode == 0, result.stderr
                if command[0] != "query":  # query is deprecated after our minimum compiler.
                    assert "warning:" not in result.stderr, result.stderr
            return result.stdout

        deck = tmp / "fresh-deck"
        run("init", spec, deck)
        entry = deck / manifest["template"]["entrypoint"]
        # Compile every runnable Typst example in README.md (skipping `no-run` / `ignore` blocks).
        examples = [
            body for info, body in re.findall(r"```(typ(?:st)?[^\n]*)\n(.*?)\n```", (ROOT / "README.md").read_text(), re.S)
            if "no-run" not in info and "ignore" not in info
        ]
        assert examples, "README must include at least one runnable Typst example"
        for idx, code in enumerate(examples):
            readme = deck / f"readme-{idx}.typ"
            readme.write_text(code)
            run("compile", readme, output / ("readme.pdf" if idx == 0 else f"readme-{idx}.pdf"))
        gallery = deck / "gallery.typ"
        gallery.write_text((ROOT / "gallery.typ").read_text())
        for theme in THEMES:
            starter_pdf = output / f"starter-{theme}.pdf"
            gallery_pdf = output / f"gallery-{theme}.pdf"
            run("compile", "--input", f"theme={theme}", entry, starter_pdf)
            run("compile", "--input", f"theme={theme}", gallery, gallery_pdf)
            for source, pdf, expected in ((entry, starter_pdf, 6), (gallery, gallery_pdf, 50)):
                count = pdf_pages(pdf)
                assert count == expected, f"{theme} {source.name}: expected {expected} pages, got {count}"
            print(f"PASS {theme}: initialized starter + full gallery")

        # The shorter starter must retain six pages at each supported example size.
        for size in (22, 24):
            for theme in THEMES:
                starter_pdf = output / f"starter-{theme}-{size}pt.pdf"
                run("compile", "--input", f"text-size={size}", "--input", f"theme={theme}",
                    entry, starter_pdf)
                count = pdf_pages(starter_pdf)
                assert count == 6, f"{size}pt {theme} starter spilled onto {count} pages"
        typography = deck / "typography.typ"
        shutil.copy2(ROOT / "tests/typography.typ", typography)
        run("compile", typography, output / "typography.pdf")
        observed = json.loads(run("query", typography, "metadata", "--field", "value"))
        assert set(value for value in observed if isinstance(value, str)) == {
            "Cover", "Subtitle", "Author", "Institution", "Heading", "Body", "Caption",
            "Theory", "Emphasis", "Kicker", "Punch", "Focus", "Footer",
        }
        print("PASS configurable typography; six-page starter fits at 20, 22, and 24pt")

        vibrant = deck / "vibrant.typ"
        shutil.copy2(ROOT / "tests/vibrant.typ", vibrant)
        vibrant_pdf = output / "vibrant-regression.pdf"
        run("compile", vibrant, vibrant_pdf)
        assert pdf_pages(vibrant_pdf) == 6, "vibrant cover, section, reveals, or focus spilled"
        observed = json.loads(run("query", vibrant, "metadata", "--field", "value"))
        values = [value for value in observed if isinstance(value, str)]
        assert values.count("Teal title bar") == 2, values
        assert values.count("Body at 24 pt") == 2, values
        assert "Override date" in values and "2030-01-02" in values, values
        assert "ORIGINAL" not in values, values
        print("PASS vibrant: white headings, configured sizes, covers, section, reveals, focus")

        (deck / "user-figure.svg").write_text(
            '<svg xmlns="http://www.w3.org/2000/svg" width="160" height="100">'
            '<rect width="160" height="100" fill="#7c5fdc"/>'
            '<circle cx="80" cy="50" r="24" fill="white"/></svg>'
        )
        regression = deck / "regression.typ"
        regression.write_text((ROOT / "tests/regression.typ").read_text())
        regression_pdf = output / "regression.pdf"
        run("compile", regression, regression_pdf)
        count = pdf_pages(regression_pdf)
        assert count == 14, f"regression: expected 14 pages, got {count}"
        observed = json.loads(run("query", regression, "metadata", "--field", "value"))
        values = [value for value in observed if isinstance(value, str)]
        assert values == ["Override date", "2 min", "2 min", "5 min", "2030-01-02"], values
        test = deck / "errors.typ"
        preamble = f'#import "{spec}": *\n'
        run("compile", "--input", "font=DejaVu Sans Mono", entry, tmp / "starter-mono.pdf")
        font_override = deck / "font-override.typ"
        font_override.write_text(
            preamble
            + '#let d = setup(font: "DejaVu Sans Mono")\n'
            + '#show text: it => context { if it.text == "Check" { assert(lower(text.font) == "dejavu sans") }; it }\n'
            + '#show: d.theme.with(font: "DejaVu Sans")\n== Slide\nCheck\n'
        )
        run("compile", font_override, tmp / "font-override.pdf")
        for code, message in (
            ('#let d = setup(theme: "missing")', "theme must be"),
            ('#let d = setup(font: "")', "font must be"),
            ('#let d = setup(font: ())', "font must be"),
            ('#let d = setup(font: ("DejaVu Sans", ""))', "font must be"),
            ('#let (conclusion_grid,) = gadgets(palettes.academic)\n#conclusion_grid(highlight: 0)', "conclusion_grid highlight must be"),
            ('#let d = setup(text-size: 0pt)', "text-size must be"),
            ('#let d = setup(text-size: 1em)', "text-size must be"),
            ('#let d = setup(sizes: (caption: -1pt))', "sizes.caption must be"),
            ('#let d = setup(sizes: (body: 24pt))', "unknown size token"),
            ('#let d = setup(primary: red)', "primary requires"),
            ('#let (portrait,) = gadgets(palettes.academic)\n#portrait("user-figure.svg", [Name])', "portrait expects content"),
            ('#let (clip_image,) = gadgets(palettes.academic)\n#clip_image("user-figure.svg")', "clip_image expects content"),
            ('#let (toc,) = gadgets(palettes.academic)\n#toc(columns: 0)', "toc columns must be"),
            ('#let (data_table,) = gadgets(palettes.academic)\n#data_table()', "data_table requires"),
            ('#let (data_table,) = gadgets(palettes.academic)\n#data_table(("A", "B"), ("one",))', "same number of cells"),
            ('#let (pacing,) = gadgets(palettes.academic)\n#pacing(-1)', "pacing minutes must be"),
            ('#let (callout,) = gadgets(palettes.academic)\n#callout([T], [B], color: "red")', "callout color must be"),
            ('#let (callout,) = gadgets(palettes.academic)\n#callout([T], [B], size: 1em)', "callout size must be"),
            ('#let (data_table,) = gadgets(palettes.academic)\n#data_table(("A", "B"), ("1", "2"), highlight-col: 2)', "data_table highlight-col must be"),
            ('#let (compare_table,) = gadgets(palettes.academic)\n#compare_table()', "compare_table requires"),
            ('#let (compare_table,) = gadgets(palettes.academic)\n#compare_table(("A", "B"), ("1",))', "compare_table rows must have"),
            ('#let (compare_table,) = gadgets(palettes.academic)\n#compare_table(("A", "B"), ("1", "2"), columns: (1fr,))', "compare_table columns must match"),
            ('#let (compare_table,) = gadgets(palettes.academic)\n#compare_table(("A", "B"), ("1", "2"), highlight-col: -1)', "compare_table highlight-col must be"),
            ('#let (compare_table,) = gadgets(palettes.academic)\n#compare_table(("A", "B"), ("1", "2"), size: 1em)', "compare_table size must be"),
            ('#let (avatar,) = gadgets(palettes.academic)\n#avatar("user-figure.svg", [N])', "avatar expects content"),
            ('#let (avatar,) = gadgets(palettes.academic)\n#avatar([], [N], size: 1em)', "avatar size must be"),
            ('#let (avatar_chip,) = gadgets(palettes.academic)\n#avatar_chip("user-figure.svg", [N])', "avatar_chip expects content"),
            ('#let (avatar_chip,) = gadgets(palettes.academic)\n#avatar_chip((), [N])', "avatar_chip expects content"),
            ('#let (avatar_chip,) = gadgets(palettes.academic)\n#avatar_chip(("bad",), [N])', "avatar_chip expects content"),
            ('#let (term,) = gadgets(palettes.academic)\n#term("", [X])', "term url must be"),
            ('#let (rlink,) = gadgets(palettes.academic)\n#rlink("", [X])', "rlink url must be"),
            ('#let (say,) = gadgets(palettes.academic)\n#say([X], size: 1em)', "say size must be"),
            ('#let (stacked_bar,) = gadgets(palettes.academic)\n#stacked_bar([T])', "stacked_bar requires"),
            ('#let (stacked_bar,) = gadgets(palettes.academic)\n#stacked_bar([T], (label: [A], pct: 0))', "stacked_bar segment pct must be"),
            ('#let (stacked_bar,) = gadgets(palettes.academic)\n#stacked_bar([T], (label: [A], pct: 50), height: 1em)', "stacked_bar height must be"),
            ('#let (fit_height,) = gadgets(palettes.academic)\n#fit_height(2em, [X])', "fit_height target must be"),
            ('#let (qr_card,) = gadgets(palettes.academic)\n#qr_card("qr.svg", [T])', "qr_card expects content"),
            ('#let (qr_card,) = gadgets(palettes.academic)\n#qr_card([], [T], logo: "logo.svg")', "qr_card logo must be"),
            ('#let (qr_card,) = gadgets(palettes.academic)\n#qr_card([], [T], url: "")', "qr_card url must be"),
            ('#let (chat,) = chat-gadgets(palettes.academic)\n#chat()', "chat requires at least one message"),
            ('#let (chat,) = chat-gadgets(palettes.academic)\n#chat("bad")', "chat items must be"),
            ('#let (msg,) = chat-gadgets(palettes.academic)\n#msg("avatar.png", [Hi])', "msg avatar expects content"),
            ('#let (chat, msg) = chat-gadgets(palettes.academic)\n#chat(msg([A], [Hi]), size: 1em)', "chat size must be"),
            ('#let (chat, msg) = chat-gadgets(palettes.academic)\n#chat(msg([A], [Hi]), avatar-size: 1em)', "chat avatar-size must be"),
        ):
            test.write_text(preamble + code)
            run("compile", test, tmp / "error.pdf", error=message)
        test.write_text(preamble + '#let (toc,) = gadgets(palettes.academic)\n#toc(columns: 4)')
        run("compile", test, tmp / "empty-outline.pdf")
        run("compile", "--format", "png", "--pages", "1", "--ppi", "160", entry, output / "cover.png")
        print("PASS custom brand, image boundary, long titles, narrow hero, sparse/empty outlines, invalid inputs")


if __name__ == "__main__":
    main()
