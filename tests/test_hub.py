"""Checks of the pages and pictures added after the showcase (catalog of all pieces, knowledge views, pictures of
tools/build_hub_visuals.py). The showcase itself is checked by tests/test_no_loss.py. Run from the repository root:
    python3 -I -m unittest discover -s tests -v
"""
import glob
import json
import os
import re
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import hub_facts  # noqa: E402

ENV = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
ADDED_SVGS = sorted(glob.glob(os.path.join(ROOT, "guide", "assets", "hub", "*.svg"))) + [
    os.path.join(ROOT, "guide", "assets", "icons", n + ".svg") for n in ("catalog", "views", "contribute")]
# The ASRP Agents Hierarchy's SVG instrument (read-only): ASRP_HIERARCHY, or a sibling checkout of this repository.
HIERARCHY = os.environ.get("ASRP_HIERARCHY") or os.path.join(os.path.dirname(ROOT), "ASRP_Agents_Hierarchy")


def read(p):
    return open(os.path.join(ROOT, p), encoding="utf-8").read()


def run(*a):
    return subprocess.run([sys.executable, "-I"] + list(a), cwd=ROOT, capture_output=True, text=True, env=ENV)


def added_pages():
    pages = ["guide/CATALOG.md", "guide/CATALOG.ru.md", "guide/CONTRIBUTING.md", "guide/CONTRIBUTING.ru.md"]
    pages += sorted(os.path.relpath(p, ROOT) for p in glob.glob(os.path.join(ROOT, "guide", "views", "**", "*.md"), recursive=True))
    return pages


class HubAdditionsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.H = hub_facts.hub_facts()

    def test_generators_in_sync(self):
        for script in ("tools/build_hub_visuals.py", "tools/build_hub_pages.py", "tools/build_knowledge_views.py"):
            r = run(script, "--check")
            self.assertEqual(r.returncode, 0, script + ": " + r.stdout + r.stderr)

    def test_views_selftest(self):
        r = run("tools/build_knowledge_views.py", "--selftest")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_corner_counts_equal_manifest(self):
        K, m = self.H["corner"], self.H["corner"]["manifest"]
        got = {"documents": K["documents"], "findings": K["findings"], "core": K["core"], "sources": K["sources"], "runs": K["runs"],
               "record_status_proven": K["record_status"].get("proven", 0), "record_status_stated": K["record_status"].get("stated", 0),
               "record_status_open": K["record_status"].get("open", 0), "record_status_refuted": K["record_status"].get("refuted", 0)}
        self.assertEqual(got, {k: m[k] for k in got}, "knowledge/manifest.yaml is out of step with the record files")
        self.assertEqual(K["documents"], self.H["docs"], "every document folder needs exactly one knowledge record")

    def test_additions_only_where_the_standard_allows(self):
        r = subprocess.run(["git", "diff", "--name-status", "pre-showcase-2026-11"], cwd=ROOT, capture_output=True, text=True)
        for ln in r.stdout.splitlines():
            status, _, path = ln.partition("\t")
            if status.startswith("A") and path != "README.ru.md":
                # presentation goes under archive/ guide/ tools/ tests/; documents/ and knowledge/ are content
                self.assertTrue(path.startswith(("archive/", "guide/", "tools/", "tests/", "documents/", "knowledge/")), path)

    def test_added_pictures_have_twins_and_metadata(self):
        names = {os.path.basename(p) for p in ADDED_SVGS}
        for p in ADDED_SVGS:
            n = os.path.basename(p)
            if ".en." in n or ".ru." in n:
                self.assertIn(n.replace(".en.", ".ru.") if ".en." in n else n.replace(".ru.", ".en."), names)
            t = open(p, encoding="utf-8").read()
            for need in ("<title", "<desc", "viewBox", 'role="img"'):
                self.assertIn(need, t, n)
            sizes = [int(x) for x in re.findall(r"font-size='(\d+)'", t)]
            self.assertTrue(not sizes or min(sizes) >= 13, n)

    @unittest.skipUnless(os.path.isdir(os.path.join(HIERARCHY, "src", "asrp_hierarchy")), "ASRP Agents Hierarchy not found")
    def test_added_pictures_pass_the_hierarchy_svg_audit(self):
        code = ("from pathlib import Path; import json, sys; from asrp_hierarchy.actions.design_media import audit_svg; "
                "print(json.dumps([audit_svg(Path(p), display_width=830, min_px=9) for p in sys.argv[1:]]))")
        r = subprocess.run([sys.executable, "-c", code] + ADDED_SVGS, cwd=HIERARCHY, capture_output=True, text=True,
                           env=dict(ENV, PYTHONPATH=os.path.join(HIERARCHY, "src")))
        if r.returncode:
            self.skipTest("hierarchy instrument not runnable here: " + r.stderr[-300:])
        for res in json.loads(r.stdout):
            self.assertEqual(res["verdict"], "PASS", "%s: %s" % (res["file"], res["findings"]))

    def test_page_pairs(self):
        for p in added_pages():
            twin = p[:-6] + ".md" if p.endswith(".ru.md") else p[:-3] + ".ru.md"
            self.assertTrue(os.path.exists(os.path.join(ROOT, twin)), p + " has no language twin")

    def test_added_pages_link_back(self):
        for p in added_pages():
            head = "\n".join(read(p).split("\n")[:6])
            self.assertRegex(head, r"\]\((\.\./)*README(\.ru)?\.md\)", p + " has no link back to an index at the top")

    def test_no_personal_data_or_patent_overclaim(self):
        company = re.compile(r"company'?s patent|patent of the company|патент компании", re.I)
        for p in added_pages() + ["tools/knowledge-views.yaml"]:
            t = read(p)
            self.assertEqual(set(re.findall(r"[\w.+-]+@[\w-]+\.[\w.-]+", t)) - {"info@asrp.tech"}, set(), p)
            self.assertIsNone(company.search(t), p)

    def test_d13_public_mode_hides_research_notes(self):
        cfg = read("tools/knowledge-views.yaml")
        if re.search(r"^hub_public: true", cfg, re.M):
            for p in glob.glob(os.path.join(ROOT, "knowledge", "documents", "*.yaml")):
                d = hub_facts.load(os.path.relpath(p, ROOT))["document"]
                slug = d["path"].split("/")[-1]
                for ln in d.get("links_research") or []:
                    for lang, key in (("", "note_en"), (".ru", "note_ru")):
                        note = (ln.get(key) or "").strip()
                        if note:
                            self.assertNotIn(note, read("guide/views/briefs/%s%s.md" % (slug, lang)), slug)


if __name__ == "__main__":
    unittest.main()
