#import "@preview/sci-brain-slides:0.1.0": *

#let deck = setup(theme: "brand", primary: rgb("#fff0a0"))
#let pal = deck.palette
#let (toc, portrait, clip_image, badge, callout, theorem, pacing, data_table, compare_table,
      avatar, avatar_chip, term, rlink, hl, say, cite_note, stacked_bar, fit_height, qr_card) = deck.gadgets
#let (hero, punch) = deck.layouts
#assert(pal.on_primary == black)
#assert(brand-palette(rgb("#101010")).on_primary == white)
#assert(pal.ink != pal.primary)
#assert(setup(theme: "dark").palette.paper == rgb("#1b2138"))

// Observe rendered values without depending on the component's internal state.
#show text: it => context {
  if it.text in ("ORIGINAL", "Override date", "2030-01-02") or it.text.ends-with(" min") {
    metadata(it.text)
  }
  if it.text == "AI-DARK-AV" {
    assert(text.fill == palettes.dark.ink, message: "chat text avatar must use palette ink")
    assert(text.size == deck.sizes.chrome, message: "chat text avatar must use sizes.chrome")
  }
  it
}

#show: deck.theme.with(footer: [Package boundary and layout checks],
  config-info(title: [A title that wraps across two lines without colliding with the author],
    subtitle: [A subtitle with enough detail to exercise wrapping],
    author: [First Author, Second Author], institution: [Institute], date: [ORIGINAL]), config-common(datetime-format: "[year]-[month]-[day]"))
#title-slide(date: [Override date])

// An empty outline and more columns than sections must both be legal.
== Outline with unused columns
#toc(columns: 4)

= One section

== A longer slide heading should wrap cleanly while keeping clear space above the body
#callout([Boundary marker], [This body must remain below the header rule.])
#v(16pt)
#theorem[Dark text must stay readable on a light brand palette.]

== User-owned image files
#grid(columns: (1fr, 1fr), gutter: 24pt,
  portrait(image("user-figure.svg"), [A local image]),
  clip_image(image("user-figure.svg"), width: 160pt, top: 5pt, bottom: 5pt),
)
#v(20pt)
#badge([Light fill], fill: rgb("#ffffee"))
#h(14pt)
#badge([Dark fill], fill: rgb("#111122"))

== A hero inside a narrow container
#block(width: 45%)[#hero[#punch([4×], [lower uncertainty])]]


== Timing counts slides, not reveals
#pacing(2)
First step.
#pause
Second step.

== The next slide adds three minutes
#pacing(3)
The cumulative time is five minutes.

#title-slide(title: [A datetime override], subtitle: none,
  date: datetime(year: 2030, month: 1, day: 2))

== Upgraded callouts and comparison tables
#let dark_callout = setup(theme: "dark").gadgets.callout
#grid(columns: (1fr, 1fr, 1fr), gutter: 8pt,
  callout([Primary card], [- Item one\ - Item two], kind: "primary", compact: true, size: 15pt),
  callout([Custom color], [Secondary framing], color: rgb("#1d4ed8"), compact: true, size: 15pt),
  block(fill: palettes.dark.paper, inset: 4pt, radius: 4pt,
    dark_callout([Dark card], [Readable tint], kind: "secondary", compact: true, size: 15pt)),
)
#v(6pt)
#data_table(("Metric", "Base", "New"), ("Err", "180x", "1x"), highlight: (0,), highlight-col: 2)
#v(6pt)
#compare_table(
  ([Observable], [Legacy], [Target]),
  ([Lines], [CSV lookup], [Ab initio]),
  ([Pairs], [Diverges], [Non-perturbative]),
  columns: (1fr, 1.5fr, 1.2fr),
  highlight-col: 2,
  highlight: (1,),
  size: 15pt,
)

== Avatars, semantic links, and takeaways
#let dg = setup(theme: "dark").gadgets
#grid(columns: (auto, auto, auto), gutter: 12pt, align: horizon,
  avatar(image("user-figure.svg"), [H. Shinaoka], sub: [tenferro-rs], size: 32pt),
  avatar_chip(image("user-figure.svg"), [Lei Wang], sub: [IOP-CAS], size: 26pt),
  avatar_chip((image("user-figure.svg"), image("user-figure.svg")), [X. Wang & X. Gao], size: 26pt),
)
#v(10pt)
Check #term("https://example.org/concept", [Mechanism design]) in #rlink("https://arxiv.org/abs/2507.09089", [Becker et al.])
#context {
  let plain-h = measure(block(width: 270pt)[Wrap check: #text(weight: "bold")[quantum gauge theory] here.]).height
  let term-h = measure(block(width: 270pt)[Wrap check: #term("https://example.org", [quantum gauge theory]) here.]).height
  assert(term-h - plain-h < 4pt, message: "term must wrap inline across lines instead of forcing a box break")
}
#v(6pt)
#block(fill: palettes.dark.paper, inset: 8pt, radius: 4pt)[
  #(dg.term)("https://example.org/dark", [Dark concept]) · #(dg.rlink)("https://example.org/ref", [Dark ref])
]
#say(size: 16pt)[One takeaway with #hl[accent bold] text.]
#cite_note[Source: NIST ASD.]

== Stacked bars, height fitting, and QR cards
#grid(columns: (1.1fr, 1fr), gutter: 14pt,
  [
    #stacked_bar([Five-way cycle (sum 101)],
      (label: [A], pct: 36), (label: [B], pct: 48), (label: [C], pct: 10), (label: [D], pct: 4), (label: [E], pct: 3),
      height: 12pt)
    #stacked_bar([Array form], ((label: [Pass], pct: 80, color: pal.success), (label: [Fail], pct: 20, color: pal.warning)), height: 12pt)
    #fit_height(38pt, rect(width: 110pt, height: 80pt, fill: pal.primary))
  ],
  [
    #qr_card(rect(width: 34pt, height: 34pt, fill: black), [Live WASM],
      url: "https://example.org/demo/", logo: image("user-figure.svg", width: 30pt))
    #v(4pt)
    #block(fill: palettes.dark.paper, inset: 4pt, radius: 4pt,
      (dg.qr_card)(rect(width: 24pt, height: 24pt, fill: black), [HTTP + label],
        url: "http://example.org", horizontal: true))
    #v(4pt)
    #qr_card(rect(width: 22pt, height: 22pt, fill: black), [Custom label],
      url: "https://example.org", url-label: [docs], horizontal: true, qr-frame: false)
    #assert(type(qr_card(rect(width: 10pt, height: 10pt), [No URL], url: none)) == content)
  ],
)

== Dialogue bubbles via chat-gadgets
#let (chat, msg, chat_sys) = chat-gadgets(pal, sizes: deck.sizes)
#let dchat = chat-gadgets(setup(theme: "dark").palette, sizes: deck.sizes)
#assert(type(sys.inputs) == dictionary)
#grid(columns: (1fr, 1fr), gutter: 14pt,
  chat(
    chat_sys[Stage 1],
    msg(image("user-figure.svg"), name: [You], me: true)[Prompt text],
    msg((size: 20pt) => rect(width: size, height: size, fill: pal.primary), name: [Agent])[Reply text],
  ),
  block(fill: palettes.dark.paper, inset: 8pt, radius: 5pt,
    (dchat.chat)(compact: true, (dchat.chat_sys)[Audit], (dchat.msg)([AI-DARK-AV], [Verified]))),
)
