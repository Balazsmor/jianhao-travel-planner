# -*- coding: utf-8 -*-
"""i18n.py —— 路书工具链的语言层（zh=默认中文版，de=德语版 / Deutsche Sprachvariante）

Wofür: Das Werkzeug war fest auf Chinesisch verdrahtet (Vorlage, Generator, Prüfregeln,
Datenwerte). Diese Datei bündelt alles Sprachabhängige an einer Stelle:

  1. lang_of(data)         -> "zh" | "de"   (Schalter: meta.lang, fehlt = "zh")
  2. normalize(data)       -> Kopie mit kanonischen Enum-Werten. Deutsche Datenwerte
                              ("pro Person", "Hauptwahl", "Frühstück" …) werden auf die
                              kanonischen Werte gemappt, die Validator/Generator intern prüfen.
                              Die Datei auf der Platte bleibt unverändert (deutsch).
  3. display(kind, value, lang)  kanonischer Wert -> Anzeige in der Zielsprache
  4. skeleton_path(lang)   Basisskelett je Sprache (gleiches CSS, gleicher Fingerabdruck)
  5. UI[lang]              Texte des Generators (gen_roadbook.py)
  6. CHECK[lang]           Prüfwörter des Abnahme-Checks (checklist.py) und der Datenprüfung (V25)
  7. detect_html_lang(html) Sprache eines fertigen Roadbooks (<html lang="de">)

中文说明：zh 路径的全部取值与 v1.20 原文逐字相同（重构不改中文成品）；de 为新增语言。
新增语言=在本文件补一套 UI/CHECK/ENUM_ALIASES + assets 下补一份同 CSS 的骨架，工具代码不再散落硬编码。
"""
import copy
import os
import re

DEFAULT_LANG = "zh"
SUPPORTED = ("zh", "de")

_ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
SKELETONS = {
    "zh": "路书_基准骨架.html",
    "de": "roadbook_skeleton_de.html",
}


def lang_of(data):
    """meta.lang 读取；缺省/非法值 = zh（存量数据零改动）。"""
    lg = ((data or {}).get("meta") or {}).get("lang") or DEFAULT_LANG
    return lg if lg in SUPPORTED else DEFAULT_LANG


def skeleton_path(lang):
    return os.path.join(_ASSETS, SKELETONS.get(lang, SKELETONS[DEFAULT_LANG]))


def detect_html_lang(html):
    m = re.search(r'<html[^>]*\blang="([a-zA-Z]{2})', html or "")
    lg = (m.group(1).lower() if m else DEFAULT_LANG)
    return lg if lg in SUPPORTED else DEFAULT_LANG


# ---------------------------------------------------------------------------
# Datenwerte (Enums): Sprache -> {Feldart: {Anzeige/Eingabe: kanonisch}}
# ---------------------------------------------------------------------------
ENUM_ALIASES = {
    "de": {
        "tier": {"Hauptwahl": "主选", "Alternative": "备选", "Optional": "可选"},
        "unit": {"pro Person": "每人", "pro Zimmernacht": "每间夜", "pro Nacht": "每晚",
                 "pro Mal": "每次", "pro Tag": "每天", "pauschal": "每单"},
        "price_mode": {"inkl. Steuern": "含税", "netto + Steuer": "净价+税"},
        "pay_status": {"bezahlt": "已付", "offen": "待付"},
        "category": {"Flug": "机票", "Visum": "签证", "Unterkunft": "住宿",
                     "Fernverkehr": "城际交通", "Nahverkehr": "市内交通", "Eintritt": "门票",
                     "Essen": "餐饮", "Sonstiges": "杂项"},
        "meal": {"Frühstück": "早餐", "Mittagessen": "午餐", "Abendessen": "晚餐"},
        "reservation": {"Pflicht": "必须", "empfohlen": "建议", "nicht nötig": "免预约"},
    },
}


def _alias(lang, kind, val):
    m = (ENUM_ALIASES.get(lang) or {}).get(kind) or {}
    return m.get(val, val) if isinstance(val, str) else val


# Anzeige-Etiketten, die vom deutschen Datenwert abweichen: Der Datenwert bleibt „Eintritt“,
# im Budget stehen unter 门票 aber auch Touren und Guides – „Eintritt“ allein wäre irreführend.
DISPLAY_LABELS = {
    "de": {"category": {"门票": "Touren und Eintritte"}},
}


def display(kind, val, lang):
    """kanonischer Wert -> Anzeige (de); zh = unverändert."""
    if lang == DEFAULT_LANG:
        return val
    lab = ((DISPLAY_LABELS.get(lang) or {}).get(kind) or {}).get(val)
    if lab:
        return lab
    rev = {v: k for k, v in ((ENUM_ALIASES.get(lang) or {}).get(kind) or {}).items()}
    return rev.get(val, val)


def normalize(data):
    """Gibt eine Kopie mit kanonischen Enum-Werten zurück (zh-Daten: unverändert, keine Kopie nötig).
    Nur Lesepfade (validate/gen/outline) normalisieren; schreibende Werkzeuge (route_map, fetch_images)
    lesen die Rohdaten, damit die Datei deutsch bleibt."""
    lang = lang_of(data)
    if lang == DEFAULT_LANG:
        return data
    d = copy.deepcopy(data)
    for e in d.get("expenses") or []:
        for k in ("tier", "unit", "price_mode", "pay_status", "category"):
            if k in e:
                e[k] = _alias(lang, k, e[k])
    for t in d.get("tickets") or []:
        ap = t.get("applicability")
        if isinstance(ap, dict) and "reservation" in ap:
            ap["reservation"] = _alias(lang, "reservation", ap["reservation"])
    for m in d.get("meals") or []:
        ap = m.get("applicability")
        if isinstance(ap, dict) and "meal_type" in ap:
            ap["meal_type"] = _alias(lang, "meal", ap["meal_type"])
    for dy in d.get("days") or []:
        ml = dy.get("meals")
        if isinstance(ml, dict):
            dy["meals"] = {_alias(lang, "meal", k): v for k, v in ml.items()}
    return d


# ---------------------------------------------------------------------------
# Generator-Texte (gen_roadbook.py). zh-Werte = v1.20-Originaltexte, wörtlich.
# ---------------------------------------------------------------------------
UI = {
    "zh": {
        "colon": "：",
        "cam_row": "📷 位置：%s｜时段：%s｜拍法：%s",
        "today_badge": "· 今天",
        "day_idx": "DAY %d · %s",
        "brief_label": "今日速览",
        "planb_label": "当日 Plan B：",
        "knowhow_label": "你知道吗",
        "pending_mark": "【待核实】",
        "about": "约 %02d:%02d",
        "brief_head": ["段", "时间窗", "方式与时长", "边界与余量"],
        "dur": "（%dh%02dm）",
        "ticket_fallback": "【未核实】跨日/预约规则以官方小程序为准",
        "nav_day": "第 %d 天 · ",
        "days_label": "%d 天 %d 晚",
        "logo_sub": "%s · %d 人",
        "pax": "%d 人",
        "footer_h2": "%s路书 · %s",
        "from_dates_pax": "%s出发 · %s · %d 人",
        "from_dates": "%s出发 · %s",
        "photo_credit": "配图来源与授权由制作者逐张核对申报（实拍图在图注标来源；非实拍图须标「（示意）」）",
        "route_credit": "动线为示意图，非等比例",
        "photo_credit_source": "以各图注标注为准",
        "placeholder": ("本板块（%s）还没有可渲染的内容。生成器按三步取值：先看 %s_structured，"
                        "再看 blocks.%s 里的现成 HTML，两处都空才落到这段占位。"
                        "请补上结构化字段，或在 blocks 里给出这一板块的正文；不要留空注释交差。"),
        "sec_labels": {"sos": "应急", "boost": "备选", "gift": "特产", "drive": "路程",
                       "stay": "住宿", "ticket": "门票", "tips": "提示", "eat": "美食"},
        # ---- 预算 r_cost ----
        "cost_eyebrow": "心里有数",
        "cost_h2": "预算（主案口径）",
        "cost_lead": ("口径=主案全链花销（不含购物与替代差额，替代见尾注）；金额为实查/估算，"
                      "估算项逐条标注；自选项单列不进合计；1 人出行合计即人均%s。"),
        "cost_fx_note": "；全程 CNY 按 1:1 计（无外币支出，fx 表省略）",
        "cost_th": "<tr><th>项</th><th>估算（%s）</th><th>说明/来源</th></tr>",
        "cost_total": "合计 %s%s",
        "cost_per": "人均 %s",
        "cost_big": "大头项",
        "cost_per_one": "（人均同额）",
        "cost_per_n": "（%d 人分摊）",
        "cost_big_fmt": "%s %.0f 元",
        "cost_pend": "⚠ 待核未计入合计：",
        "cost_opt": "<b>自选另计</b>：%s——不进主线合计。%s",
        "cost_opt_none": "无",
        "unit_suffix": {"每人": "/人", "每间夜": "/晚", "每晚": "/晚", "每天": "/天"},
        "cost_formula": "（%s%s ×%s = %.0f）",
        "money_cny": "%.0f 元",
        "overview_tier": {"fast": "快速档", "standard": "标准档", "premium": "精装档"},
    },
    "de": {
        "colon": ": ",
        "cam_row": "📷 Standort: %s | Zeit: %s | Aufnahme: %s",
        "today_badge": "· Heute",
        "day_idx": "TAG %d · %s",
        "brief_label": "Heute kompakt",
        "planb_label": "Plan B für heute: ",
        "knowhow_label": "Schon gewusst",
        "pending_mark": "[noch prüfen]",
        "about": "ca. %02d:%02d",
        "brief_head": ["Abschnitt", "Zeitfenster", "Wie & wie lange", "Grenzen & Puffer"],
        "dur": " (%d:%02d h)",
        "ticket_fallback": "[ungeprüft] Regeln vor Ort erfragen",
        "nav_day": "Tag %d · ",
        "days_label": "%d Tage · %d Nächte",
        "logo_sub": "%s · %d Personen",
        "pax": "%d Personen",
        "footer_h2": "Roadbook %s · %s",
        "from_dates_pax": "Ab %s · %s · %d Personen",
        "from_dates": "Ab %s · %s",
        "photo_credit": ("Fotos: je Bild in der Bildunterschrift mit Fotograf und Lizenz angegeben; "
                         "Symbolbilder sind mit „(Symbolbild)“ markiert"),
        "route_credit": "Karten schematisch, nicht maßstabsgetreu",
        "photo_credit_source": "siehe Bildunterschriften",
        "placeholder": ("Dieser Abschnitt (%s) hat noch keinen Inhalt. Der Generator sucht zuerst "
                        "%s_structured, dann fertiges HTML in blocks.%s; erst wenn beides fehlt, "
                        "erscheint dieser Platzhalter. Bitte die strukturierten Daten ergänzen."),
        "sec_labels": {"sos": "Notfall", "boost": "Extras", "gift": "Mitbringsel", "drive": "Wege",
                       "stay": "Unterkunft", "ticket": "Tickets", "tips": "Tipps", "eat": "Essen"},
        # ---- Budget r_cost ----
        "cost_eyebrow": "Budget · ehrlich gerechnet",
        "cost_h2": "Budget für den Hauptplan",
        "cost_lead": ("Gerechnet ist der Hauptplan komplett (ohne Shopping und ohne Alternativen); "
                      "jede Zeile nennt ihre Quelle, Schätzungen sind als solche markiert; Optionales "
                      "steht unten extra und ist nicht in der Summe%s."),
        "cost_fx_note": "",
        "cost_th": "<tr><th>Posten</th><th>Betrag (%s)</th><th>Hinweis / Quelle</th></tr>",
        "cost_total": "Summe %s%s",
        "cost_per": "pro Person %s",
        "cost_big": "größter Posten",
        "cost_per_one": " (= pro Person)",
        "cost_per_n": " (für %d Personen)",
        "cost_big_fmt": "%s %.0f %s",
        "cost_pend": "⚠ Noch offen, nicht in der Summe:",
        "cost_opt": "<b>Optional, extra</b>: %s – nicht in der Summe. %s",
        "cost_opt_none": "keine",
        "unit_suffix": {"每人": "/Pers.", "每间夜": "/Nacht", "每晚": "/Nacht", "每天": "/Tag"},
        "cost_formula": " (%s%s ×%s = %.0f)",
        "money_cny": "%.0f CNY",
        "overview_tier": {"fast": "kompakt", "standard": "Standard", "premium": "ausführlich"},
        "cost_cat_th": "<tr><th>Kategorie</th><th>Summe (%s)</th><th>pro Person</th></tr>",
        "cost_cat_title": "Nach Kategorien",
        "cost_wo": "ohne %s: %s pro Person",
    },
}


def ui(lang):
    return UI.get(lang, UI[DEFAULT_LANG])


def fmt_num(x, lang):
    """Ganzzahl mit Tausendertrennzeichen: de 1.234 / zh 1234 (zh unverändert)."""
    if lang == "de":
        return "{:,.0f}".format(x).replace(",", ".")
    return "%.0f" % x


# ---------------------------------------------------------------------------
# Prüfwörter (checklist.py / validate V25). zh = v1.20-Originalwörter.
# ---------------------------------------------------------------------------
CHECK = {
    "zh": {
        "meals": ("早餐", "午餐", "晚餐"),
        "meal_window": 18,
        "stay_words": ["酒店", "饭店", "宾馆", "民宿", "客栈", "青旅", "公寓", "度假村", "山庄",
                       "旅馆", "招待所", "搜「", "连锁"],
        "stay_price": ["元", "¥"],
        "upgrade": "升级体验",
        "food_source": ["探店实锤", "单搜记录", "博主"],
        "rain": "雨天",
        "hidden_cost": "隐藏成本",
        "medical": ["医院", "120", "急诊", "医疗"],
        "temp": ["℃", "°C"],
        "must_do": ["必办", "提前办", "出发前"],
        "knowhow": "你知道吗",
        "cam": "📷 位置：",
        "photo_card": "拍摄参数速查卡",
        "nav_day_re": r"第 \d+ 天 · ",
        "alt": "备选",
        "schematic": "（示意）",
        "placeholders": ["__CITY__", "【目的地】", "TODO", "Lorem"],
        "eyebrows": {"总览", "路程", "备选 · 想多玩这样加", "门票 · 预约", "真实场景 · 提前知道", "住宿", "预算",
                     "应急", "照着吃就行", "回来带点啥", "特产 · 带一份回家", "提示", "总览 · 行程速览",
                     "路程 · 交通串联", "每段开多久", "进门花多少", "心里有数", "可选 · 更从容", "温馨提示"},
    },
    "de": {
        "meals": ("Frühstück", "Mittagessen", "Abendessen"),
        # Deutsche Mahlzeit-Wörter sind länger als 早餐/午餐/晚餐 -> Fenster entsprechend breiter
        "meal_window": 28,
        "stay_words": ["Hostel", "Hotel", "Gästehaus", "Guesthouse", "Guest House", "Pension",
                       "Jurte", "Herberge", "Apartment", "Homestay"],
        "stay_price": ["€", "EUR", "KGS", "USD", "Som"],
        "upgrade": "Upgrade-Erlebnis",
        "food_source": ["Quelle", "Bewertung"],
        "rain": "Schlechtwetter",
        "hidden_cost": "Versteckte Kosten",
        "medical": ["Krankenhaus", "Klinik", "Notaufnahme", "103", "112"],
        "temp": ["℃", "°C"],
        "must_do": ["Vor der Abreise", "vorab", "erledigen"],
        "knowhow": "Schon gewusst",
        "cam": "📷 Standort:",
        "photo_card": "Foto-Spickzettel",
        "nav_day_re": r"Tag \d+ · ",
        "alt": "Alternative",
        "schematic": "(Symbolbild)",
        "placeholders": ["__CITY__", "【Zielort】", "TODO", "Lorem"],
        "eyebrows": {"Überblick", "Wege", "Extras · wenn Zeit bleibt", "Eintritt & Tickets",
                     "Unterwegs · gut zu wissen", "Unterkunft", "Budget · ehrlich gerechnet", "Notfall",
                     "Essen · so klappt's", "Mitbringsel", "Tipps", "Budget", "Essen", "Tickets"},
    },
}


def check_terms(lang):
    return CHECK.get(lang, CHECK[DEFAULT_LANG])
