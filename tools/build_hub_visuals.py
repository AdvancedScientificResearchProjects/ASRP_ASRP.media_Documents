#!/usr/bin/env python3
"""Generates the pictures of every piece of this hub and its knowledge corner (never hand-edit the SVG output).

    python3 tools/build_hub_visuals.py           # write every picture
    python3 tools/build_hub_visuals.py --check   # exit 1 if a written picture differs from what this script builds

Drawn with tools/svgkit.py, in the same visual language as tools/build_visuals.py (dark ASRP canvas, svgkit tokens,
measured text). tools/build_visuals.py draws the showcase of the 29 export documents and is left as it was; this file
adds the pictures of all pieces (export and live site) and of the knowledge corner.

Output (an English and a Russian twin of every picture)
    guide/assets/hub/banner.{en,ru}.svg          every piece as a mark on one time line, shaped by genre
    guide/assets/hub/press-map.{en,ru}.svg       topics x publication month, one mark per piece
    guide/assets/hub/voices.{en,ru}.svg          whose words the findings are, at which evidence level; hub claims
                                                 and the verifier's result
    guide/assets/hub/language-pairs.{en,ru}.svg  English and Russian word counts of every piece, in date order
    guide/assets/icons/{catalog,views,contribute}.svg   navigation icons of the added pages
    guide/assets/hub/NAME-mobile.{en,ru}.svg     phone twin of each picture above: the same data re-flowed into one
                                                 480-wide column (tools/phonekit.py), offered on a narrow screen by
                                                 tools/mobile_pictures.py

Every number comes from tools/hub_facts.py (computed from documents/ and knowledge/). Rules kept here, beyond svgkit:
  * canvas width 1000 px, so the smallest text (13 px) stays above 9 px when GitHub shows it at 830 px;
  * no text sits on a coloured fill, only on the canvas or on a panel; a status is always a word, shape and colour
    only repeat it; only characters of the common Latin and Cyrillic fonts (no check marks or crosses as glyphs);
  * text boxes are collected and checked for overlap and for leaving the canvas: the build aborts on the first one.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import (AMBER, BG0, BLUE, FS_BODY, FS_KICKER, FS_MIN, FS_SMALL, GOLD, GREEN, INK, LINE, MUTED,  # noqa: E402
                    PANEL, ROOT, TEAL, VIOLET, Canvas, text, text_width, wrap)
import hub_facts  # noqa: E402
from phonekit import PAD, PFS_BODY, PFS_LEAD, PFS_MIN, PW, Phone, legend_rows  # noqa: E402

H = hub_facts.hub_facts()
K = H["corner"]
P = H["pieces"]
W = 1000
L = {"en": 0, "ru": 1}

GENRES = ("interview", "explainer", "practice-guide")
GENRE_NAME = {"interview": ("interview", "интервью"), "explainer": ("explainer", "разъясняющая статья"),
              "practice-guide": ("practice guide", "практическое руководство")}
GENRE_SHORT = {"interview": ("interview", "интервью"), "explainer": ("explainer", "статья"),
               "practice-guide": ("guide", "руководство")}
GENRE_COLOR = {"interview": TEAL, "explainer": VIOLET, "practice-guide": GOLD}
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
LEVELS = ["E0", "E1", "E2", "E3", "E4"]
LEVEL_COLOR = {"E0": AMBER, "E1": BLUE, "E2": GREEN, "E3": GREEN, "E4": GREEN}

for _t in H["topics_by_slug"]:
    if _t not in TOPIC_NAME:
        raise SystemExit("topic without a display name in build_hub_visuals.TOPIC_NAME: " + _t)
for _g in H["genres"]:
    if _g not in GENRE_NAME:
        raise SystemExit("genre without a display name in build_hub_visuals.GENRE_NAME: " + _g)
for _v in K["voice"]:
    if _v not in VOICE_NAME:
        raise SystemExit("voice without a display name in build_hub_visuals.VOICE_NAME: " + _v)

Y0 = int(H["first_year"])
MONTHS = (int(H["last_year"]) - Y0 + 1) * 12


def month_index(date):
    return (int(date[:4]) - Y0) * 12 + int(date[5:7]) - 1


def nf(n, lang):
    """Thousands separator: comma in English, a space in Russian."""
    s = "{:,}".format(n)
    return s if lang == "en" else s.replace(",", " ")


def ru_plural(n, one, few, many):
    if n % 10 == 1 and n % 100 != 11:
        return one
    if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14:
        return few
    return many


def pieces_word(n, lang):
    return ("piece" if n == 1 else "pieces") if lang == "en" else ru_plural(n, "материал", "материала", "материалов")


class Pic(Canvas):
    """svgkit Canvas that also records every text box: overlap and canvas bounds are checked before saving."""

    def __init__(self, h, title, desc, heading, sub, tag):
        self.boxes = []
        super().__init__(W, h, title, desc)
        self.t(24, 46, heading, 26, INK, weight=700, box=W - 48 - text_width(tag, FS_KICKER, True) - 2 * len(tag) - 30)
        self.t(24, 72, sub, FS_KICKER, MUTED, box=W - 48)
        self.t(W - 24, 46, tag, FS_KICKER, TEAL, "end", 700, spacing=2)

    def t(self, x, y, s, size=FS_BODY, fill=INK, anchor="start", weight=400, box=None, spacing=0):
        bold = weight >= 600
        w = text_width(s, size, bold) + spacing * len(s)
        x0 = x if anchor == "start" else (x - w / 2 if anchor == "middle" else x - w)
        if x0 < 8 or x0 + w > self.w - 8 or y + size * 0.3 > self.h - 6 or y - size < 4:
            raise SystemExit("text leaves the canvas: %r" % s)
        self.boxes.append((x0, y - size * 0.95, x0 + w, y + size * 0.3, s))
        self.add(text(x if isinstance(x, str) else "%.1f" % x, "%.1f" % y, s, size, fill, anchor, weight, spacing, box))
        return w

    def para(self, x, y, s, size, width, fill=MUTED, weight=400):
        lead = size + 7
        lines = wrap(s, size, width, weight >= 600)
        for i, ln in enumerate(lines):
            self.t(x, y + i * lead, ln, size, fill, "start", weight, width)
        return y + len(lines) * lead

    def glyph(self, genre, cx, cy, r=7):
        col = GENRE_COLOR[genre]
        if genre == "interview":
            self.add("<circle cx='%.1f' cy='%.1f' r='%.1f' fill='%s'/>" % (cx, cy, r, col))
        elif genre == "explainer":
            self.add("<rect x='%.1f' y='%.1f' width='%.1f' height='%.1f' fill='%s'/>" % (cx - r * .88, cy - r * .88, r * 1.76, r * 1.76, col))
        else:
            self.add("<path d='M%.1f %.1fL%.1f %.1fL%.1f %.1fL%.1f %.1fZ' fill='%s'/>"
                     % (cx, cy - r * 1.15, cx + r * 1.15, cy, cx, cy + r * 1.15, cx - r * 1.15, cy, col))

    def legend_genres(self, x, y, lang):
        for g in GENRES:
            if g not in H["genres"]:
                continue
            self.glyph(g, x + 7, y - 5)
            w = self.t(x + 20, y, "%s · %d" % (GENRE_NAME[g][L[lang]], H["genres"][g]), FS_SMALL, INK)
            x += 20 + w + 28
        return x

    def done(self):
        for i, a in enumerate(self.boxes):
            for b in self.boxes[i + 1:]:
                if min(a[2], b[2]) - max(a[0], b[0]) > 1 and min(a[3], b[3]) - max(a[1], b[1]) > 1:
                    raise SystemExit("text overlap: %r and %r" % (a[4], b[4]))
        return "\n".join(self.o + ["</svg>\n"])


def press_map_foot(lang):
    en = lang == "en"
    return ("Source: publication dates from documents/*/metadata.yaml (export) and meta.yaml (live site); topic and genre "
            "from knowledge/documents/*.yaml. Marks of one month stand side by side." if en else
            "Источник: даты публикации из documents/*/metadata.yaml (экспорт) и meta.yaml (сайт); тема и жанр из "
            "knowledge/documents/*.yaml. Знаки одного месяца стоят рядом.")


def voices_text(lang):
    """Intro, record-status sentence and footnote of the voices figure (shared with its phone twin)."""
    en = lang == "en"
    rs = K["record_status"]
    intro = ("Rows: who says it. Columns: how strong the support is, from E0 (said, nothing shown) to E4 "
             "(several independent studies)." if en else
             "Строки: кто говорит. Столбцы: насколько сильна опора, от E0 (сказано, ничего не показано) до E4 "
             "(несколько независимых исследований).")
    status = ("Is the record right? %s proven (the piece really says it, confirmed by a second agent; this does not make "
              "it true) · %s stated (rests on a retelling) · %s open (rejected by the check, kept for audit)."
              % (nf(rs.get("proven", 0), lang), nf(rs.get("stated", 0), lang), nf(rs.get("open", 0), lang)) if en else
              "Верна ли запись? proven %s (материал действительно это говорит, подтвердил второй агент; истинным это вывод "
              "не делает) · stated %s (опирается на пересказ) · open %s (отклонено проверкой, хранится для аудита)."
              % (nf(rs.get("proven", 0), lang), nf(rs.get("stated", 0), lang), nf(rs.get("open", 0), lang)))
    foot = ("Source: knowledge/findings/*.yaml (voice, evidence_level, record_status), knowledge/claims.yaml "
            "(verification.semantic). Nothing here is cleared for outward use: external is 'no' on every finding." if en else
            "Источник: knowledge/findings/*.yaml (voice, evidence_level, record_status), knowledge/claims.yaml "
            "(verification.semantic). Ничего здесь не разрешено для внешнего использования: у каждого вывода external - 'no'.")
    return intro, status, foot


def language_pairs_foot(lang):
    en = lang == "en"
    return ("Source: content.en.md and content.ru.md of each folder, words split on spaces. 'Caption only': the page is a "
            "video with a short caption; its meta.yaml records that the video was not transcribed." if en else
            "Источник: content.en.md и content.ru.md каждой папки, слова по пробелам. «Только подпись»: страница - видео с "
            "короткой подписью; её meta.yaml фиксирует, что видео не расшифровывалось.")


# --- 1. time line of all pieces ----------------------------------------------------------------------------------
def banner(lang):
    en = lang == "en"
    n = H["docs"]
    title = "ASRP.media pieces on one time line" if en else "Материалы ASRP.media на одной линии времени"
    sub = ("%d pieces, %s to %s, in English and in Russian" % (n, H["first_year"], H["last_year"]) if en else
           "%d %s, %s-%s, на английском и на русском" % (n, pieces_word(n, lang), H["first_year"], H["last_year"]))
    desc = ("Time line. %d pieces published by ASRP.media from %s to %s, each a mark at its publication month, shaped by genre: "
            "%s. By year: %s." % (n, H["first_date"], H["last_date"],
                                  ", ".join("%d %s" % (H["genres"][g], GENRE_NAME[g][0]) for g in GENRES if g in H["genres"]),
                                  ", ".join("%s %d" % (y, k) for y, k in H["years"].items())) if en else
            "Линия времени. %d %s ASRP.media с %s по %s, каждый отмечен в месяц публикации, форма по жанру: %s. По годам: %s."
            % (n, pieces_word(n, lang), H["first_date"], H["last_date"],
               ", ".join("%s %d" % (GENRE_NAME[g][1], H["genres"][g]) for g in GENRES if g in H["genres"]),
               ", ".join("%s - %d" % (y, k) for y, k in H["years"].items())))
    cv = Pic(350, title, desc, title, sub, "TIME LINE" if en else "ЛИНИЯ ВРЕМЕНИ")
    x0, x1, y = 40, W - 40, 262
    step = (x1 - x0) / MONTHS
    cv.panel(24, 100, W - 48, 196)
    cv.add("<line x1='%.1f' y1='%d' x2='%.1f' y2='%d' stroke='%s' stroke-width='2'/>" % (x0, y, x1, y, MUTED))
    for k in range(Y0, int(H["last_year"]) + 1):
        xs = x0 + (k - Y0) * 12 * step
        cv.add("<line x1='%.1f' y1='%d' x2='%.1f' y2='%d' stroke='%s' stroke-width='1'/>" % (xs, y - 140, xs, y + 8, LINE))
        m = H["years"].get(str(k), 0)
        cv.t(xs + 8, y + 24, "%d · %d %s" % (k, m, pieces_word(m, lang)), FS_SMALL, MUTED, weight=600, box=12 * step - 16)
    stack = {}
    for p in P:
        m = month_index(p["date"])
        k = stack.get(m, 0)
        stack[m] = k + 1
        cv.glyph(p["genre"], x0 + (m + .5) * step, y - 12 - k * 15, 6)
    if max(stack.values()) * 15 > 140:
        raise SystemExit("banner: too many pieces in one month for the time line height")
    cv.legend_genres(24, 330, lang)
    return cv.done()


# --- 2. topics over time -----------------------------------------------------------------------------------------
def press_map(lang):
    en = lang == "en"
    topics = list(H["topics_by_slug"].items())
    row, top = 44, 150
    title = "Topics over time" if en else "Темы во времени"
    sub = ("One mark per piece, at its publication month: %d pieces, %d topics" % (H["docs"], H["topics"]) if en else
           "Знак на материал в месяц публикации: материалов %d, тем %d" % (H["docs"], H["topics"]))
    desc = ("Press map: one row per topic, one mark per piece at its publication month, %s to %s. Rows: %s." % (
        H["first_date"], H["last_date"], "; ".join("%s %d" % (TOPIC_NAME[t][0], n) for t, n in topics)) if en else
        "Карта публикаций: строка на тему, знак на материал в месяц публикации, с %s по %s. Строки: %s." % (
        H["first_date"], H["last_date"], "; ".join("%s %d" % (TOPIC_NAME[t][1], n) for t, n in topics)))
    foot = press_map_foot(lang)
    nfoot = len(wrap(foot, FS_SMALL, W - 48))
    h = top + row * len(topics) + 66 + 20 * nfoot
    cv = Pic(h, title, desc, title, sub, "PRESS MAP" if en else "КАРТА ПУБЛИКАЦИЙ")
    lx, px0, px1 = 24, 300, W - 30
    step = (px1 - px0) / MONTHS
    for k in range(Y0, int(H["last_year"]) + 1):
        xs = px0 + (k - Y0) * 12 * step
        cv.add("<rect x='%.1f' y='%d' width='%.1f' height='%d' rx='8' fill='%s' fill-opacity='%s' stroke='%s'/>"
               % (xs + 2, top - 14, 12 * step - 4, row * len(topics) + 8, PANEL, 1 if (k - Y0) % 2 == 0 else 0.55, LINE))
        cv.t(xs + 10, top - 26, "%d" % k, FS_KICKER, GOLD, weight=700)
    for i, (t, n) in enumerate(topics):
        cy = top + i * row + row / 2 - 6
        if i:
            cv.add("<line x1='%d' y1='%.1f' x2='%d' y2='%.1f' stroke='%s' stroke-width='1'/>" % (lx, cy - row / 2, px1, cy - row / 2, LINE))
        cv.t(lx, cy + 5, TOPIC_NAME[t][L[lang]], FS_BODY, INK, weight=600, box=230)
        cv.t(px0 - 14, cy + 5, "%d" % n, FS_BODY, INK, "end", 700)
        placed = []
        for p in [p for p in P if p["topic"] == t]:
            cx = px0 + (month_index(p["date"]) + .5) * step
            while any(abs(cx - q) < 15 for q in placed):
                cx += 15
            if cx > px1 - 6:
                raise SystemExit("press map: mark leaves the plot")
            placed.append(cx)
            cv.glyph(p["genre"], cx, cy, 6.5)
    y = top + row * len(topics) + 30
    cv.legend_genres(24, y, lang)
    cv.para(24, y + 30, foot, FS_SMALL, W - 48)
    return cv.done()


# --- 3. whose words, how strong ----------------------------------------------------------------------------------
def voices(lang):
    en = lang == "en"
    vs = [v for v in ("speaker", "editor", "author", "none") if v in K["voice"]]
    top, row = 186, 56
    lx, gx = 24, 270
    cw = (W - 24 - gx) / len(LEVELS)
    title = "Whose words, and how strong" if en else "Чьи это слова и насколько они сильны"
    sub = ("%s findings of the knowledge corner, by voice and evidence level" % nf(K["findings"], lang) if en else
           "%s выводов уголка знаний по голосу и уровню доказательности" % nf(K["findings"], lang))
    rs = K["record_status"]
    desc = ("Findings of the knowledge corner (%d) by voice and evidence level: %s. Levels E2 to E4 hold no finding. Record status: "
            "%d proven, %d stated, %d open. Hub claims across pieces: %d, of which %d passed the independent check and %d failed "
            "it and are marked open." % (
                K["findings"], "; ".join("%s E0 %d, E1 %d" % (VOICE_NAME[v][0], K["voice_level"][v].get("E0", 0),
                                                            K["voice_level"][v].get("E1", 0)) for v in vs),
                rs.get("proven", 0), rs.get("stated", 0), rs.get("open", 0), K["claims"], K["claims_pass"], K["claims_fail"]) if en else
            "Выводы уголка знаний (%d) по голосу и уровню доказательности: %s. На уровнях E2-E4 выводов нет. Статус записи: "
            "proven %d, stated %d, open %d. Утверждения хаба по нескольким материалам: %d, из них %d прошли независимую "
            "проверку, %d не прошли и помечены open." % (
                K["findings"], "; ".join("%s E0 %d, E1 %d" % (VOICE_NAME[v][1], K["voice_level"][v].get("E0", 0),
                                                            K["voice_level"][v].get("E1", 0)) for v in vs),
                rs.get("proven", 0), rs.get("stated", 0), rs.get("open", 0), K["claims"], K["claims_pass"], K["claims_fail"]))
    intro, status, foot = voices_text(lang)
    n_status = len(wrap(status, FS_BODY, W - 48))
    n_foot = len(wrap(foot, FS_SMALL, W - 48))
    sq, gap = 15, 4
    per_row = int((W - 48 + gap) // (sq + gap))
    claim_rows = -(-K["claims"] // per_row)
    grid_bottom = top + row * len(vs)
    y_status = grid_bottom + 34
    y_claims = y_status + 22 * n_status + 16
    y_sq = y_claims + 14
    y_key = y_sq + claim_rows * (sq + gap) + 22
    y_foot = y_key + 32
    h = y_foot + 20 * n_foot + 6
    cv = Pic(h, title, desc, title, sub, "VOICES" if en else "ГОЛОСА")
    cv.para(24, 104, intro, FS_BODY, W - 48)
    mx = max(K["voice_level"][v].get(lv, 0) for v in vs for lv in LEVELS)
    for j, lv in enumerate(LEVELS):
        cv.t(gx + j * cw + cw / 2, top - 12, lv, FS_BODY, LEVEL_COLOR[lv], "middle", 700)
    for i, v in enumerate(vs):
        y = top + i * row
        cv.t(lx, y + row / 2 + 5, VOICE_NAME[v][L[lang]], FS_BODY, INK, weight=600, box=gx - lx - 80)
        cv.t(gx - 16, y + row / 2 + 5, nf(K["voice"][v], lang), FS_BODY, MUTED, "end", 700)
        for j, lv in enumerate(LEVELS):
            n = K["voice_level"][v].get(lv, 0)
            x = gx + j * cw
            cv.add("<rect x='%.1f' y='%d' width='%.1f' height='%d' rx='8' fill='%s' stroke='%s'/>" % (x + 4, y + 4, cw - 8, row - 8, PANEL, LINE))
            if n:
                cv.add("<rect x='%.1f' y='%d' width='%.1f' height='8' rx='3' fill='%s'/>"
                       % (x + 14, y + row - 18, max((cw - 28) * n / mx, 3), LEVEL_COLOR[lv]))
                cv.t(x + 14, y + 27, nf(n, lang), FS_BODY, INK, weight=700)
            else:
                cv.t(x + cw / 2, y + row / 2 + 5, "0 · none" if en else "0 · нет", FS_SMALL, MUTED, "middle")
    cv.para(24, y_status, status, FS_BODY, W - 48, INK)
    cv.t(24, y_claims, ("Claims that join several pieces: %d" % K["claims"]) if en else
         ("Утверждения, связывающие несколько материалов: %d" % K["claims"]), FS_BODY + 2, INK, weight=700, box=W - 48)
    for k in range(K["claims"]):
        x = 24 + (k % per_row) * (sq + gap)
        y = y_sq + (k // per_row) * (sq + gap)
        if k < K["claims_pass"]:
            cv.add("<rect x='%.1f' y='%d' width='%d' height='%d' rx='3' fill='%s'/>" % (x, y, sq, sq, GREEN))
        else:
            cv.add("<rect x='%.1f' y='%d' width='%d' height='%d' rx='3' fill='%s' stroke='%s' stroke-width='2'/>"
                   "<path d='M%.1f %dL%.1f %dM%.1f %dL%.1f %d' stroke='%s' stroke-width='2'/>"
                   % (x + 1, y + 1, sq - 2, sq - 2, BG0, AMBER, x + 5, y + 5, x + sq - 5, y + sq - 5, x + sq - 5, y + 5, x + 5, y + sq - 5, AMBER))
    cv.add("<rect x='24' y='%d' width='14' height='14' rx='3' fill='%s'/>" % (y_key - 12, GREEN))
    w = cv.t(46, y_key, ("filled: %d passed the second check" % K["claims_pass"]) if en else
             ("заливка: %d прошли вторую проверку" % K["claims_pass"]), FS_SMALL, INK, weight=600)
    kx = 46 + w + 30
    cv.add("<rect x='%.1f' y='%d' width='14' height='14' rx='3' fill='%s' stroke='%s' stroke-width='2'/>"
           "<path d='M%.1f %dL%.1f %dM%.1f %dL%.1f %d' stroke='%s' stroke-width='2'/>"
           % (kx, y_key - 12, BG0, AMBER, kx + 4, y_key - 8, kx + 10, y_key - 2, kx + 10, y_key - 8, kx + 4, y_key - 2, AMBER))
    cv.t(kx + 22, y_key, ("crossed: %d failed it, now open" % K["claims_fail"]) if en else
         ("крест: %d не прошли, теперь open" % K["claims_fail"]), FS_SMALL, INK, weight=600)
    cv.para(24, y_foot, foot, FS_SMALL, W - 48)
    if K["external_ok"]:
        raise SystemExit("voices: the footnote says no finding is external: ok, but %d are" % K["external_ok"])
    return cv.done()


# --- 4. two languages, piece by piece ----------------------------------------------------------------------------
def language_pairs(lang):
    en = lang == "en"
    top, row = 150, 25
    title = "Two languages, piece by piece" if en else "Два языка, материал за материалом"
    sub = ("Words per piece in each language. Total: EN %s · RU %s" % (nf(H["words_en"], lang), nf(H["words_ru"], lang)) if en else
           "Слов в каждом материале на двух языках. Всего: EN %s · RU %s" % (nf(H["words_en"], lang), nf(H["words_ru"], lang)))
    desc = ("Word counts of the English and Russian text of each of the %d pieces, in date order (number = catalog number). "
            "English %s words, Russian %s words in total." % (H["docs"], nf(H["words_en"], "en"), nf(H["words_ru"], "en")) if en else
            "Число слов английского и русского текста каждого из %d материалов, по дате (номер = номер в каталоге). "
            "Всего английских слов %s, русских %s." % (H["docs"], nf(H["words_en"], "ru"), nf(H["words_ru"], "ru")))
    foot = language_pairs_foot(lang)
    n_foot = len(wrap(foot, FS_SMALL, W - 48))
    h = top + row * len(P) + 24 + 20 * n_foot + 8
    cv = Pic(h, title, desc, title, sub, "LANGUAGES" if en else "ЯЗЫКИ")
    cv.add("<circle cx='30' cy='100' r='6' fill='%s'/>" % TEAL)
    w = cv.t(42, 105, "English text" if en else "английский текст", FS_SMALL, INK)
    cv.add("<rect x='%.1f' y='94' width='11' height='11' fill='%s'/>" % (42 + w + 30, AMBER))
    cv.t(42 + w + 48, 105, "Russian text" if en else "русский текст", FS_SMALL, INK)
    lx, px0, px1 = 24, 260, 730
    mx = max(max(p["words_en"], p["words_ru"]) for p in P)
    for t in range(0, mx + 1, 2000):
        x = px0 + (px1 - px0) * t / mx
        cv.add("<line x1='%.1f' y1='%d' x2='%.1f' y2='%d' stroke='%s' stroke-width='1'/>" % (x, top - 14, x, top + row * len(P) - 10, LINE))
        cv.t(x, top - 22, nf(t, lang), FS_SMALL, MUTED, "middle")
    for i, p in enumerate(P):
        cy = top + i * row + 4
        cv.t(lx, cy + 5, "%d · %s · %s" % (i + 1, p["date"], GENRE_SHORT[p["genre"]][L[lang]]), FS_SMALL, INK, box=px0 - lx - 16)
        xe = px0 + (px1 - px0) * p["words_en"] / mx
        xr = px0 + (px1 - px0) * p["words_ru"] / mx
        cv.add("<line x1='%.1f' y1='%d' x2='%.1f' y2='%d' stroke='%s' stroke-width='2'/>" % (min(xe, xr), cy, max(xe, xr), cy, MUTED))
        cv.add("<rect x='%.1f' y='%.1f' width='10' height='10' fill='%s'/>" % (xr - 5, cy - 5, AMBER))
        cv.add("<circle cx='%.1f' cy='%d' r='5.5' fill='%s'/>" % (xe, cy, TEAL))
        note = "EN %s · RU %s" % (nf(p["words_en"], lang), nf(p["words_ru"], lang))
        if p["caption_only"]:
            note += " · caption only" if en else " · только подпись"
        cv.t(px1 + 20, cy + 5, note, FS_SMALL, MUTED, box=W - px1 - 20 - 24)
    cv.para(24, top + row * len(P) + 24, foot, FS_SMALL, W - 48)
    return cv.done()


# --- phone twins (tools/phonekit.py): the same data in one 480-wide column ------------------------------------------
class PhonePic(Phone):
    glyph = Pic.glyph


def meta_of(svg):
    """(title, desc) of a desktop picture, so its phone twin carries exactly the same text equivalent."""
    import html as _html
    import re as _re
    return (_html.unescape(_re.search(r'<title id="t">(.*?)</title>', svg, _re.S).group(1)),
            _html.unescape(_re.search(r'<desc id="d">(.*?)</desc>', svg, _re.S).group(1)))


def phone_legend_genres(cv, y, lang):
    items = [((lambda g: lambda x, yy: cv.glyph(g, x, yy, 7))(g), "%s · %d" % (GENRE_NAME[g][L[lang]], H["genres"][g]))
             for g in GENRES if g in H["genres"]]
    return legend_rows(cv, PAD, y, items)


def phone_foot(cv, y, s):
    cv.rule(y - 8)
    return cv.para(PAD, y + 16, s, PFS_MIN, PW - 2 * PAD, MUTED)


def banner_mobile(lang):
    """Three year strips stacked, twelve months each; marks of one month stand on top of each other."""
    en = lang == "en"
    title, desc = meta_of(banner(lang))
    n = H["docs"]
    sub = ("%d pieces, %s to %s, in English and in Russian" % (n, H["first_year"], H["last_year"]) if en else
           "%d %s, %s-%s, на английском и на русском" % (n, pieces_word(n, lang), H["first_year"], H["last_year"]))
    cv = PhonePic(1600, title, desc, title, sub, "TIME LINE" if en else "ЛИНИЯ ВРЕМЕНИ")
    x0, x1 = PAD + 12, PW - PAD - 12
    step = (x1 - x0) / 12
    y = cv.top + 4
    for k in range(Y0, int(H["last_year"]) + 1):
        stack = {}
        for p in P:
            if int(p["date"][:4]) == k:
                stack[int(p["date"][5:7]) - 1] = stack.get(int(p["date"][5:7]) - 1, 0) + 1
        tall = max(stack.values() or [1]) * 16 + 20
        h = 36 + tall + 30
        cv.panel(PAD, y, PW - 2 * PAD, h)
        m = H["years"].get(str(k), 0)
        cv.t(PAD + 14, y + 26, "%d · %d %s" % (k, m, pieces_word(m, lang)), PFS_BODY, GOLD, weight=700)
        base = y + 36 + tall
        cv.add("<line x1='%.1f' y1='%.1f' x2='%.1f' y2='%.1f' stroke='%s' stroke-width='2'/>" % (x0, base, x1, base, MUTED))
        for q in range(13):
            cv.add("<line x1='%.1f' y1='%.1f' x2='%.1f' y2='%.1f' stroke='%s' stroke-width='1'/>"
                   % (x0 + q * step, base - 4, x0 + q * step, base + 4, LINE))
        for q in (0, 3, 6, 9):
            cv.t(x0 + (q + .5) * step, base + 22, ("Jan", "Apr", "Jul", "Oct")[q // 3] if en else ("янв", "апр", "июл", "окт")[q // 3],
                 PFS_MIN, MUTED, "middle")
        cnt = {}
        for p in P:
            if int(p["date"][:4]) == k:
                mi = int(p["date"][5:7]) - 1
                j = cnt.get(mi, 0)
                cnt[mi] = j + 1
                cv.glyph(p["genre"], x0 + (mi + .5) * step, base - 12 - j * 16, 6.5)
        y += h + 14
    y = phone_legend_genres(cv, y + 16, lang)
    cv.fit_height(y - 12)
    return cv.done()


def press_map_mobile(lang):
    """One block per topic: name and count on a line, below it the publication months as a strip of three years."""
    en = lang == "en"
    title, desc = meta_of(press_map(lang))
    sub = ("One mark per piece, at its publication month: %d pieces, %d topics" % (H["docs"], H["topics"]) if en else
           "Знак на материал в месяц публикации: материалов %d, тем %d" % (H["docs"], H["topics"]))
    cv = PhonePic(2000, title, desc, title, sub, "PRESS MAP" if en else "КАРТА ПУБЛИКАЦИЙ")
    px0, px1 = PAD + 8, PW - PAD - 8
    step = (px1 - px0) / MONTHS
    top = cv.top + 22
    topics = list(H["topics_by_slug"].items())
    row = 64
    for k in range(Y0, int(H["last_year"]) + 1):
        cv.t(px0 + (k - Y0) * 12 * step + 8, top - 8, "%d" % k, PFS_MIN + 1, GOLD, weight=700)
    for i, (t, n) in enumerate(topics):
        y = top + i * row
        cv.t(px0, y + 24, TOPIC_NAME[t][L[lang]], PFS_BODY, INK, weight=600)
        cv.t(px1, y + 24, "%d" % n, PFS_BODY, INK, "end", 700)
        cy = y + 46
        for k in range(Y0, int(H["last_year"]) + 1):  # one band per year under the name, as the desktop year columns
            xs = px0 + (k - Y0) * 12 * step
            cv.add("<rect x='%.1f' y='%d' width='%.1f' height='22' rx='6' fill='%s' fill-opacity='%s' stroke='%s'/>"
                   % (xs + 2, cy - 11, 12 * step - 4, PANEL, 1 if (k - Y0) % 2 == 0 else 0.55, LINE))
        placed = []
        for p in [p for p in P if p["topic"] == t]:
            c0 = px0 + (month_index(p["date"]) + .5) * step
            # nearest free place to the month, right first, then left (a narrow strip has no room to push right only)
            for cx in [c0 + d * 12 for k in range(40) for d in ((k + 1) // 2 * (1 if k % 2 else -1),)]:
                if px0 + 6 <= cx <= px1 - 6 and all(abs(cx - q) >= 12 for q in placed):
                    break
            else:
                raise SystemExit("press map (phone): no room for a mark")
            placed.append(cx)
            cv.glyph(p["genre"], cx, cy, 5.2)
    y = phone_legend_genres(cv, top + row * len(topics) + 34, lang)
    y = phone_foot(cv, y + 4, press_map_foot(lang))
    cv.fit_height(y - 8)
    return cv.done()


def voices_mobile(lang):
    """One card per voice with a bar per evidence level; the record status, the claims grid and its key below."""
    en = lang == "en"
    title, desc = meta_of(voices(lang))
    intro, status, foot = voices_text(lang)
    vs = [v for v in ("speaker", "editor", "author", "none") if v in K["voice"]]
    sub = ("%s findings of the knowledge corner, by voice and evidence level" % nf(K["findings"], lang) if en else
           "%s выводов уголка знаний по голосу и уровню доказательности" % nf(K["findings"], lang))
    cv = PhonePic(3000, title, desc, title, sub, "VOICES" if en else "ГОЛОСА")
    y = cv.para(PAD, cv.top + 8, intro, PFS_MIN, fill=MUTED) + 4
    mx = max(K["voice_level"][v].get(lv, 0) for v in vs for lv in LEVELS)
    bx, bw = PAD + 66, PW - 2 * PAD - 66 - 70
    for v in vs:
        used = [lv for lv in LEVELS if K["voice_level"][v].get(lv, 0)]
        empty = [lv for lv in LEVELS if lv not in used]
        h = 44 + 30 * len(used) + (28 if empty else 0) + 4
        cv.add("<rect x='%d' y='%.1f' width='%d' height='%d' rx='10' fill='%s' stroke='%s'/>" % (PAD, y, PW - 2 * PAD, h, PANEL, LINE))
        cv.t(PAD + 14, y + 28, VOICE_NAME[v][L[lang]], PFS_LEAD, INK, weight=700)
        cv.t(PW - PAD - 14, y + 28, nf(K["voice"][v], lang), PFS_LEAD, MUTED, "end", 700)
        yy = y + 44
        for lv in used:
            n = K["voice_level"][v][lv]
            cv.t(PAD + 14, yy + 17, lv, PFS_BODY, LEVEL_COLOR[lv], weight=700)
            cv.add("<rect x='%d' y='%.1f' width='%.1f' height='12' rx='4' fill='%s'/>" % (bx, yy + 6, max(bw * n / mx, 3), LEVEL_COLOR[lv]))
            cv.t(bx + max(bw * n / mx, 3) + 10, yy + 17, nf(n, lang), PFS_BODY, INK, weight=700)
            yy += 30
        if empty:
            cv.t(PAD + 14, yy + 17, "%s: 0 · %s" % (", ".join(empty), "none" if en else "нет"), PFS_MIN, MUTED)
        y += h + 12
    y = cv.para(PAD, y + 16, status, PFS_MIN + 1, fill=INK) + 8
    for ln in wrap(("Claims that join several pieces: %d" % K["claims"]) if en else
                   ("Утверждения, связывающие несколько материалов: %d" % K["claims"]), PFS_LEAD, PW - 2 * PAD, True):
        cv.t(PAD, y, ln, PFS_LEAD, INK, weight=700)
        y += PFS_LEAD + 8
    sq, gap = 17, 5
    per_row = int((PW - 2 * PAD + gap) // (sq + gap))
    for k in range(K["claims"]):
        x = PAD + (k % per_row) * (sq + gap)
        yy = y + (k // per_row) * (sq + gap)
        if k < K["claims_pass"]:
            cv.add("<rect x='%.1f' y='%.1f' width='%d' height='%d' rx='3' fill='%s'/>" % (x, yy, sq, sq, GREEN))
        else:
            cv.add("<rect x='%.1f' y='%.1f' width='%d' height='%d' rx='3' fill='%s' stroke='%s' stroke-width='2'/>"
                   "<path d='M%.1f %.1fL%.1f %.1fM%.1f %.1fL%.1f %.1f' stroke='%s' stroke-width='2'/>"
                   % (x + 1, yy + 1, sq - 2, sq - 2, BG0, AMBER, x + 5, yy + 5, x + sq - 5, yy + sq - 5, x + sq - 5, yy + 5, x + 5, yy + sq - 5, AMBER))
    y += -(-K["claims"] // per_row) * (sq + gap) + 24
    cv.add("<rect x='%d' y='%.1f' width='15' height='15' rx='3' fill='%s'/>" % (PAD, y - 13, GREEN))
    cv.t(PAD + 24, y, ("filled: %d passed the second check" % K["claims_pass"]) if en else
         ("заливка: %d прошли вторую проверку" % K["claims_pass"]), PFS_MIN, INK, weight=600)
    y += 28
    cv.add("<rect x='%d' y='%.1f' width='15' height='15' rx='3' fill='%s' stroke='%s' stroke-width='2'/>"
           "<path d='M%.1f %.1fL%.1f %.1fM%.1f %.1fL%.1f %.1f' stroke='%s' stroke-width='2'/>"
           % (PAD, y - 13, BG0, AMBER, PAD + 4, y - 9, PAD + 11, y - 2, PAD + 11, y - 9, PAD + 4, y - 2, AMBER))
    cv.t(PAD + 24, y, ("crossed: %d failed it, now open" % K["claims_fail"]) if en else
         ("крест: %d не прошли, теперь open" % K["claims_fail"]), PFS_MIN, INK, weight=600)
    y = phone_foot(cv, y + 30, foot)
    cv.fit_height(y - 8)
    return cv.done()


def language_pairs_mobile(lang):
    """Two lines per piece: number, date and genre with both word counts above; the two-dot bar below on a shared axis."""
    en = lang == "en"
    title, desc = meta_of(language_pairs(lang))
    sub = ("Words per piece in each language. Total: EN %s · RU %s" % (nf(H["words_en"], lang), nf(H["words_ru"], lang)) if en else
           "Слов в каждом материале на двух языках. Всего: EN %s · RU %s" % (nf(H["words_en"], lang), nf(H["words_ru"], lang)))
    cv = PhonePic(3000, title, desc, title, sub, "LANGUAGES" if en else "ЯЗЫКИ")
    y = cv.top + 6
    cv.add("<circle cx='%d' cy='%.1f' r='6' fill='%s'/>" % (PAD + 6, y - 5, TEAL))
    w = cv.t(PAD + 18, y, "English text" if en else "английский текст", PFS_MIN, INK)
    cv.add("<rect x='%.1f' y='%.1f' width='11' height='11' fill='%s'/>" % (PAD + 18 + w + 26, y - 11, AMBER))
    cv.t(PAD + 18 + w + 44, y, "Russian text" if en else "русский текст", PFS_MIN, INK)
    px0, px1 = PAD + 8, PW - PAD - 26
    mx = max(max(p["words_en"], p["words_ru"]) for p in P)
    top, row = y + 42, 46
    ticks = range(0, mx + 1, 4000)
    for t in ticks:
        cv.t(px0 + (px1 - px0) * t / mx, top - 12, nf(t, lang), PFS_MIN, MUTED, "middle" if t else "start")
    for i, p in enumerate(P):
        y0 = top + i * row
        cv.t(PAD, y0 + 18, "%d · %s · %s" % (i + 1, p["date"], GENRE_SHORT[p["genre"]][L[lang]]), PFS_MIN, INK)
        cv.t(PW - PAD, y0 + 18, "EN %s · RU %s" % (nf(p["words_en"], lang), nf(p["words_ru"], lang)), PFS_MIN, MUTED, "end")
        cy = y0 + 33
        for t in ticks:  # the grid runs only through the bar line of each piece, never through its text
            x = px0 + (px1 - px0) * t / mx
            cv.add("<line x1='%.1f' y1='%d' x2='%.1f' y2='%d' stroke='%s' stroke-width='1'/>" % (x, cy - 8, x, cy + 8, LINE))
        xe = px0 + (px1 - px0) * p["words_en"] / mx
        xr = px0 + (px1 - px0) * p["words_ru"] / mx
        cv.add("<line x1='%.1f' y1='%d' x2='%.1f' y2='%d' stroke='%s' stroke-width='2'/>" % (min(xe, xr), cy, max(xe, xr), cy, MUTED))
        cv.add("<rect x='%.1f' y='%.1f' width='10' height='10' fill='%s'/>" % (xr - 5, cy - 5, AMBER))
        cv.add("<circle cx='%.1f' cy='%d' r='5.5' fill='%s'/>" % (xe, cy, TEAL))
        if p["caption_only"]:
            cv.t(max(xe, xr) + 14, cy + 5, "caption only" if en else "только подпись", PFS_MIN, MUTED)
    y = phone_foot(cv, top + row * len(P) + 14, language_pairs_foot(lang))
    cv.fit_height(y - 8)
    return cv.done()


# --- icons (same frame as the icons of tools/build_visuals.py, plus filled accents) ------------------------------
def icon(col, body, accents, title):
    return ("<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 0 64 64\" width=\"64\" height=\"64\" role=\"img\">\n"
            "<title>%s</title>\n<desc>Navigation icon: %s.</desc>\n<rect x=\"2\" y=\"2\" width=\"60\" height=\"60\" rx=\"12\" fill=\"#101826\" "
            "stroke=\"%s\" stroke-width=\"3\"/>\n%s\n<g fill='none' stroke='%s' stroke-width='2.6' stroke-linecap='round' "
            "stroke-linejoin='round'>%s</g>\n</svg>\n" % (title, title, col, accents, col, body))


ICONS = {
    "catalog": (GOLD, "<rect x='14' y='12' width='36' height='40' rx='4'/><path d='M28 22h16M28 31h16M28 40h16'/>",
                "<rect x='19' y='18' width='6' height='6' rx='1' fill='%s'/><rect x='19' y='27' width='6' height='6' rx='1' fill='%s'/>"
                "<rect x='19' y='36' width='6' height='6' rx='1' fill='%s'/>" % (TEAL, VIOLET, GOLD), "catalog of pieces"),
    "views": (TEAL, "<circle cx='28' cy='28' r='14'/><path d='M38 38l12 12'/>",
              "<rect x='20' y='28' width='5' height='8' rx='1' fill='%s'/><rect x='27' y='22' width='5' height='14' rx='1' fill='%s'/>"
              % (AMBER, BLUE), "what a piece rests on"),
    "contribute": (VIOLET, "<path d='M18 48l3-11 19-19 8 8-19 19z'/><path d='M36 22l8 8'/>",
                   "<rect x='14' y='51' width='16' height='4' rx='2' fill='%s'/><rect x='34' y='51' width='16' height='4' rx='2' fill='%s'/>"
                   % (GREEN, GOLD), "add a piece or fix a record"),
}


def outputs():
    out = {}
    for lang in ("en", "ru"):
        out["guide/assets/hub/banner.%s.svg" % lang] = banner(lang)
        out["guide/assets/hub/press-map.%s.svg" % lang] = press_map(lang)
        out["guide/assets/hub/voices.%s.svg" % lang] = voices(lang)
        out["guide/assets/hub/language-pairs.%s.svg" % lang] = language_pairs(lang)
        out["guide/assets/hub/banner-mobile.%s.svg" % lang] = banner_mobile(lang)
        out["guide/assets/hub/press-map-mobile.%s.svg" % lang] = press_map_mobile(lang)
        out["guide/assets/hub/voices-mobile.%s.svg" % lang] = voices_mobile(lang)
        out["guide/assets/hub/language-pairs-mobile.%s.svg" % lang] = language_pairs_mobile(lang)
    for name, (col, body, accents, title) in ICONS.items():
        out["guide/assets/icons/%s.svg" % name] = icon(col, body, accents, title)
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
