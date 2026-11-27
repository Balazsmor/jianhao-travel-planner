# Jianhao · Reise-Roadbook – deutsche Sprachvariante

Dieses Repo ist ein Werkzeugkasten, mit dem ein KI-Assistent Reisen recherchiert und daraus ein **Roadbook** baut: eine einzige HTML-Datei, die offline auf Handy und Laptop funktioniert (Tagespläne im Zeitraster, Karten, Fotos, Tickets, Unterkünfte, Budget, Notfall, Essen, Packliste).

Ursprünglich war alles auf Chinesisch verdrahtet. Seit v1.21 gibt es eine **deutsche Variante**: ein Feld in den Reisedaten genügt.

```json
"meta": { "lang": "de", ... }
```

## Was auf Deutsch umgestellt ist

| Teil | Deutsch |
|---|---|
| Vorlage | `assets/roadbook_skeleton_de.html` – gleiches Layout und byte-gleiches CSS wie die chinesische Vorlage |
| Generator | Tageskarten („Heute kompakt“, „Plan B für heute“, „Schon gewusst“, „📷 Standort“), Navigation „Tag 1 · …“, Budget mit Euro-Umrechnung je Zeile, Summen nach Kategorie, pro Person ohne Flüge |
| Datenprüfung | deutsche Datenwerte erlaubt (siehe Tabelle), Mahlzeiten-Prüfung mit Frühstück/Mittagessen/Abendessen |
| Abnahme-Check | deutsche Prüfwörter (z. B. Schlechtwetter, Versteckte Kosten, Upgrade-Erlebnis, Foto-Spickzettel) und eine deutsche Ergebniszeile |
| Karten | OpenStreetMap-Kacheln für Ziele außerhalb Chinas: `"map_spec": {"tiles": "osm", ...}` |
| Fotos | Bildunterschrift „Foto: … / Wikimedia Commons · Lizenz“, Bildnachweis mit `--lang de` |
| Handy | lange Tabellen werden unter 600 px zu Karten (keine Umbrüche mitten im Wort), Werkzeugleiste nur am Desktop |

Die Konsolenausgaben der Prüfwerkzeuge sind weiterhin überwiegend chinesisch; die Abnahme endet aber mit einer deutschen Zeile `Ergebnis (deutsches Roadbook): … FAIL 0 …`.

## Deutsche Datenwerte

| Feld | Werte |
|---|---|
| `expenses[].tier` | `Hauptwahl` (zählt zur Summe), `Alternative`, `Optional` |
| `expenses[].unit` | `pro Person`, `pro Zimmernacht`, `pro Nacht`, `pro Mal`, `pro Tag`, `pauschal` |
| `expenses[].category` | `Flug`, `Visum`, `Unterkunft`, `Fernverkehr`, `Nahverkehr`, `Eintritt` (auch Touren und Guides; im Budget als „Touren und Eintritte“ angezeigt), `Essen`, `Sonstiges` |
| `expenses[].pay_status` / `price_mode` | `offen`, `bezahlt` / `inkl. Steuern`, `netto + Steuer` |
| `days[].meals` (Schlüssel) | `Frühstück`, `Mittagessen`, `Abendessen` |
| `tickets[].applicability.reservation` | `Pflicht`, `empfohlen`, `nicht nötig` |

`verify_status` bleibt `verified` / `estimated` / `pending`. Die Datei auf der Platte bleibt deutsch; intern werden die Werte beim Einlesen umgesetzt (`tools/i18n.py`).

## Ablauf

```bash
python tools/validate_trip_data.py trips/<reise>/trip_data.json          # Datenprüfung
python tools/fetch_images.py search "Burana Tower"                        # Fotos suchen (Wikimedia Commons)
python tools/fetch_images.py fetch "File:…" --note "Bildunterschrift" --out trips/<reise>/images --width 960
python tools/fetch_images.py embed trips/<reise>/trip_data.json --plan trips/<reise>/photo_plan.json --out trips/<reise>/images
python tools/pipeline.py full trips/<reise>/trip_data.json trips/<reise>/Roadbook.html   # Karten, HTML, Prüfungen
```

Die Sichtprüfung (`--visual`) braucht Playwright für Python; fehlt es, steht die Prüfung als SKIP im Ergebnis.

## Beispiel

`trips/kirgistan-2027/` – 9 Tage Kirgistan im März 2027 (Bischkek und Issyk-Kul), drei Reisende, mit Fotos, 10 Karten und Budget; Erläuterung in [`trips/kirgistan-2027/README.md`](trips/kirgistan-2027/README.md).

## Tests

```bash
python tools/test_lang_de.py          # deutsche Variante (läuft auch in der CI)
python tools/test_synth_regression.py # chinesischer Standardpfad, unverändert
```
