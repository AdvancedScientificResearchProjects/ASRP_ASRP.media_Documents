# Knowledge corner — media-documents

Machine-readable knowledge of this repository under the ASRP knowledge standard 1.2 (content hub; `rules/knowledge-standard.md` §13 in asrp.memory). It covers the articles and interviews of ASRP.media under `documents/`. The texts stay the canon; this folder records what each text says, what it rests on and how it links to other texts and to ASRP research.

## Contents

| | |
|---|---|
| Document records (`documents/`) | <!--n:corner_documents-->31<!--/n--> |
| Findings (`findings/`) | <!--n:corner_findings-->1280<!--/n--> — core <!--n:corner_core-->239<!--/n-->, raw <!--n:corner_raw-->1041<!--/n--> |
| Record status | proven <!--n:corner_record_status_proven-->688<!--/n--> · stated <!--n:corner_record_status_stated-->492<!--/n--> · open <!--n:corner_record_status_open-->100<!--/n--> |
| Basis | own-text <!--n:corner_basis_own_text-->753<!--/n--> · study-text <!--n:corner_basis_study_text-->527<!--/n--> |
| Sources (`sources.yaml`) | <!--n:corner_sources-->235<!--/n--> (from 237 before merging duplicates, per `manifest.yaml`) — resolved <!--n:corner_sources_resolution_resolved-->70<!--/n--> · probable <!--n:corner_sources_resolution_probable-->32<!--/n--> · unresolved <!--n:corner_sources_resolution_unresolved-->133<!--/n--> |
| Runs (`runs/`) | <!--n:corner_runs-->30<!--/n--> files |
| Hub claims (`claims.yaml`) | <!--n:corner_claims-->46<!--/n--> — passed the verifier <!--n:corner_claims_pass-->29<!--/n--> · failed (open) <!--n:corner_claims_fail-->17<!--/n--> |

Counts in this table are computed from the record files by `tools/build_pages.py` (never typed); `tests/test_hub.py` checks them against `manifest.yaml`. Readable views of this corner: [`views/`](../views/README.md). `manifest.yaml` holds the assembly counts, the map of merged source ids (`source_aliases`) and documents not extracted.
Check: `python3 tools/check_knowledge.py <this repo>` from asrp.memory (0 errors at assembly).

## How it was made

1. **Writers** (agents, one batch per group of documents) read each text and recorded findings with verbatim quotes and line locators, the sources each finding rests on, and one document record (thesis, source base, links).
2. **Independent verifiers** (another agent run, never the writer) checked every finding against its quote with a default-reject rule: a finding passes only if the quote says it, as stated. Failed findings became `open` and `raw`; the strongest passed findings of a document were promoted to `core`.
3. **Identification** runs matched cited works to public records (DOI, PMID, catalogues); unresolved sources carry no guessed identifier.
4. **Assembly** (deterministic script): merged parts, merged duplicate sources, applied mechanical fixes (closed lists, evidence-level caps, `proven`→`stated` for retellings), wrote runs and the manifest, then a privacy sweep.

## What `proven` means here

Two axes. `record_status` says whether the **record** is right; `evidence_level` (E0–E4) says how strong the **claim** is. For `basis: own-text` (the document speaking in its own voice) `proven` means only: the document really says this, as confirmed by a verifier who is not the writer. It does not mean the claim is true: such findings stay at E0–E1, and teachings, opinions and hypotheses stay at E0. A retelling (`study-text`) is never `proven`.

## Known limits

- Sources used by core findings are mostly not appraised (checker warning K15): a content hub retells; appraisal of the named works belongs to the research corners.
- `links_research` targets in other corners resolve only with `check_knowledge.py --corners` (warning K19 here).
- `stated` means the record is checked but the claim rests on a retelling; `open` means the verifier rejected the record — it stays raw, is kept for audit and no document rests on it.
- Personal data, funding, valuation and legal-entity content were removed in a privacy sweep (ids only in the assembly log, outside this repository). Patent records are applications, never granted patents.
- One source and the findings that named a private person were removed in the privacy sweep; ids of the rest are unchanged.
