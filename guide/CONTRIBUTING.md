<p align="right"><b>English</b> · <a href="CONTRIBUTING.ru.md">Русский</a></p>

[Guide](README.md) · [Front page](../README.md)

# Contributing

The hub keeps published texts as they are and records what they say. You add or fix; you never rewrite a published text.

## Add a piece

1. Make a folder `documents/<slug>/` (lowercase, hyphens). Put the texts as published in `content.en.md` and `content.ru.md`, unedited.
2. Record where it came from in `meta.yaml`: page URLs (EN, RU), section, titles as printed, dates as printed and from the page data, authors as printed, how it was saved, the date checked. Keep page copies in `raw/` if you have them. No personal contacts.
3. Add its knowledge record through the corner process (`knowledge/documents/<slug>.yaml`, findings in `knowledge/findings/<slug>.yaml`): one agent writes, another verifies. Without a knowledge record the generators stop, by design: genre and topic come from that record.
4. Run the generators and the checks below. The piece then appears in the [catalog](CATALOG.md), the pictures and the [knowledge views](views/README.md) with its number by date.

## Fix something

- **A number looks wrong:** fix the files it is computed from, not the page.
- **A picture:** change the generator (`tools/build_visuals.py` for the showcase pictures, `tools/build_hub_visuals.py` for the pictures of all pieces), never the SVG. Each picture has a phone twin `NAME-mobile.<lang>.svg` drawn by the same generator; `tools/mobile_pictures.py` offers it on pages and adds the folded figure description ([phone checklist](qa/PHONE_CHECK.md)).
- **A knowledge record:** follow the corner process; a status is never raised by hand.
- **A page:** change the English and the Russian page together; both must say the same.

## Generators and checks

```
python3 tools/build_visuals.py
python3 tools/build_hub_visuals.py
python3 tools/build_hub_pages.py
python3 tools/build_knowledge_views.py
python3 tools/mobile_pictures.py
python3 tools/verify_no_loss.py
python3 -I -m unittest discover -s tests -v
```

Python 3 with PyYAML. Do not loosen a check to make it pass; if a check is wrong, say why in `tools/waivers.json` (for the no-loss gate) or in the commit message.

## Rules that do not bend

- Files of tag `pre-showcase-2026-11` stay byte-identical; `archive/` is never edited. New files go under `guide/`, `tools/` or `tests/`.
- An application is not a granted patent. Claims keep their status: proven, stated, open.
- No personal data, secrets, prices. The contact on pages is `info@asrp.tech` only.
- Commit messages: conventional commits (`docs:`, `feat:`, `fix:`, `chore:`). The owner merges.
