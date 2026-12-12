#!/usr/bin/env python3
"""Generates the pictures of asrp.media-documents (never hand-edit the SVG output; edit this file).

    python3 tools/build_visuals.py           # write every picture
    python3 tools/build_visuals.py --check   # exit 1 if a written picture differs from what this script builds

Output (an English and a Russian twin of every picture)
    guide/assets/hub/banner.{en,ru}.svg          every piece as a mark on one time line, by genre
    guide/assets/hub/press-map.{en,ru}.svg       topics x publication month, one glyph per piece
    guide/assets/hub/voices.{en,ru}.svg          whose words the findings are, and at which evidence level;
                                                 the cross-piece claims and the verifier's result
    guide/assets/hub/language-pairs.{en,ru}.svg  English and Russian word counts of every piece, in date order
    guide/assets/icons/*.svg                     navigation icons

Every number comes from tools/facts.py (computed from the repository). Rules kept here:
  * light paper canvas, dark ink canvas under prefers-color-scheme: dark; the canvas is opaque, so the picture stays
    legible on either GitHub theme whatever the reader's system setting;
  * every label is measured (svgkit.fit) and must fit its box; nothing below svgkit.FS_MIN; no label over 70 characters;
  * text boxes are collected and checked for overlap and for leaving the canvas: the build aborts on the first one;
  * a status (passed, failed, empty level) is always a word; colour and shape only repeat it.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import FS_MIN, ROOT, esc, fit, text_width, wrap  # noqa: E402
import facts as factsmod  # noqa: E402

F = factsmod.facts()
K = F["corner"]
P = F["pieces"]
FONT = "'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif"

# --- tokens: this hub's own palette (a press archive: paper and ink); name -> (light, dark) ------------------------
PALETTE = {
    "bg": ("#fbf8f1", "#17140f"), "panel": ("#f2ece0", "#221e17"), "rule": ("#d6ccb8", "#463f32"),
    "ink": ("#1f1b14", "#f3ede1"), "muted": ("#5b5345", "#bdb39f"),
    "interview": ("#a63d28", "#f0896b"), "explainer": ("#1d6a86", "#72c6e4"), "practice-guide": ("#7a5a00", "#e5bf52"),
    "e0": ("#8c8270", "#9d927c"), "e1": ("#1d6a86", "#72c6e4"), "pass": ("#2f6b2f", "#8fd18f"), "fail": ("#a63d28", "#f0896b"),
    "en": ("#1d6a86", "#72c6e4"), "ru": ("#a63d28", "#f0896b"),
}
FS = {"kicker": 14, "body": 15, "small": 13, "title": 26, "big": 34}
PAD = 28

GENRES = ("interview", "explainer", "practice-guide")
GENRE_NAME = {"interview": ("interview", "интервью"), "explainer": ("explainer", "разъясняющая статья"),
              "practice-guide": ("practice guide", "практическое руководство")}
GENRE_SHORT = {"interview": ("interview", "интервью"), "explainer": ("explainer", "статья"),
               "practice-guide": ("guide", "руководство")}
TOPIC_NAME = {
    "lucid-dreaming": ("Lucid dreaming", "Осознанные сновидения"),
    "technology-and-ai": ("Technology and AI", "Технологии и ИИ"),
    "history-and-philosophy": ("History and philosophy", "История и философия"),
    "health-and-sleep": ("Health and sleep", "Здоровье и сон"),
    "blockjam-2025": ("BlockJam 2025", "BlockJam 2025"),
    "uap-and-cosmology": ("UAP and cosmology", "UAP и космология"),
    "art-and-culture": ("Art and culture", "Искусство и культура"),
    "markets-and-web3": ("Markets and Web3", "Рынки и Web3"),
    "research-methods": ("Research methods", "Методы исследований"),
}
VOICE_NAME = {"speaker": ("Interviewees", "Собеседники"), "editor": ("Editor", "Редактор"),
              "author": ("Author", "Автор"), "none": ("Voice not assigned", "Голос не указан")}
L = {"en": 0, "ru": 1}
for _t in F["topics_by_slug"]:
    if _t not in TOPIC_NAME:
        raise SystemExit("topic without a display name in build_visuals.TOPIC_NAME: " + _t)
for _g in F["genres"]:
    if _g not in GENRE_NAME:
        raise SystemExit("genre without a display name in build_visuals.GENRE_NAME: " + _g)
for _v in K["voice"]:
    if _v not in VOICE_NAME:
        raise SystemExit("voice without a display name in build_visuals.VOICE_NAME: " + _v)


def nf(n, lang):
    """Thousands separator: comma in English, no-break space in Russian."""
    s = "{:,}".format(n)
    return s if lang == "en" else s.replace(",", "\u00a0")


def ru_plural(n, one, few, many):
    if n % 10 == 1 and n % 100 != 11:
        return one
    if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14:
        return few
    return many


class Svg:
    """One picture: collects fragments and the box of every text, checks fit, canvas bounds and overlap."""

    def __init__(self, w, h, title, desc):
        """h=None: the height is set at done() from the lowest text (bottom margin PAD)."""
        self.auto = h is None
        self.w, self.h, self.o, self.boxes = w, (h or 10000), [], []
        w, h = self.w, self.h
        css = "".join(".f-%s{fill:%s}.s-%s{stroke:%s}" % (k, v[0], k, v[0]) for k, v in PALETTE.items())
        dark = "".join(".f-%s{fill:%s}.s-%s{stroke:%s}" % (k, v[1], k, v[1]) for k, v in PALETTE.items())
        self.o.append('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" role="img" '
                      'aria-labelledby="t d">\n<title id="t">%s</title>\n<desc id="d">%s</desc>\n'
                      "<style>%s@media (prefers-color-scheme: dark){%s}</style>\n"
                      "<rect class='f-bg s-rule' x='0.5' y='0.5' width='%d' height='%d' rx='14' stroke-width='1'/>"
                      % (w, h, w, h, esc(title), esc(desc), css, dark, w - 1, h - 1))

    def text(self, x, y, s, size=None, cls="ink", anchor="start", weight=400, box=None):
        size = size or FS["body"]
        if size < FS_MIN:
            raise SystemExit("font below minimum: %r" % s)
        if len(s) > 70:
            raise SystemExit("label longer than 70 characters, wrap it: %r" % s)
        bold = weight >= 600
        w = fit(s, size, box, bold) if box else text_width(s, size, bold)
        x0 = x if anchor == "start" else (x - w / 2 if anchor == "middle" else x - w)
        if x0 < 4 or x0 + w > self.w - 4 or y > self.h - 4 or y - size < 0:
            raise SystemExit("text leaves the canvas: %r" % s)
        self.boxes.append((x0, y - size * 0.8, x0 + w, y + size * 0.22, s))
        self.o.append("<text x='%.1f' y='%.1f' class='f-%s' font-family=\"%s\" font-size='%d' font-weight='%d' "
                      "text-anchor='%s'>%s</text>" % (x, y, cls, FONT, size, weight, anchor, esc(s)))
        return w

    def raw(self, frag):
        self.o.append(frag)

    def glyph(self, genre, cx, cy, r=7):
        c = "f-%s" % genre
        if genre == "interview":
            self.raw("<circle cx='%.1f' cy='%.1f' r='%.1f' class='%s'/>" % (cx, cy, r, c))
        elif genre == "explainer":
            self.raw("<rect x='%.1f' y='%.1f' width='%.1f' height='%.1f' class='%s'/>" % (cx - r * .88, cy - r * .88, r * 1.76, r * 1.76, c))
        else:
            self.raw("<path d='M%.1f %.1fL%.1f %.1fL%.1f %.1fL%.1f %.1fZ' class='%s'/>"
                     % (cx, cy - r * 1.15, cx + r * 1.15, cy, cx, cy + r * 1.15, cx - r * 1.15, cy, c))

    def check(self):
        for i, a in enumerate(self.boxes):
            for b in self.boxes[i + 1:]:
                ox = min(a[2], b[2]) - max(a[0], b[0])
                oy = min(a[3], b[3]) - max(a[1], b[1])
                if ox > 1 and oy > 1:
                    raise SystemExit("text overlap: %r and %r" % (a[4], b[4]))

    def done(self):
        self.check()
        out = "\n".join(self.o + ["</svg>\n"])
        if self.auto:
            h = int(max(b[3] for b in self.boxes) + PAD)
            out = out.replace('viewBox="0 0 %d 10000" width="%d" height="10000"' % (self.w, self.w),
                              'viewBox="0 0 %d %d" width="%d" height="%d"' % (self.w, h, self.w, h), 1)
            out = out.replace("height='9999' rx='14'", "height='%d' rx='14'" % (h - 1), 1)
        return out


def para(svg, x, y, s, size, width, cls="muted", weight=400):
    """Wrapped paragraph; returns the baseline below its last line."""
    lead = size + 6
    lines = wrap(s, size, width, weight >= 600)
    for i, ln in enumerate(lines):
        svg.text(x, y + i * lead, ln, size, cls, "start", weight, width)
    return y + len(lines) * lead


def legend_genres(svg, x, y, lang):
    for g in GENRES:
        if g not in F["genres"]:
            continue
        svg.glyph(g, x + 7, y - 5)
        w = svg.text(x + 20, y, "%s · %d" % (GENRE_NAME[g][L[lang]], F["genres"][g]), FS["small"], "ink")
        x += 20 + w + 28
    return x


Y0 = int(F["first_year"])
MONTHS = (int(F["last_year"]) - Y0 + 1) * 12


def month_index(date):
    return (int(date[:4]) - Y0) * 12 + int(date[5:7]) - 1


def _caption_only():
    """Live-site pieces whose meta.yaml records that the page body is only a video caption."""
    out = set()
    for p in P:
        m = os.path.join(ROOT, "documents", p["slug"], "meta.yaml")
        if os.path.exists(m) and "body_on_page:" in open(m, encoding="utf-8").read():
            out.add(p["slug"])
    return out


CAPTION_ONLY = _caption_only()


# --- 1. banner ------------------------------------------------------------------------------------------------------
def banner(lang):
    en = lang == "en"
    W, H = 1200, 360
    title = "ASRP Media Documents Hub" if en else "Хаб медиа-документов ASRP"
    desc = ("Banner. %d pieces published by ASRP.media from %s to %s, each a mark on one time line, shaped by genre: "
            "%d interviews, %d explainers, %d practice guides. Every piece is kept in English and in Russian."
            % (F["docs"], F["first_date"], F["last_date"], F["genre_interview"], F["genre_explainer"], F["genre_guide"]) if en else
            "Баннер. %d %s ASRP.media с %s по %s, каждый — отметка на одной линии времени, форма по жанру: "
            "интервью %d, разъясняющих статей %d, практических руководств %d. Каждый материал хранится на английском и русском."
            % (F["docs"], ru_plural(F["docs"], "материал", "материала", "материалов"), F["first_date"], F["last_date"],
               F["genre_interview"], F["genre_explainer"], F["genre_guide"]))
    s = Svg(W, H, title, desc)
    s.text(PAD, 48, "ASRP.MEDIA · EDITORIAL ARCHIVE" if en else "ASRP.MEDIA · РЕДАКЦИОННЫЙ АРХИВ", FS["kicker"], "muted", weight=700)
    s.text(PAD, 92, title, FS["big"], "ink", weight=800, box=W - 2 * PAD)
    sub = ("%d pieces, %s–%s, in English and Russian, and what each rests on" % (F["docs"], F["first_year"], F["last_year"]) if en else
           "%d %s, %s–%s, на двух языках, и на что каждый опирается"
           % (F["docs"], ru_plural(F["docs"], "материал", "материала", "материалов"), F["first_year"], F["last_year"]))
    s.text(PAD, 124, sub, FS["body"] + 2, "muted", box=W - 2 * PAD)
    x0, x1, y = PAD + 10, W - PAD - 10, 278
    step = (x1 - x0) / MONTHS
    s.raw("<line x1='%.1f' y1='%d' x2='%.1f' y2='%d' class='s-rule' stroke-width='2'/>" % (x0, y, x1, y))
    for k in range(Y0, int(F["last_year"]) + 1):
        xs = x0 + (k - Y0) * 12 * step
        s.raw("<line x1='%.1f' y1='%d' x2='%.1f' y2='%d' class='s-rule' stroke-width='1'/>" % (xs, y - 118, xs, y + 10))
        n = F["years"].get(str(k), 0)
        s.text(xs + 8, y + 30, ("%d · %d pieces" % (k, n)) if en else ("%d · %d %s" % (k, n, ru_plural(n, "материал", "материала", "материалов"))),
               FS["small"], "muted", weight=600)
    stack = {}
    for p in P:
        m = month_index(p["date"])
        k = stack.get(m, 0)
        stack[m] = k + 1
        s.glyph(p["genre"], x0 + (m + .5) * step, y - 12 - k * 14, 6)
    if max(stack.values()) * 14 > 118:
        raise SystemExit("banner: too many pieces in one month for the time line height")
    legend_genres(s, PAD, H - 26, lang)
    return s.done()


# --- 2. press map ---------------------------------------------------------------------------------------------------
def press_map(lang):
    en = lang == "en"
    topics = list(F["topics_by_slug"].items())
    row, top, W = 46, 150, 1200
    H = top + row * len(topics) + 110
    title = "Topics over time" if en else "Темы во времени"
    desc = ("Press map: one row per topic, one glyph per piece at its publication month, %s to %s. Rows: %s." % (
        F["first_date"], F["last_date"], "; ".join("%s %d" % (TOPIC_NAME[t][0], n) for t, n in topics)) if en else
        "Карта публикаций: строка на тему, знак на материал в месяц публикации, с %s по %s. Строки: %s." % (
        F["first_date"], F["last_date"], "; ".join("%s %d" % (TOPIC_NAME[t][1], n) for t, n in topics)))
    s = Svg(W, H, title, desc)
    s.text(PAD, 46, title, FS["title"], "ink", weight=800)
    s.text(PAD, 74, ("One mark per piece, at its publication month: %d pieces, %d topics." % (F["docs"], F["topics"])) if en else
           ("Знак на материал в месяц публикации: материалов %d, тем %d." % (F["docs"], F["topics"])), FS["body"], "muted")
    lx, px0, px1 = PAD, 330, W - PAD - 6
    step = (px1 - px0) / MONTHS
    for k in range(Y0, int(F["last_year"]) + 1):
        xs = px0 + (k - Y0) * 12 * step
        if (k - Y0) % 2 == 0:
            s.raw("<rect x='%.1f' y='%d' width='%.1f' height='%d' class='f-panel'/>" % (xs, top - 18, 12 * step, row * len(topics) + 18))
        s.text(xs + 8, top - 30, "%d" % k, FS["kicker"], "muted", weight=700)
        for q in (0, 3, 6, 9):
            s.raw("<line x1='%.1f' y1='%d' x2='%.1f' y2='%d' class='s-rule' stroke-width='1'/>"
                  % (xs + q * step, top - 18, xs + q * step, top - 10))
    for i, (t, n) in enumerate(topics):
        cy = top + i * row + row / 2 - 9
        s.raw("<line x1='%d' y1='%.1f' x2='%d' y2='%.1f' class='s-rule' stroke-width='1'/>" % (lx, cy + row / 2, px1, cy + row / 2))
        s.text(lx, cy + 5, TOPIC_NAME[t][L[lang]], FS["body"], "ink", weight=600, box=230)
        s.text(px0 - 16, cy + 5, "%d" % n, FS["body"], "ink", "end", 700)
        placed = []
        for p in [p for p in P if p["topic"] == t]:
            cx = px0 + (month_index(p["date"]) + .5) * step
            while any(abs(cx - q) < 15 for q in placed):
                cx += 15
            if cx > px1:
                raise SystemExit("press map: glyph leaves the plot")
            placed.append(cx)
            s.glyph(p["genre"], cx, cy, 7)
    y = top + row * len(topics) + 36
    legend_genres(s, PAD, y, lang)
    para(s, PAD, y + 30, ("Source: publication dates from documents/*/metadata.yaml (export) and meta.yaml (live site); topic and "
                          "genre from knowledge/documents/*.yaml. Marks in one month stand side by side.") if en else
         ("Источник: даты публикации из documents/*/metadata.yaml (экспорт) и meta.yaml (сайт); тема и жанр из "
          "knowledge/documents/*.yaml. Знаки одного месяца стоят рядом."), FS["small"], W - 2 * PAD)
    return s.done()


# --- 3. voices and evidence -----------------------------------------------------------------------------------------
def voices(lang):
    en = lang == "en"
    W = 1200
    levels = ["E0", "E1", "E2", "E3", "E4"]
    vs = [v for v in ("speaker", "editor", "author", "none") if v in K["voice"]]
    top, row = 168, 52
    grid_bottom = top + row * len(vs)
    H = None
    title = "Whose words, and how strong" if en else "Чьи это слова и насколько они сильны"
    desc = ("Findings of the knowledge corner (%d) by voice and evidence level: %s. Levels E2 to E4 hold no finding. "
            "Hub claims across pieces: %d, of which %d passed the independent check and %d failed it and are marked open." % (
                K["findings"], "; ".join("%s E0 %d, E1 %d" % (VOICE_NAME[v][0], K["voice_level"][v].get("E0", 0), K["voice_level"][v].get("E1", 0)) for v in vs),
                K["claims"], K["claims_pass"], K["claims_fail"]) if en else
            "Выводы уголка знаний (%d) по голосу и уровню доказательности: %s. На уровнях E2–E4 выводов нет. "
            "Утверждения хаба по нескольким материалам: %d, из них %d прошли независимую проверку, %d не прошли и помечены open." % (
                K["findings"], "; ".join("%s E0 %d, E1 %d" % (VOICE_NAME[v][1], K["voice_level"][v].get("E0", 0), K["voice_level"][v].get("E1", 0)) for v in vs),
                K["claims"], K["claims_pass"], K["claims_fail"]))
    s = Svg(W, H, title, desc)
    s.text(PAD, 46, title, FS["title"], "ink", weight=800)
    para(s, PAD, 76, ("%s findings record what the pieces say. Rows: who says it. Columns: how strong the support is, from E0 "
                      "(said, nothing shown) to E4 (several independent studies)." % nf(K["findings"], lang)) if en else
         ("%s выводов записывают, что говорится в материалах. Строки: кто говорит. Столбцы: насколько сильна опора, от E0 "
          "(сказано, ничего не показано) до E4 (несколько независимых исследований)." % nf(K["findings"], lang)),
         FS["body"], W - 2 * PAD)
    lx, gx, cw = PAD, 300, 172
    mx = max(K["voice_level"][v].get(lv, 0) for v in vs for lv in levels)
    for j, lv in enumerate(levels):
        s.text(gx + j * cw + cw / 2, top - 12, lv, FS["body"], "ink", "middle", 700)
    for i, v in enumerate(vs):
        y = top + i * row
        s.text(lx, y + row / 2 + 5, VOICE_NAME[v][L[lang]], FS["body"], "ink", weight=600, box=gx - lx - 80)
        s.text(gx - 18, y + row / 2 + 5, nf(K["voice"][v], lang), FS["body"], "muted", "end", 700)
        for j, lv in enumerate(levels):
            n = K["voice_level"][v].get(lv, 0)
            x = gx + j * cw
            s.raw("<rect x='%d' y='%d' width='%d' height='%d' rx='6' class='f-panel s-rule' stroke-width='1'/>" % (x + 4, y + 4, cw - 8, row - 8))
            if n:
                s.raw("<rect x='%d' y='%d' width='%.1f' height='8' rx='3' class='f-%s'/>"
                      % (x + 14, y + row - 18, max((cw - 28) * n / mx, 2), lv.lower()))
                s.text(x + 14, y + 26, nf(n, lang), FS["body"], "ink", weight=700)
            else:
                s.text(x + cw / 2, y + row / 2 + 5, "0 · none" if en else "0 · нет", FS["small"], "muted", "middle")
    rs = K["record_status"]
    y = para(s, PAD, grid_bottom + 34,
             ("Is the record right? %s proven (the piece really says it, confirmed by a second agent; this does not make it "
              "true) · %s stated (rests on a retelling) · %s open (rejected by the checker, kept for audit)."
              % (nf(rs.get("proven", 0), lang), nf(rs.get("stated", 0), lang), nf(rs.get("open", 0), lang))) if en else
             ("Верна ли запись? %s proven (материал действительно это говорит, подтвердил второй агент; истинным это вывод не делает) · "
              "%s stated (опирается на пересказ) · %s open (отклонено проверкой, хранится для аудита)."
              % (nf(rs.get("proven", 0), lang), nf(rs.get("stated", 0), lang), nf(rs.get("open", 0), lang))), FS["body"], W - 2 * PAD, "ink")
    y += 26
    s.text(PAD, y, ("Claims that join several pieces: %d" % K["claims"]) if en else ("Утверждения, связывающие несколько материалов: %d" % K["claims"]),
           FS["body"] + 2, "ink", weight=800)
    y += 18
    sq, gap, x = 18, 6, PAD
    for k in range(K["claims"]):
        if k < K["claims_pass"]:
            s.raw("<rect x='%d' y='%d' width='%d' height='%d' rx='3' class='f-pass'/>" % (x, y, sq, sq))
        else:
            s.raw("<rect x='%d' y='%d' width='%d' height='%d' rx='3' class='f-bg s-fail' stroke-width='2'/>"
                  "<path d='M%d %dL%d %dM%d %dL%d %d' class='s-fail' stroke-width='2'/>"
                  % (x + 1, y + 1, sq - 2, sq - 2, x + 5, y + 5, x + sq - 5, y + sq - 5, x + sq - 5, y + 5, x + 5, y + sq - 5))
        x += sq + gap
    s.text(PAD, y + sq + 26, ("filled: %d passed the second check · crossed: %d failed, now open" % (K["claims_pass"], K["claims_fail"])) if en else
           ("заливка: %d прошли вторую проверку · крест: %d не прошли, open" % (K["claims_pass"], K["claims_fail"])),
           FS["body"], "ink", weight=600, box=W - 2 * PAD)
    para(s, PAD, y + sq + 56, ("Source: knowledge/findings/*.yaml (voice, evidence_level, record_status), knowledge/claims.yaml "
                               "(verification.semantic). Nothing here is cleared for outward use: external is 'no' on every finding.") if en else
         ("Источник: knowledge/findings/*.yaml (voice, evidence_level, record_status), knowledge/claims.yaml (verification.semantic). "
          "Ничего здесь не разрешено для внешнего использования: у каждого вывода external — 'no'."), FS["small"], W - 2 * PAD)
    if K["external_ok"]:
        raise SystemExit("voices: the footnote says no finding is external: ok, but %d are" % K["external_ok"])
    return s.done()


# --- 4. language pairs ----------------------------------------------------------------------------------------------
def language_pairs(lang):
    en = lang == "en"
    W = 1200
    top, row = 156, 25
    H = top + row * len(P) + 96
    title = "Two languages, piece by piece" if en else "Два языка, материал за материалом"
    desc = ("Word counts of the English and Russian text of each of the %d pieces, in date order (number = catalog number). "
            "English %s words, Russian %s words in total." % (F["docs"], nf(F["words_en"], "en"), nf(F["words_ru"], "en")) if en else
            "Число слов английского и русского текста каждого из %d материалов, по дате (номер = номер в каталоге). "
            "Всего английских слов %s, русских %s." % (F["docs"], nf(F["words_en"], "ru"), nf(F["words_ru"], "ru")))
    s = Svg(W, H, title, desc)
    s.text(PAD, 46, title, FS["title"], "ink", weight=800)
    s.text(PAD, 74, ("Words per piece in each language. Total: EN %s · RU %s."
                     % (nf(F["words_en"], lang), nf(F["words_ru"], lang))) if en else
           ("Слов в каждом материале на двух языках. Всего: EN %s · RU %s."
            % (nf(F["words_en"], lang), nf(F["words_ru"], lang))), FS["body"], "muted")
    s.raw("<circle cx='%d' cy='%d' r='6' class='f-en'/>" % (PAD + 6, 100))
    s.text(PAD + 18, 105, "English text" if en else "английский текст", FS["small"], "ink")
    s.raw("<rect x='%d' y='%d' width='11' height='11' class='f-ru'/>" % (PAD + 200, 94))
    s.text(PAD + 218, 105, "Russian text" if en else "русский текст", FS["small"], "ink")
    lx, px0, px1 = PAD, 330, W - 300
    mx = max(max(p["words_en"], p["words_ru"]) for p in P)
    for t in range(0, mx + 1, 2000):
        x = px0 + (px1 - px0) * t / mx
        s.raw("<line x1='%.1f' y1='%d' x2='%.1f' y2='%d' class='s-rule' stroke-width='1'/>" % (x, top - 14, x, top + row * len(P) - 8))
        s.text(x, top - 22, nf(t, lang), FS["small"], "muted", "middle")
    for i, p in enumerate(P):
        cy = top + i * row + 4
        s.text(lx, cy + 5, "%d · %s · %s" % (i + 1, p["date"], GENRE_SHORT[p["genre"]][L[lang]]), FS["small"], "ink", box=px0 - lx - 16)
        xe = px0 + (px1 - px0) * p["words_en"] / mx
        xr = px0 + (px1 - px0) * p["words_ru"] / mx
        s.raw("<line x1='%.1f' y1='%d' x2='%.1f' y2='%d' class='s-muted' stroke-width='2'/>" % (min(xe, xr), cy, max(xe, xr), cy))
        s.raw("<rect x='%.1f' y='%.1f' width='10' height='10' class='f-ru'/>" % (xr - 5, cy - 5))
        s.raw("<circle cx='%.1f' cy='%d' r='5.5' class='f-en'/>" % (xe, cy))
        note = "EN %s · RU %s" % (nf(p["words_en"], lang), nf(p["words_ru"], lang))
        if p["slug"] in CAPTION_ONLY:
            note += " · caption only" if en else " · только подпись"
        s.text(px1 + 18, cy + 5, note, FS["small"], "muted", box=W - px1 - 18 - PAD)
    para(s, PAD, top + row * len(P) + 30,
         ("Source: content.en.md and content.ru.md of each folder, words split on spaces. 'Caption only': the page is a video "
          "with a short caption; its meta.yaml records that the video was not transcribed.") if en else
         ("Источник: content.en.md и content.ru.md каждой папки, слова по пробелам. «Только подпись»: страница — видео с короткой "
          "подписью; её meta.yaml фиксирует, что видео не расшифровывалось."), FS["small"], W - 2 * PAD)
    return s.done()


# --- icons ----------------------------------------------------------------------------------------------------------
def icon(cls, body, title):
    css = ".t{fill:%s;stroke:%s}.g{stroke:%s}" % (PALETTE["panel"][0], PALETTE[cls][0], PALETTE[cls][0])
    dark = ".t{fill:%s;stroke:%s}.g{stroke:%s}" % (PALETTE["panel"][1], PALETTE[cls][1], PALETTE[cls][1])
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64" role="img">\n'
            "<title>%s</title>\n<desc>Navigation icon: %s.</desc>\n<style>%s@media (prefers-color-scheme: dark){%s}</style>\n"
            "<rect class='t' x='2' y='2' width='60' height='60' rx='12' stroke-width='3'/>\n"
            "<g class='g' fill='none' stroke-width='2.6' stroke-linecap='round' stroke-linejoin='round'>%s</g>\n</svg>\n"
            % (title, title, css, dark, body))


ICONS = {
    "catalog": ("interview", "<rect x='14' y='12' width='36' height='40' rx='4'/><path d='M21 22h22M21 30h22M21 38h22M21 46h12'/>", "catalog of pieces"),
    "views": ("explainer", "<circle cx='28' cy='28' r='13'/><path d='M38 38l12 12M23 28l4 4 7-8'/>", "what a piece rests on"),
    "contribute": ("practice-guide", "<path d='M16 48l4-12 20-20 8 8-20 20z'/><path d='M36 20l8 8'/>", "add or change"),
    "hub": ("muted", "<circle cx='32' cy='32' r='6'/><circle cx='32' cy='14' r='4'/><circle cx='49' cy='26' r='4'/><circle cx='43' cy='47' r='4'/>"
                     "<circle cx='21' cy='47' r='4'/><circle cx='15' cy='26' r='4'/><path d='M32 26V18M38 30l8-3M36 37l5 7M28 37l-5 7M26 30l-8-3'/>", "the hub"),
    "topics": ("practice-guide", "<rect x='13' y='14' width='16' height='16' rx='3'/><rect x='35' y='14' width='16' height='16' rx='3'/>"
                                 "<rect x='13' y='36' width='16' height='14' rx='3'/><rect x='35' y='36' width='16' height='14' rx='3'/>", "topics"),
    "documents": ("interview", "<rect x='16' y='12' width='32' height='40' rx='4'/><path d='M23 22h18M23 30h18M23 38h10'/>", "documents"),
    "navigation": ("explainer", "<path d='M20 14v36M20 22h10M20 34h10M20 46h10'/><rect x='30' y='17' width='20' height='10' rx='2'/>"
                                "<rect x='30' y='29' width='20' height='10' rx='2'/><rect x='30' y='41' width='20' height='10' rx='2'/>", "navigation"),
    "evidence": ("explainer", "<circle cx='28' cy='28' r='13'/><path d='M38 38l12 12M23 28l4 4 7-8'/>", "claims and evidence"),
    "ecosystem": ("interview", "<circle cx='32' cy='32' r='6'/><circle cx='32' cy='14' r='4'/><circle cx='48' cy='41' r='4'/>"
                               "<circle cx='16' cy='41' r='4'/><path d='M32 26V18M37 35l8 4M27 35l-8 4'/>", "ecosystem and IP"),
    "open": ("practice-guide", "<circle cx='32' cy='32' r='18'/><path d='M26 27a6 6 0 1 1 9 5c-2 1-3 2-3 4M32 43v2'/>", "open questions"),
    "figures": ("explainer", "<rect x='12' y='16' width='40' height='32' rx='4'/><path d='M12 38l11-10 9 8 7-6 13 10'/><circle cx='42' cy='25' r='3'/>", "figures"),
    "archive": ("muted", "<rect x='12' y='14' width='40' height='11' rx='3'/><path d='M16 25v25h32V25M26 34h12'/>", "archive"),
}


def outputs():
    out = {}
    for lang in ("en", "ru"):
        out["guide/assets/hub/banner.%s.svg" % lang] = banner(lang)
        out["guide/assets/hub/press-map.%s.svg" % lang] = press_map(lang)
        out["guide/assets/hub/voices.%s.svg" % lang] = voices(lang)
        out["guide/assets/hub/language-pairs.%s.svg" % lang] = language_pairs(lang)
    for name, (cls, body, title) in ICONS.items():
        out["guide/assets/icons/%s.svg" % name] = icon(cls, body, title)
    return out


def main():
    out = outputs()
    if "--check" in sys.argv:
        stale = [p for p, c in out.items() if not os.path.exists(os.path.join(ROOT, p))
                 or open(os.path.join(ROOT, p), encoding="utf-8").read() != c]
        for p in stale:
            print("stale:", p)
        return 1 if stale else 0
    for p, c in out.items():
        full = os.path.join(ROOT, p)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        open(full, "w", encoding="utf-8").write(c)
        print("wrote", p, len(c))
    return 0


if __name__ == "__main__":
    sys.exit(main())
