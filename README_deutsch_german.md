# Log2SwissMap - in Entwicklung

Amateurfunk (und CB): Ziesl ist ein Programm, das eine Log-Datei (ADIF, Cabrillo oder CSV) einliest und die Funkverbindungen innerhalb der Schweiz und Liechtensteins auf einer Karte darstellt, vorausgesetzt, das Log enthält Standortangaben der Funkpartner (z. B. Postleitzahl, Ortschaftsname, Kantonskürzel, QTH-Locator oder Koordinaten).

<br>

## Stand des Projekts

Die Spezifikation ist verfasst (siehe `design/Funktionsbeschreibung.md` und `design/Technische-Umsetzung.md`). Als Nächstes steht die Entwicklung an. Ein lauffähiges Programm gibt es noch nicht.

<br>

## Dokumentation teilweise auf Deutsch

Der Autor hat sich bewusst entschieden, gewisse Dokumente in seiner Muttersprache Deutsch zu erarbeiten, um Texte präzise und unmissverständlich formulieren zu können. Davon wurde ein Teil ins Englische übersetzt:

- `README.md` -- Englische Übersetzung des deutschsprachigen Originals (`README_deutsch_german.md`).
- GEPLANT: `DOCUMENTATION.md` -- Englische Übersetzung des deutschsprachigen Originals (`DOCUMENTATION_deutsch_german.md`).
- GEPLANT: Kommentare im Programm-Code -- Alles in Englisch.
- GEPLANT: Benutzeroberfläche des Programms -- Deutsch und Englisch (umschaltbar).
- Spezifikation (Spec-Driven Development) in `design/Funktionsbeschreibung.md` und `design/Technische-Umsetzung.md` -- Nur auf Deutsch vorhanden.

<br>

## Spec-Driven Development with an AI

Dieses Projekt wird nach dem Prinzip „Spec-Driven Development“ (spezifikationsgetriebene Entwicklung) mit einer AI erstellt:

Zuerst wird in einer verbindlichen Spezifikation festgelegt, was das Programm können muss (siehe `design/Funktionsbeschreibung.md`). Darauf aufbauend werden technische Rahmenbedingungen festgelegt (siehe `design/Technische-Umsetzung.md`). Gestützt darauf wird anschliessend die AI beauftragt, den Programmcode zu schreiben.

Jede Spezifikation in den oben genannten Dokumenten trägt eine Nummer. Jede umgesetzte Funktion verweist im Code auf eine solche Anforderungsnummer, sodass sich jede Codestelle auf die Spezifikation zurückführen lässt.

Grundlegende Arbeitsregeln für die AI sind im Dokument `CLAUDE.md` geregelt.

<br>

## Ordnerstruktur

```
Log2SwissMap/
├── CLAUDE.md                        # Regeln für Claude
├── README_deutsch_german.md         # Diese Datei
├── README.md                        # Englische Übersetzung dieser Datei
├── CHANGELOG_deutsch_german.md      # Änderungsprotokoll. Nicht im Repository
├── .gitignore                       # Allow-List der Dateien im Repository
├── .gitattributes                   # Git-Einstellungen (Zeilenenden)
├── data/                            # Referenzdaten (nicht verändern)
│   ├── README.md                    # Inhalt, Quellen und Lizenzen der Daten
│   ├── sec-zip-list.csv             # Postleitzahlen CH/FL mit LV95-Koordinaten. Nicht im Repository
│   ├── SEC2026_Relais-Liste.csv     # Relais-Liste SEC 2026. Nicht im Repository
│   ├── SEC2026_Relais-Liste.md      # Relais-Liste als Markdown-Tabelle. Nicht im Repository
│   └── raw/                         # Unveränderte Quelldaten
│       ├── ortschaftenverzeichnis_plz_2056.csv.zip       # swisstopo, Postleitzahlen (LV95)
│       ├── ortschaftenverzeichnis_plz_4326.csv.zip       # swisstopo, Postleitzahlen (WGS84)
│       ├── swissboundaries3d_2026-01_2056_5728.gpkg.zip  # swisstopo, Grenzen
│       ├── swissnames3d_2026_2056.csv.zip                # swisstopo, geografische Namen
│       ├── swiss-map-vector1000_2056.gpkg.zip            # swisstopo, Seen und Flüsse
│       ├── uska-hb-voice-repeaters_2026-11-18.json       # USKA, Relais-Liste
│       └── SEC2026_relais-liste als video.mpg            # Quelle der SEC-Relais-Liste. Nicht im Repository
├── design/                          # Eigene Spezifikationen
│   ├── Funktionsbeschreibung.md     # Funktionsbeschreibung mit Nummern Dnnn
│   └── Technische-Umsetzung.md      # Technische Umsetzung mit Nummern Tnnn
└── test/                            # Ergebnisse von Abklärungen. Nicht im Repository
    ├── README.md
    ├── T803-Probekarte_*.svg        # Probekarten zur Vereinfachung der Kartendaten
    ├── T806_check_transformations.py  # Prüfung der Koordinaten-Umrechnungen
    └── T806-Referenzpunkte.csv      # Referenzpunkte von swisstopo REFRAME
```

<br>

## Lizenz

Der eigene Programmcode und die eigenen Dokumente stehen unter der MIT-Lizenz (siehe `LICENSE`).

Fremdmaterial ist davon ausgenommen und steht unter den Bedingungen der jeweiligen Rechteinhaber (Abschnitt „Third-party material“ in `LICENSE`):

- Geodaten in `data/` (Postleitzahlen, Grenzen, geografische Namen, Seen und Flüsse): Open Government Data von swisstopo (Schweizer Bundesamt für Landestopografie), freie Nutzung mit Quellenangabe (© swisstopo).
- HB-Voice-Repeater-Liste der USKA in `data/raw/`: © USKA, auf der webpage der USKA ohne Lizenzangabe veröffentlicht.
- Relais-Liste SEC 2026 in `data/`: Rechte noch nicht geklärt.

<br>

## **Autor**

Pepe HB9EVT, https://github.com/pepe-hb9evt<br>
mit Unterstützung durch die KI Claude von Anthropic<br>(vgl. Kapitel "Spec-Driven Development with an AI").
