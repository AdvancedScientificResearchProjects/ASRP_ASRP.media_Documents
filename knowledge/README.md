# Knowledge corner — media-documents

Machine-readable knowledge of this repository under the ASRP knowledge standard 1.2 (content hub; `rules/knowledge-standard.md` §13 in asrp.memory). It covers the articles and interviews of ASRP.media under `documents/`. The texts stay the canon; this folder records what each text says, what it rests on and how it links to other texts and to ASRP research.

## Contents

| | |
|---|---|
| Document records (`documents/`) | 31 |
| Findings (`findings/`) | 1271 — core 237, raw 1034 |
| Record status | documented 679 · stated 492 · open 100 |
| Basis | own-text 744 · study-text 527 |
| Sources (`sources.yaml`) | 235 (from 237 before merging duplicates) — resolved 94 · probable 50 · unresolved 91 |
| Runs (`runs/`) | extract 16 · semantic 12 · sources 2 |

`manifest.yaml` holds the counts, the map of merged source ids (`source_aliases`) and documents not extracted.
Check: `python3 tools/check_knowledge.py <this repo>` from asrp.memory (0 errors at assembly).

## How it was made

1. **Writers** (agents, one batch per group of documents) read each text and recorded findings with verbatim quotes and line locators, the sources each finding rests on, and one document record (thesis, source base, links).
2. **Independent verifiers** (another agent run, never the writer) checked every finding against its quote with a default-reject rule: a finding passes only if the quote says it, as stated. Failed findings became `open` and `raw`; the strongest passed findings of a document were promoted to `core`.
3. **Identification** runs matched cited works to public records (DOI, PMID, catalogues); unresolved sources carry no guessed identifier.
4. **Assembly** (deterministic script): merged parts, merged duplicate sources, applied mechanical fixes (closed lists, evidence-level caps, `proven`→`stated` for retellings), wrote runs and the manifest, then a privacy sweep.

## What *documented* (stored as `proven`) means here

Two axes. `record_status` says whether the **record** is right; `evidence_level` (E0–E4) says how strong the **claim** is. For `basis: own-text` (the document speaking in its own voice) *documented* means only: the document really says this, as confirmed by a verifier who is not the writer. It does not mean the claim is true: such findings stay at E0–E1, and teachings, opinions and hypotheses stay at E0. A retelling (`study-text`) is never *documented*. The data keeps the value `proven`.

## Known limits

- Sources used by core findings are mostly not appraised (checker warning K15): a content hub retells; appraisal of the named works belongs to the research corners.
- `links_research` targets in other corners resolve only with `check_knowledge.py --corners` (warning K19 here).
- `stated` means the record is checked but the claim rests on a retelling; `open` means the verifier rejected the record — it stays raw, is kept for audit and no document rests on it.
- Personal data, funding, valuation and legal-entity content were removed in a privacy sweep (ids only in the assembly log, outside this repository). Patent records are applications, never granted patents.
- One source and the findings that named a private person were removed in the privacy sweep; ids of the rest are unchanged.
