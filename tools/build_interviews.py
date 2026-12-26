#!/usr/bin/env python3
"""Generates guide/INTERVIEWS.md and guide/INTERVIEWS.ru.md from tools/interviews.json (never edit the pages by hand).

    python3 tools/build_interviews.py

Standard library only. tests/test_interviews.py checks every quote and role wording against the document texts,
every record id against knowledge/, and that the pages are in sync.
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

T = {
    "en": dict(
        file="INTERVIEWS.md", title="Who says what in the interviews",
        nav="[English](INTERVIEWS.md) · [Русский](INTERVIEWS.ru.md) · [Guide](README.md)",
        warn=[
            "**An interview does not mean a partnership with ASRP, and it does not mean the speaker agrees with ASRP.**",
            "**A statement is not evidence.** A quote shows only that the published text prints these words as the speaker's.",
            "Nothing here is medical advice. Rows marked “health opinion” are the speaker's own view.",
            "This page covers the 18 documents typed `interview` in the repository, all published by ASRP.media; 17 are quoted. Two more conversations (with Denis Banchenko, “From the dark side of the force…”, typed `article`; with Alireza Sepehri, “Quantum Intelligence”) are not covered. Some speakers are tied to ASRP; see the column “Tie to ASRP”.",
            "Each interview is published in English and Russian. The repository does not record which language is the original, "
            "so a quote may be a translation. The Russian wording of each quote is on the Russian version of this page.",
        ],
        how="How the list was made: a selection of direct speech from the interview texts, each tied to a checked record of the "
            "[knowledge corner](../knowledge/README.md). It is not everything that was said. Personal and health details of speakers are left out. "
            "One interview (Dmitry Nelin, “Exiting the sandbox”) is left out: the questions address Dmitry, while the answers are headed “Anna Budanova”. One answer printed both in the interview with Professors Fan and Tan and in the interview with Anna Budanova is not given to either here.",
        speakers="Speakers", sh=["Speaker", "Specialty, in the words of the text", "Tie to ASRP", "Date of the record", "Text"],
        overview="Topics and speakers", oh=["Topic", "Who speaks (quotes)"],
        rh=["Speaker", "Quote", "How it is said", "Line", "Records"],
        conf=dict(assert_="states", opinion="gives an opinion", assume="assumes", doubt="doubts or limits", plan="plans"),
        health="health opinion", date_note="The date is when the record was created on the media platform; the date of the talk is not stated, except for JINR: the text says it was recorded on September 28, 2021. The tie to ASRP comes from the interview text, from the author lists of ASRP papers ([dream synchronisation](https://github.com/AdvancedScientificResearchProjects/ASRP_Research_Hub/tree/main/reports/banchenko-dream-synchronization), [forecasting](https://github.com/AdvancedScientificResearchProjects/ASRP_Research_Hub/tree/main/reports/forecasting-banchenko-technology), [stress](https://github.com/AdvancedScientificResearchProjects/ASRP_Research_Hub/tree/main/reports/grivtsova-stress-diagnostics), [GMS and GFS](https://github.com/AdvancedScientificResearchProjects/ASRP_Research_Hub/tree/main/reports/gms-gfs-architectural-whitepaper)) and from the [ASRP team page](https://github.com/AdvancedScientificResearchProjects/ASRP_Ecosystem_Marketing/blob/main/docs/TEAM.md); “not stated” means that none of them names one.",
        finding="finding", claim="claim", line="line", text="text",
    ),
    "ru": dict(
        file="INTERVIEWS.ru.md", title="Кто что говорит в интервью",
        nav="[English](INTERVIEWS.md) · [Русский](INTERVIEWS.ru.md) · [Гид](README.ru.md)",
        warn=[
            "**Интервью не означает ни партнёрства с ASRP, ни согласия собеседника с ASRP.**",
            "**Высказывание не является доказательством.** Цитата показывает только, что опубликованный текст приводит эти слова как слова собеседника.",
            "Здесь нет медицинских советов. Строки с пометкой «мнение о здоровье» — это личный взгляд говорящего.",
            "Страница охватывает 18 документов репозитория с типом `interview`, все опубликованы ASRP.media; цитируются 17. Ещё две беседы (с Денисом Банченко, «От тёмной стороны силы…», тип `article`; с Алирезой Сепехри, «Квантовый интеллект») не охвачены. Часть собеседников связана с ASRP, см. столбец «Связь с ASRP».",
            "Каждое интервью опубликовано на русском и английском. В репозитории не записано, какой язык исходный, "
            "поэтому цитата может быть переводом. Английская версия цитаты приведена в английском варианте страницы.",
        ],
        how="Как составлен список: выборка прямой речи из текстов интервью, каждая цитата привязана к проверенной записи "
            "[уголка знаний](../knowledge/README.md). Это не всё сказанное. Личные сведения и сведения о здоровье собеседников не берутся. "
            "Одно интервью (Дмитрий Нелин, «Выйти из песочницы») не включено: вопросы обращены к Дмитрию, а ответы подписаны «Анна Буданова». Один ответ, напечатанный и в интервью профессоров Фан и Тан, и в интервью Анны Будановой, здесь не приписан никому из них.",
        speakers="Собеседники", sh=["Собеседник", "Специальность словами текста", "Связь с ASRP", "Дата записи", "Текст"],
        overview="Темы и собеседники", oh=["Тема", "Кто говорит (число цитат)"],
        rh=["Собеседник", "Цитата", "Как сказано", "Строка", "Записи"],
        conf=dict(assert_="утверждает", opinion="высказывает мнение", assume="предполагает", doubt="сомневается или ограничивает", plan="планирует"),
        health="мнение о здоровье", date_note="Дата — это дата создания записи на медиаплатформе; дата самой беседы не указана, кроме ОИЯИ: по тексту, интервью записано 28 сентября 2021 года. Связь с ASRP взята из текста интервью, из списков авторов статей ASRP ([синхронизация снов](https://github.com/AdvancedScientificResearchProjects/ASRP_Research_Hub/tree/main/reports/banchenko-dream-synchronization), [прогнозирование](https://github.com/AdvancedScientificResearchProjects/ASRP_Research_Hub/tree/main/reports/forecasting-banchenko-technology), [стресс](https://github.com/AdvancedScientificResearchProjects/ASRP_Research_Hub/tree/main/reports/grivtsova-stress-diagnostics), [GMS и GFS](https://github.com/AdvancedScientificResearchProjects/ASRP_Research_Hub/tree/main/reports/gms-gfs-architectural-whitepaper)) и со [странице команды ASRP](https://github.com/AdvancedScientificResearchProjects/ASRP_Ecosystem_Marketing/blob/main/docs/TEAM.md); «не названа» значит, что её нет ни в одном из этих источников.",
        finding="находка", claim="утверждение", line="строка", text="текст",
    ),
}


BLOB = "https://github.com/AdvancedScientificResearchProjects/ASRP_ASRP.media_Documents/blob/main/documents/%s/content.%s.md?plain=1#L%d"


def cell(s):
    return s.replace("|", "\\|")


def table(head, body):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(r) + " |" for r in body] + [""]


def link(doc, lang):
    return "../documents/%s/content.%s.md" % (doc, lang)


def page(data, lang):
    t = T[lang]
    sp = data["speakers"]
    rows = data["statements"]
    out = ["<!-- Generated by tools/build_interviews.py from tools/interviews.json. Do not edit by hand. -->",
           "# " + t["title"], "", t["nav"], ""]
    out += ["> " + w + "\n>" for w in t["warn"][:-1]] + ["> " + t["warn"][-1], ""]
    out += [t["how"], "", "## " + t["speakers"], "", t["date_note"], ""]
    body = []
    for s in sp.values():
        role = "; ".join("«%s»" % r["text"] if lang == "ru" else "“%s”" % r["text"] for r in s["role_" + lang]) or ("не названа" if lang == "ru" else "not stated")
        body.append([cell(s["name_" + lang]), cell(role), cell(s["tie_" + lang]), s["record_date"],
                     "[%s](%s)" % (t["text"], link(s["doc"], lang))])
    out += table(t["sh"], body)
    out += ["## " + t["overview"], ""]
    body = []
    for topic in data["topics"]:
        count = {}
        for r in rows:
            if r["topic"] == topic["id"]:
                count[r["speaker"]] = count.get(r["speaker"], 0) + 1
        body.append(["[%s](#%s)" % (topic[lang], topic["id"]),
                     ", ".join("%s (%d)" % (sp[k]["name_" + lang], n) for k, n in count.items())])
    out += table(t["oh"], body)
    for topic in data["topics"]:
        out += ['<a id="%s"></a>' % topic["id"], "", "## " + topic[lang], ""]
        body = []
        for r in rows:
            if r["topic"] != topic["id"]:
                continue
            how = t["conf"][r["confidence"]] + ("; **%s**" % t["health"] if r["health"] else "") + ("<br>" + r["note_" + lang] if r.get("note_" + lang) else "")
            n = r["line_" + lang]
            where = "[%s %d](%s)" % (t["line"], n, BLOB % (r["doc"], lang, n))
            ids = ["%s [`%s`](../knowledge/findings/%s.yaml)" % (t["finding"], f, r["doc"]) for f in [r["finding"]] + r.get("more", [])]
            ids += ["%s [`%s`](../knowledge/claims.yaml)" % (t["claim"], c) for c in r["claims"]]
            quote = ("«%s»" if lang == "ru" else "“%s”") % r[lang]
            body.append([cell(sp[r["speaker"]]["name_" + lang]), cell(quote), how, where, "<br>".join(ids)])
        out += table(t["rh"], body)
    return "\n".join(out).rstrip() + "\n"


def build():
    with open(os.path.join(ROOT, "tools", "interviews.json"), encoding="utf-8") as f:
        data = json.load(f)
    return {T[lang]["file"]: page(data, lang) for lang in T}


if __name__ == "__main__":
    for name, text in build().items():
        with open(os.path.join(ROOT, "guide", name), "w", encoding="utf-8") as f:
            f.write(text)
        print("wrote guide/" + name)
