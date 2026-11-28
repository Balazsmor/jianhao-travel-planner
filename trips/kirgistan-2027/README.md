# Kirgistan 2027 – Roadbook

9 Tage vor Ort, Do 25.03. bis Fr 02.04.2027, 3 Reisende. Abflug Stuttgart Mi 24.03. nachmittags, Rückflug Sa 03.04. um 04:15 (Landung Stuttgart 12:30). Grundlage ist Version 4 des Reiseplans (Recherche 25.–27.11.2026), geprüft und ergänzt am 27.11.2026.

## Dateien

| Datei | Inhalt |
|---|---|
| `Kirgistan_2027_Roadbook.html` | **das Roadbook** – eine Datei, offline auf Handy und Laptop lesbar (ca. 10 MB wegen Fotos und Karten) |
| `Kirgistan_2027_Roadbook.pdf` | dasselbe als PDF (A4, 42 Seiten): Deckblatt mit anklickbarem Inhaltsverzeichnis, Lesezeichen je Tag, Seitenzahlen; Stand 28.11.2026 – nach Änderungen neu erzeugen (im Browser „Drucken“ → „Als PDF sichern“) |
| `trip_data.json` | einzige Datenquelle; das HTML wird daraus erzeugt (Fotos und Karten sind eingebettet) |
| `photo_plan.json` | welches Foto an welchem Tag steht |
| `images/` | Fotos von Wikimedia Commons; `manifest.json` und `Bildnachweis.md` mit Fotograf und Lizenz |

## Was gegenüber Version 4 neu oder anders ist

- **Flüge ab Stuttgart** (Kiwi.com, Stand 27.11.2026, 3 Personen, noch nicht gebucht): AJet hin über Ankara (Ankunft Bischkek Do 07:50), zurück über Istanbul-Sabiha; 557 € p. P. nur mit Handgepäck, 734 € p. P. mit einem Koffer.
- **Ostern liegt in der Reise**: Karfreitag 26.03. und Ostermontag 29.03. sind Feiertage – 6 Urlaubstage reichen (Mi 24.03., Do 25.03., Di 30.03.–Fr 02.04.).
- **Osterferien BW**: laut den meisten Ferienkalendern 25.03.–03.04.2027; eine Quelle nennt den 30.03. als Beginn. Die offizielle Liste des Kultusministeriums noch prüfen.
- **Zeitverschiebung**: bis Sa 27.03. +5 Stunden, ab So 28.03. (Sommerzeit in Deutschland) +4 Stunden.
- **Budget neu gerechnet, mit Flügen**: ca. 998–1.386 € p. P., ohne Flüge 441–652 € p. P. (Version 4: 365–610 €). Mehr kosten vor allem das Essen (95–156 statt 62–109 € p. P.) und die Grödel (20–35 € p. P.), die Version 4 empfiehlt, aber nicht einrechnet.
- **Klima statt Bauchgefühl**: Temperaturen und Niederschlagshäufigkeit Ende März je Ort aus 10 Jahren Messreihen (Open-Meteo), Sonnenuntergang je Tag.
- **Notfall**: Notrufnummern, englischsprachige Klinik in Bischkek, Deutsche Botschaft.
- **Essen**: für jede Hauptmahlzeit eine Alternative.

## Vorab oder vor Ort zu klären

Im Roadbook mit „[noch prüfen]“ oder als unklar markiert:

1. Notfallnummer der Deutschen Botschaft außerhalb der Dienstzeit (auswaertiges-amt.de)
2. Adresse der Notaufnahme in Karakol (2GIS)
3. Erlaubte visumfreie Aufenthaltsdauer (Auswärtiges Amt) – für 9 Tage reicht sie in jedem Fall
4. Urlaub und Berufsschule: Osterferien-Termine und Mi 24.03. mit Betrieb und Schule abgleichen
5. Skazka-Canyon Ende März offen? (bei Gulmira fragen)
6. Reiten und Bogenschießen in Supara Chunkurchak im Winterbetrieb? (Anfang März anrufen)
7. Tiermarkt Karakol jeden Sonntag oder jeden zweiten? (Hostel fragen)
8. Letzte Marschrutka ab Jyrgalan: 16:30 oder 17:30? (vor Ort fragen)
9. Gästehaus Elza: offen, geheizt, Essen? (über den Guide)
10. Barskoon: Straße zu den Wasserfällen geräumt?
11. Meeting Place: Check-in/-out 12 oder 14 Uhr? (beim Buchen)
12. Café Kolomto in Bokonbaevo: nur aus Version 4, nicht bestätigt
13. Preise für Reiseversicherung und Schneeschuh-Leihe (stehen als „noch offen“ außerhalb der Budgetsumme)

## Ändern und neu erzeugen

Daten in `trip_data.json` ändern, dann im Hauptordner des Repos:

```bash
python tools/pipeline.py full trips/kirgistan-2027/trip_data.json trips/kirgistan-2027/Kirgistan_2027_Roadbook.html
```

Das prüft die Daten, zeichnet die Karten neu (OpenStreetMap, braucht Internet), baut das HTML und führt den Abnahme-Check aus.
