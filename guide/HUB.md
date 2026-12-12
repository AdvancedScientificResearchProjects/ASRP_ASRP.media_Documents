# What this hub is

[Guide](README.md) · [Русский](HUB.ru.md) · [Front page](../README.md)

## In one paragraph

`asrp.media-documents` is a **bilingual (EN / RU) navigation hub** for **<!--n:export_docs-->29<!--/n--> migrated ASRP media, SMM, and publication articles** (<!--n:interview-->18<!--/n--> interviews, <!--n:article-->9<!--/n--> articles, <!--n:research-->2<!--/n--> research pieces). It is a media/knowledge catalog, **not** an experimental study. The repository is public.

> Scope: this page describes the <!--n:export_docs-->29<!--/n--> pieces migrated from the platform export (state of 2026-11-20). The <!--n:live_docs-->2<!--/n--> pieces saved from the live site on 2026-12-11, and the full list of <!--n:docs-->31<!--/n-->, are in the [catalog](CATALOG.md).

Since 2026-12-09 the hub also holds a knowledge corner (`knowledge/`) that records what each piece says and what it rests on; its views are in [`views/`](../views/README.md).

## Where the documents came from

- The hub was built from three platform export files, named in `metadata.yaml` (`source_exports`): `documents_202606241032.json`, `documents_content_202606241032.json`, `document_draft_contents_202606241032.json`. They are **not stored here**: `.gitignore` lists `document*_*.json` and `documents*_*.json`. The three source export files are not in this repository.
- The first commit (2026-06-24) is "Build Markdown knowledge hub from exports". On 2026-07-17 a pre-publication template and bilingual `index.md` pages were added in four batches (<!--n:index_md-->29<!--/n--> `index.md` files in total). <!--n:commits_pre-->12<!--/n--> commits in all before the showcase, default branch `main`.
- The platform behind the articles is named in the old README as **ASRP.media (publication platform)**; the link to it is only the `source_id` in each `metadata.yaml`.

## What was migrated and what was not

- Article bodies exist **only in English and Russian** (<!--n:export_docs-->29<!--/n--> + <!--n:export_docs-->29<!--/n--> files, about <!--n:export_words_en-->71,660<!--/n--> and <!--n:export_words_ru-->60,058<!--/n--> whitespace-separated words); other languages of the exports were intentionally not migrated (`non_migrated_languages` in each `metadata.yaml` lists their ids).
- **Image binaries were not in the export.** The <!--n:image_meta-->36<!--/n--> image folders hold metadata only (source path, size, `binary_in_export: false`). There are no pictures in this repository.
- A deleted file in the git history, `migration-skipped.md` (removed in commit `f594ee5`), recorded which platform records were skipped: its summary reads "deleted: 1", "inactive: 76", "no published English/Russian content: 92", "test or placeholder title: 30" (categories overlap), and it lists 101 skipped records by id and title. Read it with `git show f594ee5^:migration-skipped.md`. The same file states the rule: the migration keeps "active, non-deleted documents with English or Russian published content".

## What it is good for

1. Finding an article by topic (<!--n:topics-->9<!--/n--> topics) or by type (interview / article / research).
2. Reading the full text in English or Russian, or both on one page (`index.md`).
3. Tracing a document back to the platform record (`source_id`, timestamps, language rows).

## What it is not

It holds no protocols, datasets, results or patent documents; the old README disclaimer says: "Article content reflects its original authors and publication context; it is presented for documentation and navigation, not as verified scientific claims.". See [CLAIMS.md](CLAIMS.md).

## From the earlier front page

Kept here so that nothing of the earlier front page is lost; these lines describe that page, not the hub today.

Footer of the earlier README: "**Last Updated:** July 2026", "**Status:** The hub actively catalogs 29 migrated bilingual articles across 9 topics.", "**ASRP RESEARCH STANDARD v2.1**".

Data Classification table of the earlier README (a template; the repository does not say which level applies to what, see [OPEN-QUESTIONS.md](OPEN-QUESTIONS.md)):

| Level | Access | Marking | Description |
|---|---|---|---|
| **PUBLIC** | Open | GREEN | General information |
| **RESEARCH** | Team Only | YELLOW | Research data |
| **RESTRICTED** | Core Team | RED | Sensitive analysis |
| **INTERNAL** | Director Only | BLACK | Director-level review only |

The earlier README also said: "Migrated article bodies (`content.en.md` / `content.ru.md`) are **PUBLIC** — they are editorial/educational media content cleared for public reading. Source `metadata.yaml` records export traceability only; it contains no personal data beyond source IDs and publication timestamps."
