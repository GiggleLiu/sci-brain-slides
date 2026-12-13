#import "@preview/sci-brain-slides:0.2.0": *

#let deck = setup(theme: "vibrant", text-size: 24pt,
  sizes: (large: 28pt, chrome: 12pt))
// Check rendered text, including repeated headers, rather than theme internals.
#show text: it => context {
  if it.text == "Teal title bar" {
    assert(text.fill == rgb("#ffffff"), message: "vibrant headings must be white on the teal bar")
    assert(text.size == 28pt, message: "vibrant headers must honor sizes.large")
    metadata(it.text)
  }
  if it.text == "Body at 24 pt" {
    assert(text.size == 24pt)
    metadata(it.text)
  }
  if it.text in ("ORIGINAL", "Override date", "2030-01-02", "Footer") { metadata(it.text) }
  it
}
#show: deck.theme.with(footer: [Footer], config-info(
  title: [Vibrant retains its teal title bars], subtitle: [Metropolis frame],
  author: [Author], institution: [Institute], date: [ORIGINAL]),
  config-common(datetime-format: "[year]-[month]-[day]"))
#title-slide(date: [Override date])

= A section

== Teal title bar
Body at 24 pt
#pause
The second step retains its title bar and slide number.

#focus-slide[One centered takeaway]

#title-slide(title: [Datetime override], subtitle: none,
  date: datetime(year: 2030, month: 1, day: 2))
