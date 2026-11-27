# -*- coding: utf-8 -*-
"""
test_lang_de.py —— Regressionstest der deutschen Sprachvariante (meta.lang = "de")

Baut ein kleines, fiktives 2-Tage-Roadbook auf Deutsch (deutsche Datenwerte wie "pro Person",
"Hauptwahl", "Frühstück") und schickt es durch die komplette Kette:
  validate_trip_data → gen_roadbook → consistency (Skelett automatisch nach <html lang>) → checklist
Prüft außerdem die Budgetrechnung (Werte von Hand gerechnet) und zwei Fälle, die scheitern müssen.

Offline, nur Standardbibliothek. Ausgabe: RESULT-Zeile; Exit 0 = alles bestanden.
Der chinesische Standardpfad wird von den übrigen test_*.py abgedeckt (unverändert).
"""
import base64
import io
import json
import os
import re
import struct
import subprocess
import sys
import tempfile
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable
fails = []


def ok(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + ((" | " + detail) if detail else ""))
    if not cond:
        fails.append(name)


def run(script, *args):
    p = subprocess.run([PY, os.path.join(HERE, script)] + list(args), capture_output=True)
    return p.returncode, (p.stdout + p.stderr).decode("utf-8", errors="replace")


def tiny_png(rgb, w=48, h=32):
    raw = b"".join(b"\x00" + bytes(rgb) * w for _ in range(h))

    def chunk(t, data):
        return struct.pack(">I", len(data)) + t + data + struct.pack(">I", zlib.crc32(t + data) & 0xffffffff)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


def fig(rgb, cap):
    b64 = base64.b64encode(tiny_png(rgb)).decode()
    return ('<figure><img src="data:image/png;base64,%s" alt="%s" width="48" height="32">'
            '<figcaption>%s (Symbolbild) · Testbild</figcaption></figure>' % (b64, cap, cap))


def book():
    return {
        "schema_version": "1.1",
        "meta": {
            "lang": "de", "title": "Testtal 2 Tage · Regressionstest", "destination": "Testtal (fiktiv)",
            "home_city": "Stuttgart", "date_window": {"start": "2027-03-25", "end": "2027-03-26"},
            "pax": {"adults": 2, "children": 0, "note": "2 Erwachsene (fiktiv)"}, "tier": "standard",
            "timezones": [{"area": "Asia/Bishkek", "utc_offset": "+06:00", "vs_home_hours": 5}],
            "fx": [{"base": "KGS", "quote": "EUR", "rate": 0.01, "checked_at": "2026-11-27", "source": "Testkurs"}],
            "city_code": "tt", "checked_at_label": "27.11.2026",
            "optional_note": "Seilbahn (optional)",
            "budget_tail_note": "Versteckte Kosten eingeplant: Trinkgeld und Gepäckzuschlag (fiktiv).",
        },
        "tickets": [{"id": "t001", "name": "Testschlucht", "text": "Eintritt bar, kleine Scheine",
                     "price_display": "9.600 KGS", "applicability": {"reservation": "nicht nötig", "date": "03-26"}}],
        "stays": [{"id": "s001", "name": "Hostel Testhaus (Schlafsaal)", "text": "Zentral, Frühstück 4 €",
                   "applicability": {"checkin": "14:00", "checkout": "12:00", "nights": 1}}],
        "meals": [
            {"id": "m001", "name": "Café Probe", "text": "ca. 8 € p. P."},
            {"id": "m002", "name": "Gasthaus Muster", "text": "ca. 12 € p. P."},
            {"id": "m003", "name": "Hostel-Frühstück", "text": "im Bettpreis",
             "billing": {"included_in": "e002"}},
        ],
        "flights": [],
        "transports": [{"id": "tr001", "name": "Bus 1 Zentrum → Testschlucht",
                        "applicability": {"mode": "Bus", "dep_time": "09:40", "arr_time": "10:20"},
                        "text": "40 Min, bar beim Fahrer"}],
        "misc": [{"id": "x001", "name": "Seilbahn (optional)", "text": "nur bei Sonne",
                  "billing": {"optional": True, "reason": "freiwillig, nicht im Hauptplan"}}],
        "expenses": [
            {"id": "e001", "ref": "tr001", "category": "Nahverkehr", "label": "Bus 1 hin", "amount": 5,
             "currency": "EUR", "unit": "pro Person", "qty": 1, "price_mode": "inkl. Steuern",
             "tier": "Hauptwahl", "pay_status": "offen", "verify_status": "verified",
             "checked_at": "2026-11-27", "source": "Testquelle"},
            {"id": "e002", "ref": "s001", "category": "Unterkunft", "label": "Hostel 1 Nacht", "amount": 100,
             "currency": "EUR", "unit": "pro Person", "qty": 1, "price_mode": "inkl. Steuern",
             "tier": "Hauptwahl", "pay_status": "offen", "verify_status": "estimated",
             "checked_at": "2026-11-27", "source": "Testquelle"},
            {"id": "e003", "ref": "t001", "category": "Eintritt", "label": "Testschlucht", "amount": 9600,
             "currency": "KGS", "unit": "pauschal", "qty": 1, "price_mode": "inkl. Steuern",
             "tier": "Hauptwahl", "pay_status": "offen", "verify_status": "verified",
             "checked_at": "2026-11-27", "source": "Testquelle"},
            {"id": "e004", "ref": "m001", "category": "Essen", "label": "Café Probe", "amount": 8,
             "currency": "EUR", "unit": "pro Person", "qty": 1, "price_mode": "inkl. Steuern",
             "tier": "Hauptwahl", "pay_status": "offen", "verify_status": "estimated",
             "checked_at": "2026-11-27", "source": "Testquelle"},
            {"id": "e005", "ref": "m002", "category": "Essen", "label": "Gasthaus Muster", "amount": 12,
             "currency": "EUR", "unit": "pro Person", "qty": 2, "price_mode": "inkl. Steuern",
             "tier": "Hauptwahl", "pay_status": "offen", "verify_status": "estimated",
             "checked_at": "2026-11-27", "source": "Testquelle"},
        ],
        "days": [
            {"day": 1, "date": "03-25", "weekday": "Do", "label": "Do 25.03.", "city": "Testtal",
             "theme": "Ankommen", "brief": "Vormittag ankommen; Nachmittag Altstadt; Abend Gasthaus",
             "slots": [
                 {"id": "d1s1", "t": "08:30", "type": "meal", "ref": "m001", "text": "Frühstück · Café Probe"},
                 {"id": "d1s2", "t": "10:00", "type": "spot", "text": "<b>Altstadt Testtal</b>: Rundgang zu Fuß"},
                 {"id": "d1s3", "t": "12:30", "type": "meal", "ref": "m002", "text": "Mittagessen · Gasthaus Muster"},
                 {"id": "d1s4", "t": "14:00", "type": "checkin", "ref": "s001", "text": "Check-in Hostel Testhaus"},
                 {"id": "d1s5", "t": "19:00", "type": "meal", "ref": "m002", "text": "Abendessen · Gasthaus Muster"}],
             "meals": {"Frühstück": {"ref": "m001"}, "Mittagessen": {"ref": "m002"}, "Abendessen": {"ref": "m002"}},
             "stay": {"ref": "s001"},
             "cam": [{"spot": "Altstadt Testtal", "time": "Nachmittag", "how": "0,5×-Weitwinkel, tief halten",
                      "scope": "slot", "slot_ref": "d1s2"}],
             "knowhow": "Testtal ist erfunden – nur für den Test.", "planb": "Bei Regen ins Museum.",
             "svg_html": "", "photos_html": fig((200, 120, 80), "Altstadt") + fig((80, 120, 200), "Gasse")},
            {"day": 2, "date": "03-26", "weekday": "Fr", "label": "Fr 26.03.", "city": "Testtal",
             "theme": "Schlucht", "brief": "Vormittag Schlucht; Nachmittag Rückweg",
             "slots": [
                 {"id": "d2s1", "t": "08:00", "type": "meal", "ref": "m003", "text": "Frühstück · im Hostel"},
                 {"id": "d2s2", "t": {"tr_ref": "tr001", "field": "dep_time"}, "type": "transport",
                  "ref": "tr001", "text": "<b>Bus 1</b> ab Zentrum"},
                 {"id": "d2s3", "t": "10:30", "type": "spot", "ref": "t001", "text": "<b>Testschlucht</b>: Rundweg"},
                 {"id": "d2s4", "t": "13:00", "type": "meal", "ref": "m001", "text": "Mittagessen · Café Probe"},
                 {"id": "d2s5", "t": "19:00", "type": "meal", "ref": "m002", "text": "Abendessen · Gasthaus Muster"}],
             "meals": {"Frühstück": {"ref": "m003"}, "Mittagessen": {"ref": "m001"}, "Abendessen": {"ref": "m002"}},
             "stay": None,
             "cam": [{"spot": "Testschlucht", "time": "Vormittag", "how": "Hochformat, Person als Maßstab",
                      "scope": "slot", "slot_ref": "d2s3"}],
             "knowhow": "Auch die Schlucht ist erfunden.", "planb": "Bei Schnee nur der untere Weg.",
             "svg_html": "", "photos_html": fig((120, 160, 90), "Schlucht") + fig((160, 90, 120), "Brücke")},
        ],
        "assets": [],
        "image_options": {"map": False, "photo": True},
        "overview_structured": {
            "eyebrow": "Überblick", "h1": "Testtal in 2 Tagen",
            "leads": ["Zwei ruhige Tage: Altstadt, dann Schlucht ({date_range}).",
                      "Ein Quartier im Zentrum, Gepäck bleibt stehen."],
            "warn_line": "Vor der Abreise: Wetter prüfen (fiktiv).",
            "weather": [{"d": "Do 25.03.", "w": "sonnig", "t": "2–12 °C"},
                        {"d": "Fr 26.03.", "w": "wolkig", "t": "1–9 °C"}],
            "weather_note": "<p>Klimamittel (fiktiv).</p>", "figure_html": "", "tail_note": ""},
        "prep_structured": {"cards": [
            {"card_attr": "id=\"prepCard\"", "eyebrow": "Vor der Abreise", "lead_p": "Was vorab zu erledigen ist",
             "items": [{"id": "tt1", "html": "Hostel buchen", "hot": True}, {"id": "tt2", "html": "Bargeld"}],
             "tail_p": ""},
            {"card_attr": "id=\"gear\"", "eyebrow": "Ausrüstung", "lead_p": "Nur was diese Reise braucht",
             "items": [{"id": "tt3", "html": "Grödel"}], "tail_p": "Allgemein: Pass, Ladekabel"}]},
        "drive_structured": {"eyebrow": "Wege", "h2": "Wege · An- und Abreise", "lead": "Alles mit Bus und zu Fuß.",
                             "table": {"widths": ["30%", "70%"], "cols": ["Abschnitt", "Wie"],
                                       "rows": [["Zentrum → Schlucht", "Bus 1, 40 Minuten"]]},
                             "tail_notes": ["<p>Zeitverschiebung +5 Stunden.</p>"]},
        "boost_structured": {"eyebrow": "Extras · wenn Zeit bleibt", "h2": "Extras", "lead": "Freiwillig, nicht in der Summe.",
                             "items": [{"html": "Seilbahn bei Sonne"}]},
        "ticket_structured": {"eyebrow": "Eintritt & Tickets", "h2": "Eintritt & Tickets", "lead": "Preise laut Testquelle.",
                              "table": {"widths": ["30%", "20%", "25%", "25%"],
                                        "cols": ["Ort", "Preis", "Hinweis", "Zeiten"],
                                        "rows": [["Testschlucht", "x", "x", "9–17 Uhr"]], "_row_refs": ["t001"]},
                              "tail_notes": []},
        "tips_structured": {"eyebrow": "Unterwegs · gut zu wissen", "h2": "Tipps", "lead": "Echte Situationen, echte Lösungen.",
                            "tips": ["Schlechtwetter-Plan: Museum statt Schlucht.",
                                     "Foto-Spickzettel: Schnee +1 EV belichten."], "tail_cards": []},
        "stay_structured": {"eyebrow": "Unterkunft", "h2": "Unterkunft", "lead": "Ein Quartier.",
                            "table": {"widths": ["30%", "70%"], "cols": ["Nacht", "Hinweis"],
                                      "rows": [["25.03.", "Hostel Testhaus, Schlafsaal, ca. 100 € (fiktiv)"]]},
                            "tail_notes": []},
        "sos_structured": {"eyebrow": "Notfall", "h2": "Notfall", "lead": "Notruf 112.",
                           "cards": [{"h4": "🆘 Notruf", "p": "112 · Krankenhaus Testtal (fiktiv), Notaufnahme rund um die Uhr"},
                                     {"h4": "🛂 Pass weg", "p": "Polizei, dann Botschaft für den Reiseausweis (fiktiv)"}]},
        "eat_structured": {"eyebrow": "Essen", "h2": "Essen", "lead": "Upgrade-Erlebnis: keines im Test.",
                           "groups": [{"title": "Tag 1 · Testtal", "widths": ["30%", "35%", "35%"],
                                       "cols": ["Mahlzeit", "Hauptwahl", "Alternative"],
                                       "rows": [["Mittagessen", "<b>Gasthaus Muster</b>", "Café Probe"]]}],
                           "tail_title": "Frühstück", "tail_body": "Café Probe.", "tail_cards": [], "tail_footer": None},
        "gift_structured": {"eyebrow": "Mitbringsel", "h2": "Mitbringsel",
                            "table": {"widths": ["40%", "60%"], "cols": ["Was", "Hinweis"],
                                      "rows": [["Testhonig", "leicht, gut verpackt, im Handgepäck bis 100 ml beachten"],
                                               ["Filzpantoffeln", "auf dem Markt, Preis vorher aushandeln"]]}, "tail_notes": []},
    }


def main():
    tmp = tempfile.mkdtemp(prefix="de_test_")
    data_p = os.path.join(tmp, "trip_data.json")
    out_p = os.path.join(tmp, "roadbook.html")
    io.open(data_p, "w", encoding="utf-8").write(json.dumps(book(), ensure_ascii=False, indent=1))

    rc, out = run("validate_trip_data.py", data_p)
    ok("D1 Datenprüfung PASS (deutsche Datenwerte)", rc == 0 and "RESULT: PASS" in out,
       out.strip().splitlines()[-1] if out.strip() else "")

    rc, out = run("gen_roadbook.py", data_p, out_p)
    ok("D2 Generator läuft", rc == 0 and os.path.exists(out_p), out.strip()[-300:])
    h = io.open(out_p, encoding="utf-8").read() if os.path.exists(out_p) else ""
    for needle, name in [('<html lang="de"', "lang=de"), ("Tag 1 · Ankommen", "Navigation"),
                         ("Heute kompakt", "Heute kompakt"), ("Schon gewusst", "Schon gewusst"),
                         ("📷 Standort:", "Fotospot"), ("Plan B für heute", "Plan B"),
                         ("· Heute", "Heute-Badge"), ("Ab Stuttgart · 25.03.–26.03.2027 · 2 Personen", "Fußzeile")]:
        ok("D3 Text auf Deutsch: %s" % name, needle in h)
    vis = re.sub(r"<script.*?</script>|<style.*?</style>|<!--.*?-->", "", h, flags=re.S)
    cjk = sorted(set(re.findall(r"[一-鿿]+", vis)))
    ok("D4 keine chinesischen Zeichen im sichtbaren Text", not cjk, str(cjk[:6]))
    # Budget: Bus 5×2=10 + Hostel 100×2=200 + Eintritt 9.600 KGS×0,01=96 + Café 8×2=16 + Gasthaus 12×2×2=48 = 370 €
    ok("D5 Summe 370 € (von Hand gerechnet)", ">370 €<" in h, str(re.findall(r'class="n">([^<]+)<', h)[:3]))
    ok("D6 pro Person 185 €", ">185 €<" in h)
    ok("D7 Eintrittspreis aus Kostentabelle (9.600 KGS)", "9.600 KGS" in h)
    ok("D7b Budget-Kategorie heißt „Touren und Eintritte“ (Datenwert bleibt „Eintritt“)",
       "Touren und Eintritte" in h)
    ok("D7c Handy: lange Tabellen als Karten (.tb.stack + data-label)",
       '<table class="tb stack">' in h and 'data-label="Preis"' in h)
    ok("D7d Handy: Werkzeugleiste nur auf dem Desktop (toolbar--desk)", "toolbar--desk" in h)

    rc, out = run("consistency.py", out_p)
    ok("D8 Layoutprüfung gegen deutsches Skelett", rc == 0, out.strip().splitlines()[-1] if out.strip() else "")

    rc, out = run("checklist.py", out_p)
    last = [ln for ln in out.splitlines() if ln.startswith("Ergebnis (deutsches Roadbook)")]
    ok("D9 Abnahme-Check ohne FAIL", rc == 0 and bool(last),
       (last or [ln for ln in out.splitlines() if "FAIL" in ln][:3] or [out.strip()[-300:]])[0])

    # Muss scheitern: Mahlzeit fehlt (V25) und unbekannter deutscher Wert (V06)
    b = book()
    b["days"][0]["slots"][0]["text"] = "Kaffee · Café Probe"
    io.open(data_p, "w", encoding="utf-8").write(json.dumps(b, ensure_ascii=False))
    rc, out = run("validate_trip_data.py", data_p)
    ok("F1 fehlendes „Frühstück“ wird abgelehnt (V25)", rc == 1 and "[FAIL] V25" in out)
    b = book()
    b["expenses"][0]["unit"] = "pro Kopf"
    io.open(data_p, "w", encoding="utf-8").write(json.dumps(b, ensure_ascii=False))
    rc, out = run("validate_trip_data.py", data_p)
    ok("F2 unbekannter Wert „pro Kopf“ wird abgelehnt (V06)", rc == 1 and "[FAIL] V06" in out)

    print("RESULT: %s (%d fails)" % ("ALL PASS" if not fails else "FAIL", len(fails)))
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
