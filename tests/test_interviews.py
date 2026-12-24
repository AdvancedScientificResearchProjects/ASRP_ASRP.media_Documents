"""The interview page: quotes are verbatim, ids exist, pages are generated. python3 -I -m unittest discover -s tests -v"""
import json
import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import build_interviews as bi  # noqa: E402


def lines(*p):
    with open(os.path.join(ROOT, *p), encoding="utf-8") as f:
        return f.read().split("\n")


with open(os.path.join(ROOT, "tools", "interviews.json"), encoding="utf-8") as fh:
    DATA = json.load(fh)


class InterviewsTest(unittest.TestCase):
    def test_quotes_are_verbatim_on_the_cited_line(self):
        for r in DATA["statements"]:
            for lang in ("en", "ru"):
                line = lines("documents", r["doc"], "content.%s.md" % lang)[r["line_" + lang] - 1]
                self.assertIn(r[lang], line.replace("*", ""), (r["finding"], lang))
                self.assertFalse(line.startswith("#"), (r["finding"], lang))

    def test_speakers_are_interviews_and_roles_are_verbatim(self):
        for key, s in DATA["speakers"].items():
            self.assertIn("source_type: interview", lines("documents", s["doc"], "metadata.yaml"), key)
            for lang in ("en", "ru"):
                for r in s["role_" + lang]:
                    line = lines("documents", s["doc"], r["file"])[r["line"] - 1]
                    self.assertIn(r["text"].lower(), line.replace("*", "").lower(), (key, lang))

    def test_record_ids_exist(self):
        claims = "\n".join(lines("knowledge", "claims.yaml"))
        for r in DATA["statements"]:
            findings = "\n".join(lines("knowledge", "findings", r["doc"] + ".yaml"))
            for f in [r["finding"]] + r.get("more", []):
                self.assertRegex(findings, r"(?m)^(?:- |  )id: %s$" % re.escape(f))
            for c in r["claims"]:
                self.assertRegex(claims, r"(?m)^(?:- |  )id: %s$" % re.escape(c))

    def test_pages_are_in_sync(self):
        for name, text in bi.build().items():
            self.assertEqual(text, "\n".join(lines("guide", name)), name)


if __name__ == "__main__":
    unittest.main()
