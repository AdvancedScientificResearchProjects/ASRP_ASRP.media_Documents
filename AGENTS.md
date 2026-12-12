# AGENTS.md — rules for AI agents working in asrp.media-documents

[Front page](README.md) · [CONTRIBUTING.md](CONTRIBUTING.md)

This file is for agents (and people) who change this repository. It is English only: it is an operating contract, not a reader page.

## What this repository is

The editorial archive of ASRP.media: <!--n:docs-->31<!--/n--> published pieces, each as an English and a Russian text, plus a knowledge corner (`knowledge/`, standard asrp-knowledge/1.2, kind content-hub) that records what each piece says and what it rests on. It holds no study, data or results. Mounted in asrp.memory at `sources/knowledge/media-documents`.

## Generated vs maintained files

Never hand-edit a generated file; change its generator and run it.

| Files | Generator | Check |
|---|---|---|
| `guide/assets/hub/*.svg`, `guide/assets/icons/*.svg` | `tools/build_visuals.py` | `python3 tools/build_visuals.py --check` |
| numbers inside number markers (`<!--n:…`), `guide/CATALOG*.md`, the generated block at the end of `metadata.yaml` | `tools/build_pages.py` | `python3 tools/build_pages.py --check` |
| `views/**` (knowledge views, briefs, change feed, `state.json`) | `tools/build_knowledge_views.py` | `python3 tools/build_knowledge_views.py --check` |

Maintained by hand: `README*.md` prose, `guide/*.md` prose (except `CATALOG*`), `SECURITY*`, `CONTRIBUTING*`, this file, `.asrp/*.yaml`, `knowledge/**` records (by the corner process only).

Run order after any change to `documents/` or `knowledge/`: `build_visuals.py` → `build_pages.py` → `build_knowledge_views.py`, then the checks below.

## Frozen files

Every file of tag `pre-showcase-2026-11` (all export folders under `documents/`, `documents/README.md`, `topics/*.md`, `.gitignore`) must stay byte-identical (`tools/verify_no_loss.py` H9/H10). `archive/README_2026-11-19_pre-showcase.md` is never edited. The only recorded exception is the generated block of `metadata.yaml` (`tools/waivers.json`).

## Numbers

Every number shown on a page or picture comes from `tools/facts.py`. Write a number on a page as `<!--n:KEY-->0<!--/n-->` and run `tools/build_pages.py`; keys are listed by `python3 -c "import sys; sys.path.insert(0, 'tools'); import facts; print(sorted(facts.flat(facts.facts())))"`. Never type a count by hand.

## Knowledge corner rules

- Records in `knowledge/` follow the corner process: writer and verifier are different agents; `record_status` is never raised by hand; a retelling (`basis: study-text`) is never `proven`.
- `proven` means the piece really says it, not that it is true. Claims keep their status (proven / stated / open) wherever they are quoted.
- Patents: an application is not a granted patent; never present a patent as the company's (applicants are individuals).
- No personal data, private contacts, secrets, prices or funding details. The only e-mail on pages is `info@asrp.tech`.

## Language

Reader pages are page pairs: `NAME.md` (English) and `NAME.ru.md` (Russian) with equal content and a language switch at the top. No mixing of languages in one sentence, table cell or heading; the passport line (`<!-- asrp.memory:passport -->`) is the one allowed metadata line. Russian text is written, not machine-translated (knowledge records carry `*_ru` fields).

## Checks before you finish

```
python3 -m pytest -q tests
python3 tools/verify_no_loss.py
python3 tools/build_visuals.py --check && python3 tools/build_pages.py --check && python3 tools/build_knowledge_views.py --check
python3 <asrp.memory>/tools/check_knowledge.py .
```

Do not push or merge; the owner merges.
