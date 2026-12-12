# Documents by topic

[Guide](README.md) · [Русский](TOPICS.ru.md) · [Front page](../README.md)

> Scope: this page describes the <!--n:export_docs-->29<!--/n--> pieces migrated from the platform export (state of 2026-11-20). The <!--n:live_docs-->2<!--/n--> pieces saved from the live site on 2026-12-11, and the full list of <!--n:docs-->31<!--/n-->, are in the [catalog](CATALOG.md).

![Topics over time: one mark per piece at its publication month](assets/hub/press-map.en.svg)

The picture shows all pieces; the tables below count the export pieces only.

## The topics

Counts come from `topic_slug` in each `documents/<slug>/metadata.yaml`; every topic has a page in `topics/` that lists its documents.

| Topic | Documents | of which source status `published` | Page |
|---|---:|---:|---|
| Lucid Dreaming | <!--n:export_topics_lucid_dreaming-->10<!--/n--> | <!--n:export_topic_published_lucid_dreaming-->1<!--/n--> | [`topics/lucid-dreaming.md`](../topics/lucid-dreaming.md) |
| Technology and AI | <!--n:export_topics_technology_and_ai-->5<!--/n--> | <!--n:export_topic_published_technology_and_ai-->0<!--/n--> | [`topics/technology-and-ai.md`](../topics/technology-and-ai.md) |
| History and Philosophy | <!--n:export_topics_history_and_philosophy-->4<!--/n--> | <!--n:export_topic_published_history_and_philosophy-->0<!--/n--> | [`topics/history-and-philosophy.md`](../topics/history-and-philosophy.md) |
| Health and Sleep | <!--n:export_topics_health_and_sleep-->3<!--/n--> | <!--n:export_topic_published_health_and_sleep-->0<!--/n--> | [`topics/health-and-sleep.md`](../topics/health-and-sleep.md) |
| BlockJam 2025 | <!--n:export_topics_blockjam_2025-->2<!--/n--> | <!--n:export_topic_published_blockjam_2025-->1<!--/n--> | [`topics/blockjam-2025.md`](../topics/blockjam-2025.md) |
| UAP and Cosmology | <!--n:export_topics_uap_and_cosmology-->2<!--/n--> | <!--n:export_topic_published_uap_and_cosmology-->2<!--/n--> | [`topics/uap-and-cosmology.md`](../topics/uap-and-cosmology.md) |
| Art and Culture | <!--n:export_topics_art_and_culture-->1<!--/n--> | <!--n:export_topic_published_art_and_culture-->0<!--/n--> | [`topics/art-and-culture.md`](../topics/art-and-culture.md) |
| Markets and Web3 | <!--n:export_topics_markets_and_web3-->1<!--/n--> | <!--n:export_topic_published_markets_and_web3-->0<!--/n--> | [`topics/markets-and-web3.md`](../topics/markets-and-web3.md) |
| Research Methods | <!--n:export_topics_research_methods-->1<!--/n--> | <!--n:export_topic_published_research_methods-->0<!--/n--> | [`topics/research-methods.md`](../topics/research-methods.md) |
| **Total** | **<!--n:export_docs-->29<!--/n-->** | **<!--n:published-->4<!--/n-->** | [`topics/README.md`](../topics/README.md) |

## Source type and source status

`source_type` and `source_status` are copied from the platform export. `published` and `todo` are the platform's own values; this repository does not say what `todo` means (see [OPEN-QUESTIONS.md](OPEN-QUESTIONS.md)).

| Source type | `published` | `todo` | Total |
|---|---:|---:|---:|
| `interview` | <!--n:export_type_status_interview_published-->3<!--/n--> | <!--n:export_type_status_interview_todo-->15<!--/n--> | <!--n:interview-->18<!--/n--> |
| `article` | <!--n:export_type_status_article_published-->1<!--/n--> | <!--n:export_type_status_article_todo-->8<!--/n--> | <!--n:article-->9<!--/n--> |
| `research` | <!--n:export_type_status_research_published-->0<!--/n--> | <!--n:export_type_status_research_todo-->2<!--/n--> | <!--n:research-->2<!--/n--> |
| **Total** | **<!--n:published-->4<!--/n-->** | **<!--n:todo-->25<!--/n-->** | **<!--n:export_docs-->29<!--/n-->** |

## Other facts from the metadata

- Every document has an English and a Russian body; the <!--n:index_md-->29<!--/n--> `index.md` pages show both.
- All <!--n:export_docs-->29<!--/n--> records have `active: true`, `premium: false`, `exclusive: false`; `free: true` for <!--n:free_true-->5<!--/n--> of them.
- `publication_date` runs from 2023-03-10 to 2025-12-09 (<!--n:export_years_2023-->20<!--/n--> of the <!--n:export_docs-->29<!--/n--> dates fall in 2023, <!--n:export_years_2024-->3<!--/n--> in 2024, <!--n:export_years_2025-->6<!--/n--> in 2025).
- The full per-document list (title, type, status, topic, languages, source id) is [`documents/README.md`](../documents/README.md); titles are not repeated here.
