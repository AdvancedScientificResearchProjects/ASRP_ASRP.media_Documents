# Structure and how to read it

[Guide](README.md) · [Русский](NAVIGATION.ru.md) · [Front page](../README.md)

## Where to start

> Scope: the export part of this page describes the <!--n:export_docs-->29<!--/n--> pieces migrated from the platform export (state of 2026-11-20). The <!--n:live_docs-->2<!--/n--> pieces saved from the live site on 2026-12-11, and the full list of <!--n:docs-->31<!--/n-->, are in the [catalog](CATALOG.md).

0. Want the full list of all <!--n:docs-->31<!--/n--> pieces, numbered by date: [CATALOG.md](CATALOG.md); what a piece rests on: [knowledge views](../views/README.md).

1. Know the subject: open [`topics/README.md`](../topics/README.md), pick a topic page, follow the link to a document card.
2. Want everything in one table: [`documents/README.md`](../documents/README.md).
3. Want to read: from the card open `content.en.md` or `content.ru.md`; `index.md` shows both languages on one page.
4. Want provenance: open the document's `metadata.yaml`.

## Folder tree

```
asrp.media-documents/
├── README.md, README.ru.md       # front pages (EN, RU)
├── metadata.yaml                 # machine-readable hub metadata
├── documents/
│   ├── README.md                 # full documents catalog
│   └── <slug>/                   # one folder per piece (<!--n:docs-->31<!--/n-->; <!--n:export_docs-->29<!--/n--> export, <!--n:live_docs-->2<!--/n--> live site)
├── topics/                       # topics index + <!--n:topic_pages-->9<!--/n--> topic pages (export pieces)
├── knowledge/                    # knowledge corner (records)
├── views/                        # knowledge views (generated)
├── guide/                        # these pages (EN + RU) and generated SVG
├── archive/                      # the previous README, byte for byte
├── tools/, tests/                # showcase tooling and the no-loss gate
```

A live-site folder holds `content.en.md`, `content.ru.md`, `meta.yaml` (where and when it was saved, page dates, what was and was not saved) and `raw/` (the page HTML and JSON as fetched); one also holds page screenshots.

## What one document folder holds

| File | What it is |
|---|---|
| `README.md` | summary card: description, source status/type/id, publication and update timestamps, links |
| `content.en.md`, `content.ru.md` | the full body in one language (<!--n:en_bodies-->31<!--/n--> + <!--n:ru_bodies-->31<!--/n--> files, all pieces) |
| `index.md` | English and Russian bodies stacked on one page (<!--n:index_md-->29<!--/n--> files, export pieces) |
| `metadata.yaml` | traceability: `source_id`, `source_status`, `source_type`, `topic_slug`, timestamps, `source_languages_migrated` (language, `content_row_id`), `source_title`, `source_slug`, `images`, `traceability` |
| `images/<name>/metadata.yaml` | image record: source path, size, width and height, `binary_in_export: false`, `checksum: null` (<!--n:image_meta-->36<!--/n--> records, no image files) |

## Reading `metadata.yaml`

- `source_status: todo` or `published` is the platform's status, copied; do not read it as this repository's review state.
- `deleted_at: '1969-12-31T23:00:00.000Z'` appears in all <!--n:export_deleted_epoch-->29<!--/n--> export records; it looks like an empty date written as a Unix epoch value (see [OPEN-QUESTIONS.md](OPEN-QUESTIONS.md)).
- `non_migrated_languages` lists numeric language ids of source rows that were not migrated.
