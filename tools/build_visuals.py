#!/usr/bin/env python3
"""Generates the showcase visuals of asrp.media-documents (never hand-edit the SVG output; edit this file).

    python3 tools/build_visuals.py

Output (English and Russian twin for every picture)
    guide/assets/banner/hero-banner.{en,ru}.svg           generated illustration, not a screenshot
    guide/assets/diagrams/topics-map.{en,ru}.svg          documents per topic (computed)
    guide/assets/diagrams/hub-flow.{en,ru}.svg            export -> migration -> document folders -> topics/catalog
    guide/assets/diagrams/evidence-layers.{en,ru}.svg     what the repository shows / what articles say / what is not here
    guide/assets/diagrams/doc-anatomy.{en,ru}.svg         the files of one documents/<slug>/ folder
    guide/assets/icons/*.svg                              navigation icons
    guide/assets/{banner,diagrams}/NAME-mobile.{en,ru}.svg  phone twin of every figure above: the same data, re-flowed
                                                          into one 480-wide column (tools/phonekit.py), offered on a
                                                          narrow screen by tools/mobile_pictures.py

Every number comes from tools/facts.py (computed from the repository). Text is measured and must fit
(the build aborts otherwise); a status is a word paired with a shape, never colour alone.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import *  # noqa: E402,F401,F403
import facts as factsmod  # noqa: E402
from phonekit import PAD, PFS_BODY, PFS_LEAD, PFS_MIN, PW, Phone  # noqa: E402

F = factsmod.facts()

TOPIC_NAMES = {
    "lucid-dreaming": ("Lucid Dreaming", "Осознанные сновидения"),
    "technology-and-ai": ("Technology and AI", "Технологии и ИИ"),
    "history-and-philosophy": ("History and Philosophy", "История и философия"),
    "health-and-sleep": ("Health and Sleep", "Здоровье и сон"),
    "blockjam-2025": ("BlockJam 2025", "BlockJam 2025"),
    "uap-and-cosmology": ("UAP and Cosmology", "UAP и космология"),
    "art-and-culture": ("Art and Culture", "Искусство и культура"),
    "markets-and-web3": ("Markets and Web3", "Рынки и Web3"),
    "research-methods": ("Research Methods", "Методы исследований"),
}

L = {"en": 0, "ru": 1}


def lang_pick(pair, lang):
    return pair[L[lang]]


def foot(cv, text_, bottom, color=MUTED):
    lines = wrap(text_, FS_SMALL, cv.w - 48)
    y = bottom - 20 * (len(lines) - 1)
    for i, ln in enumerate(lines):
        cv.label(24, y + 20 * i, ln, FS_SMALL, color, box=cv.w - 48)


# Footnotes of the figures (shared by each figure and its phone twin).
FOOT = {
    "topics": {"en": "Total: %d documents in %d topics. Source: documents/*/metadata.yaml (topic_slug)." % (F["docs"], F["topics"]),
               "ru": "Всего: %d документов в %d темах. Источник: documents/*/metadata.yaml (topic_slug)." % (F["docs"], F["topics"])},
    "flow": {"en": "The exports are named in metadata.yaml (source_exports); the three source export files are not in this repository.",
             "ru": "Экспорты названы в metadata.yaml (source_exports); трёх файлов экспорта источника в этом репозитории нет."},
    "evidence": {"en": "Articles are published media texts: they report views of their authors and are not verified scientific claims (README disclaimer).",
                 "ru": "Статьи это опубликованные медиатексты: они передают позиции авторов и не являются проверенными научными утверждениями (отказ от ответственности в README)."},
    "anatomy": {"en": "README.md is a card, not the article: full text is in content.en.md / content.ru.md.",
                "ru": "README.md это карточка, не статья: полный текст в content.en.md / content.ru.md."},
}


# The 1200 px banner is shown at 830 px on GitHub (scale 0.69): 13 px would read as 8.99 px, below the 9 px floor.
FS_BANNER_MIN = 14


def tint(col, alpha, base=BG1):
    """`col` at `alpha` over the dark canvas, as one solid colour: looks the same as fill-opacity, and the real
    background of the text stays measurable for the contrast check."""
    c, b = [int(col[i:i + 2], 16) for i in (1, 3, 5)], [int(base[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(round(alpha * ci + (1 - alpha) * bi) for ci, bi in zip(c, b))


# --- hero banner -----------------------------------------------------------------------------
BANNER_TEXT = {
        "en": ("ASRP Media Documents", "KNOWLEDGE HUB", "PUBLIC REPOSITORY · A CATALOG, NOT A STUDY",
               ["Migrated media, SMM and publication", "articles, by topic, in EN and RU"],
               ["{docs} documents · {topics} topics", "EN + RU bodies", "{image_meta} image records, no binaries"],
               "dot = documents of one topic"),
        "ru": ("Медиа-документы ASRP", "ХАБ ЗНАНИЙ", "ПУБЛИЧНЫЙ РЕПОЗИТОРИЙ · КАТАЛОГ, НЕ ИССЛЕДОВАНИЕ",
               ["Мигрированные медиа-, SMM- и публикационные", "статьи по темам, на EN и RU"],
               ["{docs} документов · {topics} тем", "тексты EN + RU", "{image_meta} записей об изображениях"],
               "точка = документ темы"),
}


def banner(lang):
    t = BANNER_TEXT[lang]
    desc = {
        "en": "Generated illustration, not a screenshot. A hub ring with {topics} topic nodes whose dots count the documents of each topic "
              "({counts}), the title, and three figures computed from the repository: {docs} documents in {topics} topics, English and "
              "Russian bodies, {image_meta} image metadata records without binaries.",
        "ru": "Сгенерированная иллюстрация, не скриншот. Кольцо хаба с {topics} узлами-темами, точки показывают число документов темы "
              "({counts}), заголовок и три числа, посчитанные по репозиторию: {docs} документов в {topics} темах, тексты на английском и "
              "русском, {image_meta} записей о метаданных изображений без бинарных файлов.",
    }[lang]
    items = list(F["topics_by_slug"].items())
    desc = desc.format(counts=", ".join(str(n) for _, n in items), **F)
    W, H = 1200, 330
    o = [svg_open(W, H, t[0], desc)]
    cx, cy, R = 270, 165, 110
    cols = [GOLD, TEAL, VIOLET, GREEN, BLUE, AMBER, GOLD, TEAL, VIOLET]
    o.append("<circle cx='%d' cy='%d' r='%d' fill='none' stroke='%s' stroke-opacity='0.55'/>" % (cx, cy, R, LINE))
    for i, (slug, n) in enumerate(items):
        a = math.radians(-90 + 360 * i / len(items))
        x, y = cx + R * math.cos(a), cy + R * math.sin(a)
        o.append("<line x1='%d' y1='%d' x2='%.1f' y2='%.1f' stroke='%s' stroke-width='1.4' stroke-opacity='0.7' stroke-dasharray='5 7'>"
                 "<animate attributeName='stroke-dashoffset' from='24' to='0' dur='%.1fs' repeatCount='indefinite'/></line>"
                 % (cx, cy, x, y, cols[i], 2.2 + 0.2 * i))
        o.append("<circle cx='%.1f' cy='%.1f' r='%d' fill='%s' stroke='%s' stroke-width='2.4'/>" % (x, y, 7 + 2 * n if n < 6 else 19, BG0, cols[i]))
        o.append(text("%.1f" % x, "%.1f" % (y + 5), str(n), FS_BANNER_MIN, INK, "middle", 700))
    o.append("<circle cx='%d' cy='%d' r='34' fill='%s' stroke='%s' stroke-width='2' filter='url(#glow)'/>" % (cx, cy, PANEL, TEAL))
    o.append(text(cx, cy + 6, "%d" % F["docs"], 20, INK, "middle", 800))
    tx = 520
    box = W - tx - 36
    o.append(text(tx, 66, t[1], FS_KICKER, TEAL, "start", 700, 2, box))
    o.append(text(W - 36, 36, t[2], FS_BANNER_MIN, MUTED, "end", 700, 1, 620))
    o.append(text(tx, 128, t[0], 46, INK, "start", 800, 0, box))
    for i, line in enumerate(t[3]):
        o.append(text(tx, 170 + 28 * i, line, 21, MUTED, "start", 400, 0, box))
    x = tx
    for i, chip in enumerate(t[4]):
        chip = chip.format(**F)
        w = text_width(chip, FS_KICKER, True) + 28
        if x + w > W - 30:
            raise SystemExit("chips overflow the banner: %r" % chip)
        col = [GOLD, TEAL, GREEN][i]
        o.append("<rect x='%.1f' y='246' width='%.1f' height='38' rx='19' fill='%s' stroke='%s'/>" % (x, w, tint(col, 0.08), col))
        o.append(text("%.1f" % (x + w / 2), 271, chip, FS_KICKER, INK, "middle", 700))
        x += w + 12
    o.append(text(24, H - 14, t[5], FS_BANNER_MIN, MUTED, "start", 400, 0, 460))
    o.append("</svg>\n")
    return "\n".join(o)


# --- topics map ------------------------------------------------------------------------------
def topics_map(lang):
    title = {"en": "Documents per topic", "ru": "Документов по темам"}[lang]
    sub = {"en": "Bar length = number of documents in the topic", "ru": "Длина полосы = число документов темы"}[lang]
    items = list(F["topics_by_slug"].items())
    desc = {"en": "Horizontal bars, one per topic, counted from documents/*/metadata.yaml: %s. Total %d documents."
                  % ("; ".join("%s %d" % (TOPIC_NAMES[s][0], n) for s, n in items), F["docs"]),
            "ru": "Горизонтальные полосы по темам, посчитаны по documents/*/metadata.yaml: %s. Всего %d документов."
                  % ("; ".join("%s %d" % (TOPIC_NAMES[s][1], n) for s, n in items), F["docs"])}[lang]
    W = 1000
    H = 120 + 42 * len(items) + 70
    cv = Canvas(W, H, title, desc, title, sub, {"en": "TOPICS", "ru": "ТЕМЫ"}[lang])
    maxn = max(n for _, n in items)
    x0, bw = 290, 560
    cols = [GOLD, TEAL, VIOLET, GREEN, BLUE, AMBER, GOLD, TEAL, VIOLET]
    for i, (slug, n) in enumerate(items):
        y = 100 + 42 * i
        cv.label(24, y + 22, lang_pick(TOPIC_NAMES[slug], lang), FS_BODY, INK, weight=600, box=250)
        w = bw * n / maxn
        cv.add("<rect x='%d' y='%d' width='%.1f' height='28' rx='8' fill='%s' fill-opacity='0.85'/>" % (x0, y, w, cols[i]))
        cv.label(x0 + w + 12, y + 21, str(n), FS_BODY, INK, weight=700)
    foot(cv, FOOT["topics"][lang], H - 18)
    return "\n".join(cv.o + ["</svg>\n"])


def flow_boxes(lang):
    """Status words and the four stage boxes of the hub flow (shared by the figure and its phone twin)."""
    en = lang == "en"
    st = {"absent": ("NOT IN THIS REPOSITORY", AMBER) if en else ("НЕТ В РЕПОЗИТОРИИ", AMBER),
          "avail": ("IN THIS REPOSITORY", GREEN) if en else ("ЕСТЬ В РЕПОЗИТОРИИ", GREEN)}
    boxes = [
        (("1 · Source exports", ["3 JSON files named in metadata.yaml", "documents, contents, drafts (export stamp 202606241032)"], st["absent"], VIOLET) if en else
         ("1 · Экспорты источника", ["3 JSON-файла из metadata.yaml", "документы, тексты, черновики (метка 202606241032)"], st["absent"], VIOLET)),
        (("2 · Migration filter", ["EN and RU bodies only", "image records: metadata only, no binaries"], st["avail"], TEAL) if en else
         ("2 · Фильтр миграции", ["только тексты EN и RU", "изображения: только метаданные, без бинарных файлов"], st["avail"], TEAL)),
        (("3 · documents/<slug>/", ["%d folders: card, bodies, index, metadata, images" % F["docs"], "traceability to the source id"], st["avail"], GOLD) if en else
         ("3 · documents/<slug>/", ["%d папок: карточка, тексты, index, метаданные, изображения" % F["docs"], "трассировка к исходному id"], st["avail"], GOLD)),
        (("4 · Topics and catalog", ["%d topic pages + documents/README.md" % F["topic_pages"], "entered from README.md"], st["avail"], GREEN) if en else
         ("4 · Темы и каталог", ["%d страниц тем + documents/README.md" % F["topic_pages"], "вход из README.md"], st["avail"], GREEN)),
    ]
    return st, boxes


# --- hub flow --------------------------------------------------------------------------------
def hub_flow(lang):
    en = lang == "en"
    title = "How the hub was made" if en else "Как собран хаб"
    sub = "From the platform exports to the pages you read" if en else "От экспортов платформы к страницам, которые вы читаете"
    desc = ("Four stages left to right. Stage 1: three source export files named in metadata.yaml, not stored in this repository (listed "
            "in .gitignore). Stage 2: migration filter, English and Russian bodies only, image metadata only. Stage 3: %d documents/<slug>/ folders. "
            "Stage 4: %d topic pages and the documents catalog, entered from README.md." % (F["docs"], F["topic_pages"])
            if en else
            "Четыре этапа слева направо. Этап 1: три файла экспорта из metadata.yaml, в репозитории не хранятся (перечислены в .gitignore). "
            "Этап 2: фильтр миграции, только тексты на английском и русском, для изображений только метаданные. Этап 3: %d папок documents/<slug>/. "
            "Этап 4: %d страниц тем и каталог документов, вход из README.md." % (F["docs"], F["topic_pages"]))
    W, H = 1180, 400
    cv = Canvas(W, H, title, desc, title, sub, "FLOW" if en else "ПОТОК")
    bw, gap, y = 256, 36, 110  # 4 boxes end 24 px inside the 1180 px canvas (was 1184: the last box was clipped)
    xs = [24 + i * (bw + gap) for i in range(4)]
    st, boxes = flow_boxes(lang)
    for x, (ttl, lines, status, col) in zip(xs, boxes):
        fit(ttl, 15, bw - 50, True)  # the title (from x + 14) must end before the status mark (from x + bw - 29)
        cv.box(x, y, bw, ttl, lines, [status], stroke=col, h=190, valign="top")
        cv.mark("no" if status is st["absent"] else "yes", x + bw - 22, y + 22, status[1])
    for i in range(3):
        cv.arrow([(xs[i] + bw, y + 95), (xs[i + 1], y + 95)], color=TEAL)
    foot(cv, FOOT["flow"][lang], H - 18)
    return "\n".join(cv.o + ["</svg>\n"])


def evidence_data(lang):
    """The three columns of the evidence figure (shared by the figure and its phone twin)."""
    en = lang == "en"
    if en:
        data = [("Shown by the repository", ["%d document folders in %d topics" % (F["docs"], F["topics"]),
                 "%d interviews · %d articles · %d research pieces" % (F["interview"], F["article"], F["research"]),
                 "EN and RU bodies for every document", "source id and timestamps per document (metadata.yaml)"]),
                ("Said inside articles", ["a patent application was submitted; something was \"patented\"",
                 "a trademark certificate is claimed", "health benefit of a method; classified archives",
                 "each statement is the author's; no document backs it here"]),
                ("Not in the repository", ["the 3 source export files", "image binaries (%d records, 0 files)" % F["image_meta"],
                 "patent and trademark documents or status", "any result, dataset or protocol"])]
    else:
        data = [("Показано репозиторием", ["%d папок документов в %d темах" % (F["docs"], F["topics"]),
                 "%d интервью · %d статей · %d исследовательских текстов" % (F["interview"], F["article"], F["research"]),
                 "тексты EN и RU для каждого документа", "исходный id и даты на документ (metadata.yaml)"]),
                ("Сказано внутри статей", ["подана заявка на патент; что-то «запатентовано»",
                 "заявлено свидетельство на товарный знак", "польза метода для здоровья; засекреченные архивы",
                 "каждое утверждение принадлежит автору; документа в репозитории нет"]),
                ("Нет в репозитории", ["3 файла экспорта источника", "бинарных изображений (%d записей, 0 файлов)" % F["image_meta"],
                 "документов и статуса по патентам и товарному знаку", "результатов, данных и протоколов"])]
    return data


# --- evidence layers -------------------------------------------------------------------------
def evidence(lang):
    en = lang == "en"
    title = "Three layers, never blended" if en else "Три слоя, которые не смешиваются"
    sub = "What the repository shows, what articles say, what is not here" if en else "Что показывает репозиторий, что говорят статьи, чего здесь нет"
    desc = ("Three columns. Left, shown by the repository: %d document folders, %d topics, %d interviews, %d articles, %d research pieces, "
            "traceability metadata. Middle, said inside articles and attributed to their authors: patent, trademark, health and classified-archive "
            "statements, none backed by a document here. Right, not in the repository: the export files, image binaries, patent and trademark documents."
            % (F["docs"], F["topics"], F["interview"], F["article"], F["research"]) if en else
            "Три колонки. Слева показано репозиторием: %d папок документов, %d тем, %d интервью, %d статей, %d исследовательских текстов, "
            "метаданные трассировки. В центре сказано внутри статей и приписано их авторам: заявления о патенте, товарном знаке, здоровье и "
            "засекреченном архиве, ни одно не подтверждено документом здесь. Справа чего нет в репозитории: файлов экспорта, изображений, "
            "документов о патентах и товарном знаке." % (F["docs"], F["topics"], F["interview"], F["article"], F["research"]))
    W, H = 1180, 440
    cv = Canvas(W, H, title, desc, title, sub, "EVIDENCE" if en else "ДОКАЗАТЕЛЬСТВА")
    bw, gap, y = 350, 40, 105
    xs = [24 + i * (bw + gap) for i in range(3)]
    cols = [GREEN, GOLD, AMBER]
    data = evidence_data(lang)
    for x, (ttl, lines), col, kind in zip(xs, data, cols, ("yes", "said", "no")):
        fit(ttl, 17, bw - 28 - 30, True)  # the title must clear the status mark in the top-right corner
        cv.box(x, y, bw, ttl, lines, [], stroke=col, h=250, valign="top", title_size=17)
        cv.mark(kind, x + bw - 24, y + 24, col)
    foot(cv, FOOT["evidence"][lang], H - 18)
    return "\n".join(cv.o + ["</svg>\n"])


def anatomy_parts(lang):
    """The five parts of a document folder (shared by the figure and its phone twin)."""
    en = lang == "en"
    parts = ([("README.md", "summary card", "%d" % F["doc_readmes"], GOLD), ("content.en.md", "English body", "%d" % F["en_bodies"], TEAL),
              ("content.ru.md", "Russian body", "%d" % F["ru_bodies"], TEAL), ("index.md", "EN + RU on one page", "%d" % F["index_md"], VIOLET),
              ("metadata.yaml", "source traceability", "%d" % F["docs"], GREEN)] if en else
             [("README.md", "карточка-сводка", "%d" % F["doc_readmes"], GOLD), ("content.en.md", "английский текст", "%d" % F["en_bodies"], TEAL),
              ("content.ru.md", "русский текст", "%d" % F["ru_bodies"], TEAL), ("index.md", "EN + RU на одной странице", "%d" % F["index_md"], VIOLET),
              ("metadata.yaml", "трассировка источника", "%d" % F["docs"], GREEN)])
    return parts


# --- anatomy of one document folder -----------------------------------------------------------
def anatomy(lang):
    en = lang == "en"
    title = "One document folder" if en else "Одна папка документа"
    sub = "documents/<slug>/ - the same five parts, %d times" % F["docs"] if en else "documents/<slug>/ - одни и те же пять частей, %d раз" % F["docs"]
    desc = ("A folder documents/<slug>/ with five parts: README.md summary card, content.en.md English body, content.ru.md Russian body, "
            "index.md both languages in one page, metadata.yaml source traceability, and images/<name>/metadata.yaml image records. "
            "Counts: %d cards, %d English bodies, %d Russian bodies, %d index pages, %d image records." % (
                F["doc_readmes"], F["en_bodies"], F["ru_bodies"], F["index_md"], F["image_meta"]) if en else
            "Папка documents/<slug>/ из пяти частей: README.md карточка, content.en.md английский текст, content.ru.md русский текст, "
            "index.md оба языка на одной странице, metadata.yaml трассировка источника, images/<имя>/metadata.yaml записи об изображениях. "
            "Количество: %d карточек, %d английских текстов, %d русских текстов, %d страниц index, %d записей об изображениях." % (
                F["doc_readmes"], F["en_bodies"], F["ru_bodies"], F["index_md"], F["image_meta"]))
    W, H = 1180, 330
    cv = Canvas(W, H, title, desc, title, sub, "ANATOMY" if en else "УСТРОЙСТВО")
    parts = anatomy_parts(lang)
    bw, gap = 200, 20
    for i, (name, what, n, col) in enumerate(parts):
        x = 24 + i * (bw + gap)
        cv.box(x, 105, bw, name, [what], [("%s %s" % (n, "files" if en else "файлов"), col)], stroke=col, h=110, center=True)
    cv.box(24, 235, 1132 - 0, ("images/<name>/metadata.yaml - %d image records, 0 binaries" % F["image_meta"]) if en else
           ("images/<имя>/metadata.yaml: %d записей, 0 файлов изображений" % F["image_meta"]), [], [], stroke=AMBER, h=48, center=True)
    foot(cv, FOOT["anatomy"][lang], H - 14)
    return "\n".join(cv.o + ["</svg>\n"])


# --- phone twins (tools/phonekit.py): the same data in one 480-wide column ----------------------
def meta_of(svg):
    """(title, desc) of a desktop figure, so a phone twin carries exactly the same text equivalent."""
    import html as _html
    import re as _re
    t = _re.search(r'<title id="t">(.*?)</title>', svg, _re.S).group(1)
    d = _re.search(r'<desc id="d">(.*?)</desc>', svg, _re.S).group(1)
    return _html.unescape(t), _html.unescape(d)


def phone_foot(cv, y, s):
    cv.rule(y - 8)
    return cv.para(PAD, y + 16, s, PFS_MIN, PW - 2 * PAD, MUTED)


def banner_mobile(lang):
    t = BANNER_TEXT[lang]
    title, desc = meta_of(banner(lang))
    cv = Phone(900, title, desc, t[0], " ".join(t[3]), t[1], title_size=32, sub_size=PFS_LEAD)
    y = cv.top
    for ln in t[2].split(" · "):
        cv.t(PAD, y + 6, ln, PFS_MIN, MUTED, weight=700, spacing=1)
        y += PFS_MIN + 9
    items = list(F["topics_by_slug"].items())
    cols = [GOLD, TEAL, VIOLET, GREEN, BLUE, AMBER, GOLD, TEAL, VIOLET]
    cx, R = PW / 2, 118
    cy = y + 22 + R
    cv.add("<circle cx='%d' cy='%.1f' r='%d' fill='none' stroke='%s' stroke-opacity='0.55'/>" % (cx, cy, R, LINE))
    for i, (slug, n) in enumerate(items):
        a = math.radians(-90 + 360 * i / len(items))
        x, yy = cx + R * math.cos(a), cy + R * math.sin(a)
        cv.add("<line x1='%d' y1='%.1f' x2='%.1f' y2='%.1f' stroke='%s' stroke-width='1.4' stroke-opacity='0.7' stroke-dasharray='5 7'>"
               "<animate attributeName='stroke-dashoffset' from='24' to='0' dur='%.1fs' repeatCount='indefinite'/></line>"
               % (cx, cy, x, yy, cols[i], 2.2 + 0.2 * i))
        cv.add("<circle cx='%.1f' cy='%.1f' r='%d' fill='%s' stroke='%s' stroke-width='2.4'/>" % (x, yy, 11 + 2 * n if n < 5 else 20, BG0, cols[i]))
        cv.t(x, yy + 5.5, str(n), PFS_MIN, INK, "middle", 700)
    cv.add("<circle cx='%d' cy='%.1f' r='36' fill='%s' stroke='%s' stroke-width='2' filter='url(#glow)'/>" % (cx, cy, PANEL, TEAL))
    cv.t(cx, cy + 8, "%d" % F["docs"], 22, INK, "middle", 800)
    y = cy + R + 44
    for i, chip in enumerate(t[4]):
        chip = chip.format(**F)
        w = text_width(chip, PFS_BODY, True) + 32
        col = [GOLD, TEAL, GREEN][i]
        cv.add("<rect x='%d' y='%.1f' width='%.1f' height='40' rx='20' fill='%s' stroke='%s'/>" % (PAD, y, w, tint(col, 0.08), col))
        cv.t(PAD + w / 2, y + 26, chip, PFS_BODY, INK, "middle", 700)
        y += 52
    cv.t(PAD, y + 14, t[5], PFS_MIN, MUTED)
    cv.fit_height(y + 18)
    return cv.done()


def topics_map_mobile(lang):
    title, desc = meta_of(topics_map(lang))
    sub = {"en": "Bar length = number of documents in the topic", "ru": "Длина полосы = число документов темы"}[lang]
    cv = Phone(1200, title, desc, title, sub, {"en": "TOPICS", "ru": "ТЕМЫ"}[lang])
    items = list(F["topics_by_slug"].items())
    maxn = max(n for _, n in items)
    cols = [GOLD, TEAL, VIOLET, GREEN, BLUE, AMBER, GOLD, TEAL, VIOLET]
    y = cv.top + 8
    bw = PW - 2 * PAD - 44
    for i, (slug, n) in enumerate(items):
        cv.t(PAD, y + 16, lang_pick(TOPIC_NAMES[slug], lang), PFS_BODY, INK, weight=600)
        w = bw * n / maxn
        cv.add("<rect x='%d' y='%.1f' width='%.1f' height='20' rx='6' fill='%s' fill-opacity='0.85'/>" % (PAD, y + 26, w, cols[i]))
        cv.t(PAD + w + 10, y + 42, str(n), PFS_BODY, INK, weight=700)
        y += 62
    y = phone_foot(cv, y + 8, FOOT["topics"][lang])
    cv.fit_height(y - 8)
    return cv.done()


def hub_flow_mobile(lang):
    en = lang == "en"
    title, desc = meta_of(hub_flow(lang))
    sub = "From the platform exports to the pages you read" if en else "От экспортов платформы к страницам, которые вы читаете"
    cv = Phone(1400, title, desc, title, sub, "FLOW" if en else "ПОТОК")
    st, boxes = flow_boxes(lang)
    y = cv.top + 4
    for i, (ttl, lines, status, col) in enumerate(boxes):
        bottom = cv.card(PAD, y, PW - 2 * PAD, ttl, lines, col, status, mark=("no" if status is st["absent"] else "yes", status[1]))
        if i < len(boxes) - 1:
            cv.arrow([(PW / 2, bottom + 2), (PW / 2, bottom + 30)], color=TEAL)
        y = bottom + 34
    y = phone_foot(cv, y + 8, FOOT["flow"][lang])
    cv.fit_height(y - 8)
    return cv.done()


def evidence_mobile(lang):
    en = lang == "en"
    title, desc = meta_of(evidence(lang))
    sub = "What the repository shows, what articles say, what is not here" if en else "Что показывает репозиторий, что говорят статьи, чего здесь нет"
    cv = Phone(1600, title, desc, title, sub, "EVIDENCE" if en else "ДОКАЗАТЕЛЬСТВА")
    y = cv.top + 4
    for (ttl, lines), col, kind in zip(evidence_data(lang), [GREEN, GOLD, AMBER], ("yes", "said", "no")):
        y = cv.card(PAD, y, PW - 2 * PAD, ttl, lines, col, mark=(kind, col)) + 16
    y = phone_foot(cv, y + 8, FOOT["evidence"][lang])
    cv.fit_height(y - 8)
    return cv.done()


def anatomy_mobile(lang):
    en = lang == "en"
    title, desc = meta_of(anatomy(lang))
    sub = "documents/<slug>/ - the same five parts, %d times" % F["docs"] if en else "documents/<slug>/ - одни и те же пять частей, %d раз" % F["docs"]
    cv = Phone(1400, title, desc, title, sub, "ANATOMY" if en else "УСТРОЙСТВО")
    y = cv.top + 4
    for name, what, n, col in anatomy_parts(lang):
        y = cv.card(PAD, y, PW - 2 * PAD, name, [what], col, ("%s %s" % (n, "files" if en else "файлов"), col)) + 12
    y = cv.card(PAD, y + 4, PW - 2 * PAD, "images/<name>/metadata.yaml" if en else "images/<имя>/metadata.yaml",
                [("%d image records, 0 binaries" if en else "%d записей, 0 файлов изображений") % F["image_meta"]], AMBER) + 16
    y = phone_foot(cv, y + 8, FOOT["anatomy"][lang])
    cv.fit_height(y - 8)
    return cv.done()


# --- icons -----------------------------------------------------------------------------------
# Same frame and line drawing as before, plus two small filled accents in other palette colours (the same idea as the
# icons of tools/build_hub_visuals.py), so every navigation icon carries three colours and the set stays uniform.
def icon(col, body, accents, title):
    return ("<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 0 64 64\" width=\"64\" height=\"64\" role=\"img\">\n"
            "<title>%s</title>\n<desc>Navigation icon: %s.</desc>\n<rect x=\"2\" y=\"2\" width=\"60\" height=\"60\" rx=\"12\" fill=\"#101826\" "
            "stroke=\"%s\" stroke-width=\"3\"/>\n%s\n<g fill='none' stroke='%s' stroke-width='2.6' stroke-linecap='round' "
            "stroke-linejoin='round'>%s</g>\n</svg>\n" % (title, title, col, accents, col, body))


def accent(x, y, w, h, rx, fill):
    return "<rect x='%s' y='%s' width='%s' height='%s' rx='%s' fill='%s'/>" % (x, y, w, h, rx, fill)


ICONS = {
    "hub": (TEAL, "<circle cx='32' cy='32' r='6'/><circle cx='32' cy='14' r='4'/><circle cx='49' cy='26' r='4'/><circle cx='43' cy='47' r='4'/>"
                  "<circle cx='21' cy='47' r='4'/><circle cx='15' cy='26' r='4'/><path d='M32 26V18M38 30l8-3M36 37l5 7M28 37l-5 7M26 30l-8-3'/>",
            accent(28, 28, 8, 8, 4, GOLD) + accent(30, 12, 4, 4, 2, VIOLET), "the hub"),
    "topics": (GOLD, "<rect x='13' y='14' width='16' height='16' rx='3'/><rect x='35' y='14' width='16' height='16' rx='3'/>"
                     "<rect x='13' y='36' width='16' height='14' rx='3'/><rect x='35' y='36' width='16' height='14' rx='3'/>",
               accent(17, 18, 8, 8, 1.5, TEAL) + accent(39, 39, 8, 8, 1.5, VIOLET), "topics"),
    "documents": (VIOLET, "<rect x='16' y='12' width='32' height='40' rx='4'/><path d='M23 22h18M23 30h18M23 38h10'/>",
                  accent(23, 43, 8, 4, 2, TEAL) + accent(33, 43, 8, 4, 2, GOLD), "documents"),
    "navigation": (GREEN, "<path d='M20 14v36M20 22h10M20 34h10M20 46h10'/><rect x='30' y='17' width='20' height='10' rx='2'/>"
                          "<rect x='30' y='29' width='20' height='10' rx='2'/><rect x='30' y='41' width='20' height='10' rx='2'/>",
                   accent(33, 20, 14, 4, 1, GOLD) + accent(33, 32, 8, 4, 1, TEAL), "navigation"),
    "evidence": (AMBER, "<circle cx='28' cy='28' r='13'/><path d='M38 38l12 12M23 28l4 4 7-8'/>",
                 accent(13, 48, 9, 4, 2, GREEN) + accent(25, 48, 9, 4, 2, TEAL), "claims and evidence"),
    "ecosystem": (BLUE, "<circle cx='32' cy='32' r='6'/><circle cx='32' cy='14' r='4'/><circle cx='48' cy='41' r='4'/>"
                        "<circle cx='16' cy='41' r='4'/><path d='M32 26V18M37 35l8 4M27 35l-8 4'/>",
                  accent(28, 28, 8, 8, 4, GOLD) + accent(30, 12, 4, 4, 2, TEAL), "ecosystem and IP"),
    "open": (GOLD, "<circle cx='32' cy='32' r='18'/><path d='M26 27a6 6 0 1 1 9 5c-2 1-3 2-3 4M32 43v2'/>",
             accent(45, 9, 6, 6, 3, VIOLET) + accent(51, 16, 4, 4, 2, TEAL), "open questions"),
    "figures": (TEAL, "<rect x='12' y='16' width='40' height='32' rx='4'/><path d='M12 38l11-10 9 8 7-6 13 10'/><circle cx='42' cy='25' r='3'/>",
                accent(39, 22, 6, 6, 3, GOLD) + accent(16, 42, 32, 3, 1.5, BLUE), "figures"),
    "archive": (MUTED, "<rect x='12' y='14' width='40' height='11' rx='3'/><path d='M16 25v25h32V25M26 34h12'/>",
                accent(26, 18, 12, 3, 1.5, GOLD) + accent(26, 40, 12, 4, 1, TEAL), "archive"),
}


def main():
    for lang in ("en", "ru"):
        write("guide/assets/banner/hero-banner.%s.svg" % lang, banner(lang))
        write("guide/assets/diagrams/topics-map.%s.svg" % lang, topics_map(lang))
        write("guide/assets/diagrams/hub-flow.%s.svg" % lang, hub_flow(lang))
        write("guide/assets/diagrams/evidence-layers.%s.svg" % lang, evidence(lang))
        write("guide/assets/diagrams/doc-anatomy.%s.svg" % lang, anatomy(lang))
        write("guide/assets/banner/hero-banner-mobile.%s.svg" % lang, banner_mobile(lang))
        write("guide/assets/diagrams/topics-map-mobile.%s.svg" % lang, topics_map_mobile(lang))
        write("guide/assets/diagrams/hub-flow-mobile.%s.svg" % lang, hub_flow_mobile(lang))
        write("guide/assets/diagrams/evidence-layers-mobile.%s.svg" % lang, evidence_mobile(lang))
        write("guide/assets/diagrams/doc-anatomy-mobile.%s.svg" % lang, anatomy_mobile(lang))
    for name, (col, body, accents, title) in ICONS.items():
        write("guide/assets/icons/%s.svg" % name, icon(col, body, accents, title))


if __name__ == "__main__":
    main()
