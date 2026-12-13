"""Phone layout: every figure a reader-facing page shows has a portrait twin, pages offer it through <picture>, each
figure has its folded text equivalent, and the generated pages fit a 390 px screen. Run from the repository root:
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
import mobile_pictures  # noqa: E402

ENV = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
FOLDERS = ("banner", "diagrams", "hub")
HIERARCHY = os.environ.get("ASRP_HIERARCHY") or os.path.join(os.path.dirname(ROOT), "ASRP_Agents_Hierarchy")
# pages written by a generator of this hub: their tables were reshaped there and must stay within one phone screen
GENERATED = ["guide/CATALOG.md", "guide/CATALOG.ru.md"] + sorted(
    os.path.relpath(p, ROOT) for p in glob.glob(os.path.join(ROOT, "guide", "views", "**", "*.md"), recursive=True))


def figures():
    out = []
    for folder in FOLDERS:
        out += sorted(glob.glob(os.path.join(ROOT, "guide", "assets", folder, "*.svg")))
    return out


def shown():
    """Every SVG figure (not icon) that a reader-facing page embeds, as a path relative to the root."""
    got = set()
    for page in mobile_pictures.pages():
        text = page.read_text(encoding="utf-8")
        for src in re.findall(r'(?:!\[[^\]]*\]\(|<img\b[^>]*?\bsrc=")([^)"\s]+\.svg)', text):
            p = os.path.normpath(os.path.join(os.path.dirname(str(page)), src))
            if "/icons/" not in p:
                got.add(os.path.relpath(p, ROOT))
    return got


class MobileTest(unittest.TestCase):
    def test_every_shown_figure_has_a_phone_twin(self):
        seen = shown()
        self.assertGreater(len(seen), 0)
        for rel in sorted(seen):
            self.assertTrue(os.path.exists(os.path.join(ROOT, mobile_pictures.twin(rel))), "no phone twin for " + rel)

    def test_every_twin_has_a_desktop_figure_and_the_same_text_equivalent(self):
        for svg in figures():
            if "-mobile" not in svg:
                continue
            desk = svg.replace("-mobile", "")
            self.assertTrue(os.path.exists(desk), "phone twin without desktop figure: " + svg)
            self.assertEqual(mobile_pictures.svg_desc(svg), mobile_pictures.svg_desc(desk), os.path.basename(svg))

    def test_twins_are_portrait_480_wide_with_readable_text(self):
        for svg in figures():
            if "-mobile" not in svg:
                continue
            raw = open(svg, encoding="utf-8").read()
            w, h = map(float, re.search(r'viewBox="0 0 ([0-9.]+) ([0-9.]+)"', raw).groups())
            self.assertLessEqual(w, 480.5, os.path.basename(svg))
            self.assertGreater(h, w, os.path.basename(svg) + " is not portrait")
            sizes = [float(x) for x in re.findall(r"font-size\s*[=:]\s*[\"']?([0-9.]+)", raw)]
            # 15 units at 480 wide is 12.2 px when the picture is shown 390 px wide
            self.assertGreaterEqual(min(sizes), 15, os.path.basename(svg))
            for need in ("<title", "<desc", 'role="img"'):
                self.assertIn(need, raw, os.path.basename(svg))

    def test_pages_offer_the_twin_and_carry_descriptions(self):
        r = subprocess.run([sys.executable, "-I", os.path.join(ROOT, "tools", "mobile_pictures.py"), "--check"],
                           capture_output=True, text=True, cwd=ROOT, env=ENV)
        self.assertEqual(r.returncode, 0, r.stdout[-3000:])

    def test_twin_names(self):
        self.assertEqual(mobile_pictures.twin("a/b/x.en.svg"), "a/b/x-mobile.en.svg")
        self.assertEqual(mobile_pictures.twin("x.svg"), "x-mobile.svg")

    def test_markup_is_idempotent_and_keeps_alt(self):
        page = os.path.join(ROOT, "guide", "HUB.md")
        line = '![a "b" & c](assets/diagrams/hub-flow.en.svg)'
        once = mobile_pictures.to_picture(line, page)
        self.assertIn('srcset="assets/diagrams/hub-flow-mobile.en.svg"', once)
        self.assertIn('alt="a &quot;b&quot; &amp; c"', once)
        self.assertEqual(mobile_pictures.to_picture(once, page), once)
        self.assertEqual(mobile_pictures.to_picture("![x](assets/diagrams/none.en.svg)", page), "![x](assets/diagrams/none.en.svg)")

    def test_descriptions_equal_the_svg_desc(self):
        blocks = 0
        for page in [p for p in mobile_pictures.pages() if mobile_pictures.described(p)]:
            text = page.read_text(encoding="utf-8")
            for line in text.split("\n"):
                if not mobile_pictures.FIG_LINE.fullmatch(line):
                    continue
                src, alt = mobile_pictures.figure_of(line)
                desc = mobile_pictures.svg_desc(os.path.join(os.path.dirname(str(page)), src))
                tail = text.split(line, 1)[1]
                m = re.match(r"\n\n<details><summary>(Figure description|Описание рисунка)</summary>\n\n(.*?)\n\n</details>", tail, re.S)
                if desc and len(desc) > len(alt):
                    self.assertTrue(m, "no description under %s in %s" % (src, page))
                    self.assertEqual(mobile_pictures.unescape_text(m.group(2)), desc, "%s in %s" % (src, page))
                    self.assertEqual(m.group(1), "Описание рисунка" if src.endswith(".ru.svg") else "Figure description")
                    blocks += 1
        self.assertGreater(blocks, 0)

    def test_descriptions_are_idempotent_and_replace(self):
        page = os.path.join(ROOT, "guide", "HUB.md")
        line = ('<picture><source media="(max-width: 600px)" srcset="assets/diagrams/hub-flow-mobile.en.svg">'
                '<img src="assets/diagrams/hub-flow.en.svg" alt="x"></picture>')
        once = mobile_pictures.add_descriptions(line + "\n\nnext", page)
        self.assertIn("<summary>Figure description</summary>", once)
        self.assertEqual(mobile_pictures.add_descriptions(once, page), once)
        stale = once.replace("<summary>Figure description</summary>\n\n", "<summary>Figure description</summary>\n\nOLD ")
        self.assertEqual(mobile_pictures.add_descriptions(stale, page), once)

    def test_icons_are_not_touched(self):
        icon = '| <img src="guide/assets/icons/hub.svg" width="28" alt=""> | x |'
        self.assertEqual(mobile_pictures.to_picture(icon, os.path.join(ROOT, "README.md")), icon)

    @unittest.skipUnless(os.path.isdir(os.path.join(HIERARCHY, "src", "asrp_hierarchy")), "ASRP Agents Hierarchy not found")
    def test_hierarchy_svg_audit_830_desktop_390_phone(self):
        code = ("from pathlib import Path; import json, sys; from asrp_hierarchy.actions.design_media import audit_svg; "
                "print(json.dumps([audit_svg(Path(p), display_width=390.0 if '-mobile' in p else 830.0, min_px=9) for p in sys.argv[1:]]))")
        r = subprocess.run([sys.executable, "-c", code] + figures(), cwd=HIERARCHY, capture_output=True, text=True,
                           env=dict(ENV, PYTHONPATH=os.path.join(HIERARCHY, "src")))
        if r.returncode:
            self.skipTest("hierarchy instrument not runnable here: " + r.stderr[-300:])
        for res in json.loads(r.stdout):
            self.assertEqual(res["verdict"], "PASS", "%s: %s" % (res["file"], res["findings"]))

    def test_generated_pages_fit_a_phone(self):
        try:
            import markdown_it  # noqa: F401
            import playwright  # noqa: F401
        except ImportError:
            self.skipTest("playwright or markdown-it-py not installed")
        r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "mobile_audit.py"), "--strict"]
                           + [os.path.join(ROOT, p) for p in GENERATED], capture_output=True, text=True, cwd=ROOT, env=ENV)
        if "Executable doesn't exist" in r.stderr or "chrome" in r.stderr.lower() and r.returncode and "Traceback" in r.stderr:
            self.skipTest("no browser for the phone-width audit: " + r.stderr[-300:])
        self.assertEqual(r.returncode, 0, r.stdout[-3000:] + r.stderr[-1500:])


if __name__ == "__main__":
    unittest.main()
