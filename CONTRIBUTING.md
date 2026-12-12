<p align="right"><b>English</b> · <a href="CONTRIBUTING.ru.md">Русский</a></p>

[Front page](README.md)

# Contributing

The hub keeps published texts as they are and records what they say. You add or fix; you never rewrite a published text.

## Add a piece

1. Make a folder `documents/<slug>/` (lowercase, hyphens). Put the texts as published in `content.en.md` and `content.ru.md`, unedited.
2. Record where it came from in `meta.yaml`: page URLs (EN, RU), section, titles as printed, dates as printed and from the page data, authors as printed, how it was saved, the date checked. Keep page copies in `raw/` if you have them. No personal contacts.
3. Add its knowledge record through the corner process (`knowledge/documents/<slug>.yaml`, findings in `knowledge/findings/<slug>.yaml`): one agent writes, another verifies. Without a knowledge record the generators stop, by design: genre and topic come from that record.
4. Run the generators and the checks below. The piece then appears in the catalog, the pictures and the views with its number by date.

## Fix something

- **A number looks wrong:** fix the files it is computed from, not the page. Numbers sit in `<!--n:key-->` markers and are written by `tools/build_pages.py`.
- **A picture:** change `tools/build_visuals.py`, never the SVG.
- **A knowledge record:** follow the corner process; a status is never raised by hand.
- **A page:** change the English and the Russian page together; both must say the same.

## Generators and checks

```
python3 tools/build_visuals.py
python3 tools/build_pages.py
python3 tools/build_knowledge_views.py
python3 -m pytest -q tests                                  # no-loss gate, numbers, pictures, views
python3 <asrp.memory>/tools/check_knowledge.py .            # knowledge corner checker
```

Python 3 with PyYAML. Do not loosen a check to make it pass; if a check is wrong, say why in `tools/waivers.json` (for the no-loss gate) or in the commit message.

## Rules that do not bend

- Files of tag `pre-showcase-2026-11` stay byte-identical; `archive/` is never edited.
- An application is not a granted patent. Claims keep their status: proven, stated, open.
- No personal data, secrets, prices. The contact on pages is `info@asrp.tech` only.
- Commit messages: conventional commits (`docs:`, `feat:`, `fix:`, `chore:`). The owner merges.

Agents: read [AGENTS.md](AGENTS.md) first.
