# Checking on a phone: what to open and what to look at

[Guide](../README.md) · [Русский](PHONE_CHECK.ru.md)

The automated check (`tools/mobile_audit.py`) draws pages in a browser at 390 px width. It does not replace a real phone or the GitHub app. This page is a short list for a person with a phone in hand. It takes about 10 minutes.

## Where to look

Check both ways; they show pages differently:

1. The phone's browser, github.com.
2. The GitHub app.

In each, the light and the dark theme.

## What to open

1. The root `README.md`: the banner, the topics bars, the document folder and the three layers.
2. `guide/CATALOG.md`: the time line, the press map, the two-language and the voices pictures; the piece lists are two-column tables now.
3. `guide/views/README.md`: the evidence map (two columns), hub claims, contradictions and links (lists, not tables).
4. One brief under `guide/views/briefs/`: "What it rests on" is a list.
5. `guide/HUB.md` and `guide/CLAIMS.md`: one diagram each.
6. Any of them in Russian, for comparison.

## What to look at

- **Figures.** The portrait variant (`NAME-mobile.<lang>.svg`) opens, not a shrunken desktop one. Small text reads without zooming. Nothing is cut off at the edges.
- **Tables.** None of the generated pages runs off the right edge of the screen.
- **Folded blocks.** The "Figure description" line opens on a tap and shows the text of the figure.
- **Links.** The contents line at the top of the catalog and of the knowledge views leads where it should.
- **Themes.** On the light theme the dark figures look tidy; on the dark theme they do not merge with the page.

## Known in advance

- The pages written at the showcase (`README.md`, `README.ru.md`, `guide/*.md`) keep their tables and code blocks as they were; a few of them scroll sideways on a phone (see the automated report). Only the picture markup and the figure descriptions were added there.
- The banner and the hub ring are animated (moving dashes) and do not stop.
- Find-in-page does not find text inside a folded block until the block is opened.

## How to report a problem

A screenshot and three facts: the page, the way of viewing (browser or app), the theme. That is enough to reproduce it.

Automated report: [mobile_audit.md](mobile_audit.md).
