# Log2SwissMap - in Entwicklung

Amateurfunk (und CB): Ziel dieses Projekts ist ein Programm, das eine Log-Datei (ADIF, Cabrillo oder CSV) einliest und die Funkverbindungen innerhalb der Schweiz und Liechtensteins auf einer Karte darstellt, vorausgesetzt, das Log enthält Standortangaben der Funkpartner (z. B. Postleitzahl, Ortschaftsname, Kantonskürzel, QTH-Locator oder Koordinaten).

<br>

## Stand des Projekts

Die Spezifikation ist verfasst (siehe `design/Funktionsbeschreibung.md` und `design/Technische-Umsetzung.md`). Die Entwicklung hat begonnen: Version 0.02.00 umfasst die Entwicklungsetappe EE 1 (Standorte aus Postleitzahl, Ortschafts- oder Gemeindename, auch in anderen Landessprachen, sowie Kantonskürzel oder Kantonsname).

In Kürze werden folgen:

- Standortangabe als Locator und Koordinaten auswerten können (EE 2),
- Standortangabe aus Teilnehmerliste auswerten können (EE 3),
- SOTA-Logs und Bergnamen auswerten können (EE 4),
- Relaisverbindungen richtig darstellen können (EE 5).

<br>

## Dokumentation teilweise auf Deutsch

Der Autor hat sich bewusst entschieden, gewisse Dokumente in seiner Muttersprache Deutsch zu erarbeiten, um Texte präzise und unmissverständlich formulieren zu können. Davon wurde ein Teil ins Englische übersetzt:

- `README.md` -- Englische Übersetzung des deutschsprachigen Originals (`README_deutsch_german.md`).
- GEPLANT: `DOCUMENTATION.md` -- Englische Übersetzung des deutschsprachigen Originals (`DOCUMENTATION_deutsch_german.md`).
- Kommentare im Programm-Code -- Alles in Englisch.
- GEPLANT: Benutzeroberfläche des Programms -- Deutsch und Englisch (umschaltbar). Während der frühen Entwicklung nur Englisch.
- Spezifikation (Spec-Driven Development) in `design/Funktionsbeschreibung.md` und `design/Technische-Umsetzung.md` -- Nur auf Deutsch vorhanden.

<br>

## Spec-Driven Development with an AI

Dieses Projekt wird nach dem Prinzip „Spec-Driven Development“ (spezifikationsgetriebene Entwicklung) mit einer AI erstellt:

Zuerst wird in einer verbindlichen Spezifikation festgelegt, was das Programm können muss (siehe `design/Funktionsbeschreibung.md`). Darauf aufbauend werden technische Rahmenbedingungen festgelegt (siehe `design/Technische-Umsetzung.md`). Gestützt darauf wird anschliessend die AI beauftragt, den Programmcode zu schreiben.

Jede Spezifikation in den oben genannten Dokumenten trägt eine Nummer. Jede umgesetzte Funktion verweist im Code auf eine solche Anforderungsnummer, sodass sich jede Codestelle auf die Spezifikation zurückführen lässt.

Grundlegende Arbeitsregeln für die AI sind im Dokument `CLAUDE.md` geregelt.

<br>

## Ordnerstruktur

| Ordner und Dateien                                    | Erläuterung                                                  |
| ----------------------------------------------------- | ------------------------------------------------------------ |
| -- CLAUDE.md                                          | Regeln für Claude AI                                         |
| -- README_deutsch_german.md                           | Diese Datei                                                  |
| -- README.md                                          | Englische Übersetzung dieser Datei                           |
| -- LICENSE                                            | Lizenz (MIT) und Lizenzen Fremdmaterial                      |
| -- .gitignore                                         | Allow-List der Dateien im Repository                         |
| -- .gitattributes                                     | Git-Einstellungen (Zeilenenden)                              |
| -- log2swissmap.py                                    | Das Programm                                                 |
| -- **data/**                                          | Referenzdaten (nicht verändern)                              |
| -- -- README.md                                       | Inhalt, Quellen und Lizenzen der Daten in diesem Unterordner |
| -- -- **raw/**                                        | Unveränderte Quelldaten                                      |
| -- -- -- ortschaftenverzeichnis_plz_2056.csv.zip      | swisstopo, Postleitzahlen (LV95)                             |
| -- -- -- ortschaftenverzeichnis_plz_4326.csv.zip      | swisstopo, Postleitzahlen (WGS84)                            |
| -- -- -- swissboundaries3d_2026-01_2056_5728.gpkg.zip | swisstopo, Grenzen                                           |
| -- -- -- swissnames3d_2026_2056.csv.zip               | swisstopo, geografische Namen                                |
| -- -- -- swiss-map-vector1000_2056.gpkg.zip           | swisstopo, Seen und Flüsse                                   |
| -- -- -- uska-hb-voice-repeaters_2026-11-18.json      | USKA, Relais-Liste                                           |
| -- **design/**                                        | Eigene Spezifikationen                                       |
| -- -- README.md                                       | Inhalt des Ordners                                           |
| -- -- Funktionsbeschreibung.md                        | Funktionsbeschreibung mit Nummern Dnnn                       |
| -- -- Technische-Umsetzung.md                         | Technische Umsetzung mit Nummern Tnnn                        |
| -- **studies/**                                       | Abklärungen und Probekarten. Nicht im Repository             |
| -- **tests/**                                         | Automatische Tests                                           |
| -- -- README.md                                       | Inhalt des Ordners und Aufruf der Tests                      |
| -- -- test_core.py                                    | Tests der Programmlogik (unittest)                           |
| -- -- reference/                                      | Test-Logs mit erfundenen Rufzeichen (ADIF, CSV, Cabrillo)    |

<br>

## Schnellstart

1. Python 3.8 oder neuer installieren (unter Windows mit der Option „tcl/tk and IDLE“, sie ist standardmässig gewählt).
2. matplotlib installieren: `python -m pip install matplotlib`
3. Programm im Projektordner starten: `python log2swissmap.py`
4. Mit „Open log file...“ ein Log (ADIF, Cabrillo oder CSV) öffnen, die Spalten zuordnen und mit „Confirm and draw map“ die Karte zeichnen. Unklare Standorte lassen sich vor dem Zeichnen in einer Tabelle präzisieren.

Beim ersten Start bereitet das Programm die Kartendaten aus den Dateien in `data/raw/` auf (einige Sekunden) und legt sie zusammen mit den Einstellungen in `%APPDATA%\log2swissmap\` ab (macOS: `~/Library/Application Support/log2swissmap/`, Linux: `~/.config/log2swissmap/`).

Tests ausführen: `python -m unittest discover tests`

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

<br>

## Ist dir dieses Tool einen Kaffee wert?

Wenn dir diese Software gefällt und du sie wiederkehrend verwendest, würde sich der Autor über einen Batzen in seine Kaffeekasse sowie eine kurze Nachricht freuen:<br>
https://buymeacoffee.com/pepe.hb9evt
