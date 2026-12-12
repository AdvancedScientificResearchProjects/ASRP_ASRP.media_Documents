<p align="right"><b>English</b> · <a href="SECURITY.ru.md">Русский</a></p>

[Front page](README.md)

# Security

## What this repository holds

Published editorial texts of ASRP.media in English and Russian, their export or page metadata, and a knowledge corner that records what the texts say. It holds no personal data beyond what the published pieces themselves print (names of speakers and bylines), no credentials, no datasets and no unpublished material.

## Reporting a problem

Write to **info@asrp.tech** with the subject "Security: asrp.media-documents". Report, for example: a personal contact or address that slipped into a file; a secret or key; a page copy under `documents/*/raw/` that carries tracking data; a statement on a page that presents an application as a granted patent. Do not open a public issue for personal data; write by e-mail.

## What must never be committed

- personal contacts, home addresses, private messages, identity documents;
- secrets, tokens, keys, passwords;
- prices, funding or valuation figures;
- the platform export files (`documents_*.json`, `document*_*.json`; blocked by `.gitignore`).

The knowledge corner removed personal data, funding, valuation and legal-entity content in a privacy sweep (`knowledge/README.md`, "Known limits").

## Classification

`metadata.yaml` carries `data_classification: INTERNAL`; the repository is public on GitHub and the article texts are published media content. Which applies is an open question for the owner ([guide/OPEN-QUESTIONS.md](guide/OPEN-QUESTIONS.md), question 1). The four-level classification table of the earlier README is kept in [guide/HUB.md](guide/HUB.md#from-the-earlier-front-page).

## Knowledge views and visibility

`.asrp/knowledge-views.yaml` sets `hub_public: true` because the repository is public: the generated views show links to research corners as an id only, never the text of private studies (ADR-0006 D13).
