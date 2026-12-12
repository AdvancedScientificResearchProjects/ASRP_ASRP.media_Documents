# Figures

[Guide](README.md) · [Русский](FIGURES.ru.md) · [Front page](../README.md)

**Pictures of the pieces.** The <!--n:image_meta-->36<!--/n--> image records of the export pieces (`documents/*/images/*/metadata.yaml`) describe images of the platform; no image file was in the export (`binary_in_export: false`). The only image files under `documents/` are <!--n:png_files-->3<!--/n--> PNG files in one live-site folder: two page screenshots and one screenshot of a search on a news site, kept as provenance (see that folder's `meta.yaml`). Nothing is withheld for privacy.

**Badges.** The old README showed only shields.io badges (ASRP, Language, Status, Mode, Support); all are kept on the front page.

**Generated pictures.** Made by [`tools/build_visuals.py`](../tools/build_visuals.py) from the files (every number comes from `tools/facts.py`), each with an English and a Russian twin. They use a light canvas, switch to a dark one when the reader's system is dark, and keep an opaque background so they read on both GitHub themes. The build stops if any label does not fit, is under 13 px, leaves the canvas or overlaps another label.

| Figure | What it shows | Where the numbers come from | File |
|---|---|---|---|
| Banner | every piece as a mark on one time line, shaped by genre; pieces per year | dates: `documents/*/metadata.yaml`, `meta.yaml`; genre: `knowledge/documents/*.yaml` | [EN](assets/hub/banner.en.svg) · [RU](assets/hub/banner.ru.svg) |
| Topics over time | one row per topic, one mark per piece at its publication month | the same | [EN](assets/hub/press-map.en.svg) · [RU](assets/hub/press-map.ru.svg) |
| Whose words, and how strong | findings by voice (interviewees, editor, author) and evidence level E0–E4; the cross-piece claims and whether they passed the second check | `knowledge/findings/*.yaml`, `knowledge/claims.yaml` | [EN](assets/hub/voices.en.svg) · [RU](assets/hub/voices.ru.svg) |
| Two languages, piece by piece | English and Russian word counts of every piece, in date order | `documents/*/content.en.md`, `content.ru.md` | [EN](assets/hub/language-pairs.en.svg) · [RU](assets/hub/language-pairs.ru.svg) |
| Navigation icons | icons of the front page and this guide | — | `assets/icons/*.svg` |

Old-README schemas redrawn: none (the old README had badges only). The showcase pictures of 2026-11 (topics ring, bar chart, flow, three layers, folder anatomy) were replaced by the pictures above on 2026-12-12; they remain in the git history.
