// sci-brain-slides . prose, link, attribution, and breakdown gadgets
// ===================================================================
// Pure-Typst talk helpers merged into `gadgets(pal, sizes: ...)` so every
// scientific deck gets prose comparison tables, semantic links, co-author
// attribution, bottom takeaways, stacked bars, and QR frames with zero
// external package dependencies.

#import "scale.typ": sizes as default-sizes
#import "palettes/brand.typ": on-color

// Soft fill: mix `k` of colour `c` into the palette's paper (light + dark safe).
#let _tint(pal, c, k) = color.mix((c, k), (pal.paper, 100% - k))

// Foreground tint: mix `k` of colour `c` into the palette's ink.
#let _ink_tint(pal, c, k) = color.mix((c, k), (pal.ink, 100% - k))

// Positive absolute length check (rejects relative `em` lengths so nested scales never compound).
#let _valid_len(x) = type(x) == length and x.em == 0 and x > 0pt

#let make(pal, sizes: default-sizes) = {
  let tint = _tint.with(pal)
  let ink-tint = _ink_tint.with(pal)

  (
    "compare_table": (
      ..rows,
      columns: auto,
      align: left + horizon,
      highlight: (),
      highlight-col: none,
      stripe: true,
      size: sizes.normal,
    ) => {
      let all = rows.pos()
      assert(all.len() > 0 and all.first().len() > 0, message: "compare_table requires a nonempty header row")
      let head = all.first()
      let body = all.slice(1)
      let ncols = head.len()
      assert(all.all(row => row.len() == ncols), message: "compare_table rows must have the same number of cells")
      assert(columns == auto or (type(columns) == array and columns.len() == ncols),
        message: "compare_table columns must match the number of table columns")
      assert(highlight-col == none or (type(highlight-col) == int and highlight-col >= 0 and highlight-col < ncols),
        message: "compare_table highlight-col must be a valid zero-based column index")
      assert(_valid_len(size), message: "compare_table size must be a positive absolute length")
      let cols = if columns == auto { (1fr,) * ncols } else { columns }
      set par(leading: 0.48em)
      table(
        columns: cols,
        align: align,
        inset: (x: 8pt, y: 6.5pt),
        stroke: (x, y) => (
          bottom: if y == 0 { 1.1pt + pal.ink } else { 0.5pt + pal.hairline },
          top: 0pt, left: 0pt, right: 0pt,
        ),
        fill: (x, y) => if y == 0 { pal.paper_bg }
          else if highlight-col != none and x == highlight-col { tint(pal.primary, 11%) }
          else if (y - 1) in highlight { tint(pal.accent_deep, 11%) }
          else if stripe and calc.odd(y - 1) { tint(pal.paper_bg, 55%) }
          else { none },
        table.header(..head.map(h => text(size: size, weight: "bold", fill: pal.ink)[#h])),
        ..body.enumerate().map(((i, r)) => {
          let row-emph = i in highlight
          r.enumerate().map(((j, cell)) => {
            let col-emph = highlight-col != none and j == highlight-col
            if row-emph {
              text(size: size, weight: "bold", fill: pal.accent_deep)[#cell]
            } else if col-emph {
              text(size: size, weight: "bold", fill: ink-tint(pal.primary, 65%))[#cell]
            } else if j == 0 {
              text(size: size, weight: "bold", fill: pal.ink)[#cell]
            } else {
              text(size: size, fill: pal.text)[#cell]
            }
          })
        }).flatten(),
      )
    },
  )
}
