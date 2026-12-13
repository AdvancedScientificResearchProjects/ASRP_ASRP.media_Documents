#!/usr/bin/env python3
"""Facts about every piece of this hub and its knowledge corner, computed from files (PyYAML required).

    python3 tools/hub_facts.py        # prints the facts as JSON (without the per-piece list)

tools/facts.py describes the showcase as it was built: the documents migrated from the platform export (folders
with metadata.yaml). This module covers what came after: every folder under documents/ (export folders and the
folders saved later from the live site, which carry meta.yaml) and the knowledge corner under knowledge/. Genre,
topic and titles of a piece come from its knowledge record knowledge/documents/<slug>.yaml, so both kinds of folder
are counted the same way. Content files are only read, never written. Used by tools/build_hub_visuals.py,
tools/build_hub_pages.py and tools/build_knowledge_views.py.
"""
import glob
import json
import os
import re
import sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from facts import ROOT, read, scalar


class Yaml12(yaml.SafeLoader):
    """Only true/false are booleans: yes/no stay strings, as the knowledge schemas expect; dates stay strings."""


Yaml12.yaml_implicit_resolvers = {k: [(t, r) for t, r in v if t not in ("tag:yaml.org,2002:bool", "tag:yaml.org,2002:timestamp")]
                                  for k, v in yaml.SafeLoader.yaml_implicit_resolvers.items()}
Yaml12.add_implicit_resolver("tag:yaml.org,2002:bool", re.compile(r"^(?:true|True|TRUE|false|False|FALSE)$"), list("tTfF"))


def load(p):
    return yaml.load(read(p), Loader=Yaml12)


def words(rel):
    p = os.path.join(ROOT, rel)
    return len(open(p, encoding="utf-8").read().split()) if os.path.exists(p) else 0


def count(xs):
    c = {}
    for x in xs:
        c[x] = c.get(x, 0) + 1
    return dict(sorted(c.items(), key=lambda kv: (-kv[1], str(kv[0]))))


def pieces():
    """One dict per document folder, sorted by publication date then slug."""
    out = []
    for s in sorted(d for d in os.listdir(os.path.join(ROOT, "documents")) if os.path.isdir(os.path.join(ROOT, "documents", d))):
        base = "documents/%s/" % s
        if os.path.exists(os.path.join(ROOT, base + "metadata.yaml")):
            kind, date = "export", scalar(read(base + "metadata.yaml"), "publication_date")
        elif os.path.exists(os.path.join(ROOT, base + "meta.yaml")):
            kind, date = "live-site", scalar(read(base + "meta.yaml"), "date_api_publishDate")
        else:
            raise SystemExit("document folder without metadata.yaml or meta.yaml: " + base)
        rec = "knowledge/documents/%s.yaml" % s
        if not os.path.exists(os.path.join(ROOT, rec)):
            raise SystemExit("document folder without a knowledge record: " + rec)
        d = load(rec)["document"]
        if d["path"] != "documents/" + s:
            raise SystemExit("knowledge record path mismatch: %s -> %s" % (rec, d["path"]))
        caption = kind == "live-site" and "body_on_page:" in read(base + "meta.yaml")
        out.append({"slug": s, "id": d["id"], "kind": kind, "date": (date or "")[:10], "genre": d["genre"], "topic": d["topic"],
                    "title_en": d["title_en"], "title_ru": d["title_ru"], "caption_only": caption,
                    "words_en": words(base + "content.en.md"), "words_ru": words(base + "content.ru.md")})
    return sorted(out, key=lambda p: (p["date"], p["slug"]))


def corner():
    """Counts of the knowledge corner, read from its record files (not from manifest.yaml, which they are checked against)."""
    K = {}
    fs = []
    for p in sorted(glob.glob(os.path.join(ROOT, "knowledge", "findings", "*.yaml"))):
        for f in load(os.path.relpath(p, ROOT))["findings"] or []:
            f["_doc"] = os.path.basename(p)[:-5]
            fs.append(f)
    K["findings"] = len(fs)
    K["core"] = sum(f["tier"] == "core" for f in fs)
    K["raw"] = sum(f["tier"] == "raw" for f in fs)
    for key in ("record_status", "evidence_level", "basis"):
        K[key] = count(f[key] for f in fs)
    K["voice"] = count(f.get("voice") or "none" for f in fs)
    K["voice_level"] = {v: count(f["evidence_level"] for f in fs if (f.get("voice") or "none") == v) for v in K["voice"]}
    K["external_ok"] = sum(f.get("external") == "ok" for f in fs)
    K["by_doc"] = {}
    for f in fs:
        b = K["by_doc"].setdefault(f["_doc"], {"findings": 0, "proven": 0, "stated": 0, "open": 0, "refuted": 0, "E0": 0, "E1": 0,
                                               "E2": 0, "E3": 0, "E4": 0, "core": 0, "own-text": 0, "study-text": 0})
        b["findings"] += 1
        b[f["record_status"]] += 1
        b[f["evidence_level"]] += 1
        b["core"] += f["tier"] == "core"
        b[f["basis"]] = b.get(f["basis"], 0) + 1
    src = load("knowledge/sources.yaml")["sources"]
    K["sources"] = len(src)
    cl = load("knowledge/claims.yaml")["claims"]
    K["claims"] = len(cl)
    K["claims_pass"] = sum((c.get("verification") or {}).get("semantic") == "pass" for c in cl)
    K["claims_fail"] = sum((c.get("verification") or {}).get("semantic") == "fail" for c in cl)
    K["runs"] = len(glob.glob(os.path.join(ROOT, "knowledge", "runs", "*.yaml")))
    K["documents"] = len(glob.glob(os.path.join(ROOT, "knowledge", "documents", "*.yaml")))
    K["manifest"] = load("knowledge/manifest.yaml")["counts"]
    return K


def hub_facts():
    H = {}
    P = pieces()
    H["pieces"] = P
    H["docs"] = len(P)
    H["export_docs"] = sum(p["kind"] == "export" for p in P)
    H["live_docs"] = sum(p["kind"] == "live-site" for p in P)
    H["genres"] = count(p["genre"] for p in P)
    H["topics_by_slug"] = count(p["topic"] for p in P)
    H["topics"] = len(H["topics_by_slug"])
    H["years"] = dict(sorted(count(p["date"][:4] for p in P).items()))
    H["first_date"], H["last_date"] = P[0]["date"], P[-1]["date"]
    H["first_year"], H["last_year"] = P[0]["date"][:4], P[-1]["date"][:4]
    H["words_en"] = sum(p["words_en"] for p in P)
    H["words_ru"] = sum(p["words_ru"] for p in P)
    H["corner"] = corner()
    return H


if __name__ == "__main__":
    H = hub_facts()
    H.pop("pieces")
    H["corner"].pop("by_doc")
    print(json.dumps(H, ensure_ascii=False, indent=1))
