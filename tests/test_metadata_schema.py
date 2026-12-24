"""The platform fields in the records match schema/document-metadata.schema.json (standard library only)."""
import glob
import json
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def scalar(text, key):
    m = re.search(r"^%s: (.*)$" % key, text, re.M)
    if not m:
        raise KeyError(key)
    v = m.group(1).strip().strip("'\"")
    return None if v == "null" else v


class TestMetadataSchema(unittest.TestCase):
    def setUp(self):
        schema = json.loads(read(os.path.join(ROOT, "schema", "document-metadata.schema.json")))
        self.not_deleted = schema["properties"]["deleted_at"]["enum"]
        self.records = sorted(glob.glob(os.path.join(ROOT, "documents", "*", "metadata.yaml")))
        self.assertTrue(self.records)

    def test_no_deleted_record(self):
        for p in self.records:
            with self.subTest(p):
                self.assertIn(scalar(read(p), "deleted_at"), self.not_deleted)

    def test_source_status_present(self):
        for p in self.records:
            with self.subTest(p):
                self.assertTrue(scalar(read(p), "source_status"))

    def test_raw_exports(self):
        raw = glob.glob(os.path.join(ROOT, "documents", "*", "raw", "document.json"))
        self.assertTrue(raw)
        for p in raw:
            with self.subTest(p):
                self.assertIn(json.loads(read(p))["deletedAt"], self.not_deleted)


if __name__ == "__main__":
    unittest.main()
