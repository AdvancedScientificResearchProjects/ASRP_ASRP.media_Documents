#!/usr/bin/env python3
"""Facts computed from the repository itself.

    python3 tools/facts.py        # prints all facts as JSON

Everything that a page or picture of this hub says as a number comes from here: documents, topics, genres, dates,
languages, words, image records, and the knowledge corner (findings, statuses, evidence levels, voices, sources,
hub claims). Content files are only read, never written.

Two kinds of document folder exist:
  * export pieces   - `documents/<slug>/metadata.yaml` (migrated from the platform export, 2026-06);
  * live-site pieces - `documents/<slug>/meta.yaml` (saved from the public site, provenance in that file).
Genre, topic and titles of every piece come from its knowledge record `knowledge/documents/<slug>.yaml`, so both kinds
are counted the same way. The export-only keys (`types`, `status`, `free_true`, ...) describe the export pieces.
"""
import glob
import json
import os
import re
import subprocess

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TAG = "pre-showcase-2026-11"


def read(p):
    return open(os.path.join(ROOT, p), encoding="utf-8").read()


def scalar(text, key):
    m = re.search(r"^%s: (.*)$" % re.escape(key), text, re.M)
    return m.group(1).strip().strip("'\"") if m else None


def pre_files():
    """Tracked files at the base tag (falls back to the working tree when the tag is absent)."""
    r = subprocess.run(["git", "ls-tree", "-r", "--name-only", TAG], cwd=ROOT, capture_output=True, text=True)
    if r.returncode == 0 and r.stdout.strip():
        return r.stdout.split("\n")[:-1]
    out = []
    for top in ("documents", "topics"):
        for dp, _, fs in os.walk(os.path.join(ROOT, top)):
            out += [os.path.relpath(os.path.join(dp, f), ROOT) for f in fs]
    return out + ["README.md", "metadata.yaml", ".gitignore"]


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
        out.append({"slug": s, "id": d["id"], "kind": kind, "date": (date or "")[:10], "genre": d["genre"], "topic": d["topic"],
                    "title_en": d["title_en"], "title_ru": d["title_ru"],
                    "words_en": words(base + "content.en.md"), "words_ru": words(base + "content.ru.md"),
                    "card": os.path.exists(os.path.join(ROOT, base + "README.md")),
                    "index": os.path.exists(os.path.join(ROOT, base + "index.md"))})
    return sorted(out, key=lambda p: (p["date"], p["slug"]))


def count(xs):
    c = {}
    for x in xs:
        c[x] = c.get(x, 0) + 1
    return dict(sorted(c.items(), key=lambda kv: (-kv[1], str(kv[0]))))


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
    K["asrp_affiliated"] = count((f.get("independence") or {}).get("asrp_affiliated", "unknown") for f in fs)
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
    K["checked_dates"] = count(f["checked"] for f in fs)
    src = load("knowledge/sources.yaml")["sources"]
    K["sources"] = len(src)
    K["sources_resolution"] = count(s["resolution"] for s in src)
    K["sources_resolved_or_probable"] = sum(s["resolution"] in ("resolved", "probable") for s in src)
    K["sources_asrp"] = sum(s["kind"] == "asrp-study" or bool(s.get("asrp_ref")) for s in src)
    cl = load("knowledge/claims.yaml")["claims"]
    K["claims"] = len(cl)
    K["claims_pass"] = sum((c.get("verification") or {}).get("semantic") == "pass" for c in cl)
    K["claims_fail"] = sum((c.get("verification") or {}).get("semantic") == "fail" for c in cl)
    K["runs"] = len(glob.glob(os.path.join(ROOT, "knowledge", "runs", "*.yaml")))
    K["documents"] = len(glob.glob(os.path.join(ROOT, "knowledge", "documents", "*.yaml")))
    K["manifest"] = load("knowledge/manifest.yaml")["counts"]
    return K


def facts():
    F = {}
    P = pieces()
    slugs = [p["slug"] for p in P]
    F["docs"] = len(slugs)
    F["export_docs"] = sum(p["kind"] == "export" for p in P)
    F["live_docs"] = sum(p["kind"] == "live-site" for p in P)
    F["genres"] = count(p["genre"] for p in P)
    F["years"] = dict(sorted(count(p["date"][:4] for p in P).items()))
    F["first_date"], F["last_date"] = P[0]["date"], P[-1]["date"]
    F["first_year"], F["last_year"] = P[0]["date"][:4], P[-1]["date"][:4]
    types, status, free = {}, {}, 0
    ets, etopic, etopic_pub = {}, {}, {}
    en = ru = both = 0
    for p in P:
        s = p["slug"]
        if p["kind"] == "export":
            m = read("documents/%s/metadata.yaml" % s)
            types[scalar(m, "source_type")] = types.get(scalar(m, "source_type"), 0) + 1
            status[scalar(m, "source_status")] = status.get(scalar(m, "source_status"), 0) + 1
            free += scalar(m, "free") == "true"
            ty, st, tp = scalar(m, "source_type"), scalar(m, "source_status"), scalar(m, "topic_slug")
            ets.setdefault(ty, {}).setdefault(st, 0)
            ets[ty][st] += 1
            etopic[tp] = etopic.get(tp, 0) + 1
            etopic_pub[tp] = etopic_pub.get(tp, 0) + (st == "published")
        has_en = os.path.exists(os.path.join(ROOT, "documents", s, "content.en.md"))
        has_ru = os.path.exists(os.path.join(ROOT, "documents", s, "content.ru.md"))
        en += has_en
        ru += has_ru
        both += has_en and has_ru
    topics = count(p["topic"] for p in P)
    F["types"], F["status"], F["topics_by_slug"] = types, status, topics
    F["export_years"] = dict(sorted(count(p["date"][:4] for p in P if p["kind"] == "export").items()))
    F["topic_top"], F["topic_top_n"] = next(iter(topics.items()))
    for ty in ets:
        for st in status:
            ets[ty].setdefault(st, 0)
    F["export_type_status"] = ets
    F["export_topics"] = etopic
    F["export_topic_published"] = etopic_pub
    F["export_deleted_epoch"] = sum("deleted_at: '1969-12-31T23:00:00.000Z'" in read("documents/%s/metadata.yaml" % p["slug"])
                                    for p in P if p["kind"] == "export")
    F["export_active"] = sum(scalar(read("documents/%s/metadata.yaml" % p["slug"]), "active") == "true" for p in P if p["kind"] == "export")
    F["interview"], F["article"], F["research"] = types.get("interview", 0), types.get("article", 0), types.get("research", 0)
    F["published"], F["todo"] = status.get("published", 0), status.get("todo", 0)
    F["topics"] = len(topics)
    F["free_true"] = free
    F["en_bodies"], F["ru_bodies"], F["both_langs"] = en, ru, both
    F["index_md"] = len(glob.glob(os.path.join(ROOT, "documents", "*", "index.md")))
    F["doc_readmes"] = len(glob.glob(os.path.join(ROOT, "documents", "*", "README.md")))
    F["image_meta"] = len(glob.glob(os.path.join(ROOT, "documents", "*", "images", "*", "metadata.yaml")))
    F["image_no_binary"] = sum("binary_in_export: false" in open(p, encoding="utf-8").read()
                               for p in glob.glob(os.path.join(ROOT, "documents", "*", "images", "*", "metadata.yaml")))
    F["topic_pages"] = len([f for f in os.listdir(os.path.join(ROOT, "topics")) if f.endswith(".md") and f != "README.md"])
    F["genre_interview"] = F["genres"].get("interview", 0)
    F["genre_explainer"] = F["genres"].get("explainer", 0)
    F["genre_guide"] = F["genres"].get("practice-guide", 0)
    words = {"en": 0, "ru": 0}
    for lang in words:
        for p in glob.glob(os.path.join(ROOT, "documents", "*", "content.%s.md" % lang)):
            words[lang] += len(open(p, encoding="utf-8").read().split())
    F["words_en"], F["words_ru"] = words["en"], words["ru"]
    F["export_words_en"] = sum(p["words_en"] for p in P if p["kind"] == "export")
    F["export_words_ru"] = sum(p["words_ru"] for p in P if p["kind"] == "export")
    F["png_files"] = len(glob.glob(os.path.join(ROOT, "documents", "*", "*.png")))
    pf = pre_files()
    F["files_pre"] = len(pf)
    F["md_pre"] = sum(f.endswith(".md") for f in pf)
    F["yaml_pre"] = sum(f.endswith(".yaml") for f in pf)
    F["binaries_pre"] = sum(not f.endswith((".md", ".yaml", ".gitignore")) for f in pf)
    F["commits_pre"] = int(subprocess.run(["git", "rev-list", "--count", TAG], cwd=ROOT, capture_output=True, text=True).stdout.strip() or 0)
    meta = read("metadata.yaml")
    F["metadata_docs"] = int(scalar(meta, "migrated_documents_count"))
    F["metadata_topics"] = int(scalar(meta, "topics_count"))
    F["pieces"] = P
    F["corner"] = corner()
    F["corner"]["above_e1"] = sum(n for lv, n in F["corner"]["evidence_level"].items() if lv not in ("E0", "E1"))
    return F


def flat(F):
    """Scalar facts as one flat dict (key -> value) for the <!--n:key--> markers in the pages."""
    out = {}

    def walk(prefix, v):
        if isinstance(v, dict):
            for k, x in v.items():
                if k in ("by_doc", "manifest", "checked_dates", "voice_level"):
                    continue
                key = str(k).replace("-", "_").lower()
                walk(prefix + "_" + key if prefix else key, x)
        elif isinstance(v, (int, str)) and not isinstance(v, bool):
            out[prefix] = v

    walk("", {k: v for k, v in F.items() if k not in ("pieces",)})
    return out


if __name__ == "__main__":
    print(json.dumps(facts(), ensure_ascii=False, indent=1))
