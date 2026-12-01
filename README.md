# Log2SwissMap - under development

Amateur radio (and CB): The goal of this project is a program that reads a log file (ADIF, Cabrillo or CSV) and shows the radio contacts within Switzerland and Liechtenstein on a map, provided that the log contains location information about the contacted stations (e.g. postal code, locality name, canton abbreviation, QTH locator or coordinates).

<br>

## Project status

The specification has been written (see `design/Funktionsbeschreibung.md` and `design/Technische-Umsetzung.md`). Development has started: version 0.02.00 covers development stage EE 1 (locations from postal code, locality or municipality name, also in other national languages, as well as canton abbreviation or canton name).

Coming soon:

- evaluating locations given as locator and coordinates (EE 2),
- evaluating locations from a participant list (EE 3),
- evaluating SOTA logs and mountain names (EE 4),
- showing relay contacts correctly (EE 5).

<br>

## Documentation partly in German

The author has deliberately decided to write certain documents in his native language German, in order to word texts precisely and unambiguously. Part of them has been translated into English:

- `README.md` -- English translation of the German original (`README_deutsch_german.md`).
- PLANNED: `DOCUMENTATION.md` -- English translation of the German original (`DOCUMENTATION_deutsch_german.md`).
- Comments in the program code -- all in English.
- PLANNED: User interface of the program -- German and English (switchable). English only during early development.
- Specification (Spec-Driven Development) in `design/Funktionsbeschreibung.md` and `design/Technische-Umsetzung.md` -- available in German only.

<br>

## Spec-Driven Development with an AI

This project is created according to the principle of "Spec-Driven Development" with an AI:

First, a binding specification defines what the program must be able to do (see `design/Funktionsbeschreibung.md`). Based on this, technical conditions are defined (see `design/Technische-Umsetzung.md`). On this basis, the AI is then instructed to write the program code.

Every specification in the documents mentioned above has a number. Every implemented function refers to such a requirement number in the code, so that every part of the code can be traced back to the specification.

Basic working rules for the AI are laid down in the document `CLAUDE.md`.

<br>

## Folder structure

| Folders and files                                     | Description                                                   |
| ----------------------------------------------------- | ------------------------------------------------------------- |
| -- CLAUDE.md                                          | Rules for the AI Claude                                       |
| -- README_deutsch_german.md                           | German original of this file                                  |
| -- README.md                                          | This file (English translation)                               |
| -- LICENSE                                            | License (MIT) and licenses of third-party material            |
| -- .gitignore                                         | Allow-list of the files in the repository                     |
| -- .gitattributes                                     | Git settings (line endings)                                   |
| -- log2swissmap.py                                    | The program                                                   |
| -- **data/**                                          | Reference data (do not change)                                |
| -- -- README.md                                       | Contents, sources and licenses of the data in this subfolder  |
| -- -- **raw/**                                        | Unchanged source data                                         |
| -- -- -- ortschaftenverzeichnis_plz_2056.csv.zip      | swisstopo, postal codes (LV95)                                |
| -- -- -- ortschaftenverzeichnis_plz_4326.csv.zip      | swisstopo, postal codes (WGS84)                               |
| -- -- -- swissboundaries3d_2026-01_2056_5728.gpkg.zip | swisstopo, boundaries                                         |
| -- -- -- swissnames3d_2026_2056.csv.zip               | swisstopo, geographical names                                 |
| -- -- -- swiss-map-vector1000_2056.gpkg.zip           | swisstopo, lakes and rivers                                   |
| -- -- -- uska-hb-voice-repeaters_2026-11-18.json      | USKA, relay list                                              |
| -- **design/**                                        | Own specifications                                            |
| -- -- README.md                                       | Contents of the folder                                        |
| -- -- Funktionsbeschreibung.md                        | Functional specification with numbers Dnnn                    |
| -- -- Technische-Umsetzung.md                         | Technical implementation with numbers Tnnn                    |
| -- **studies/**                                       | Studies and sample maps. Not in the repository                |
| -- **tests/**                                         | Automated tests                                               |
| -- -- README.md                                       | Contents of the folder and how to run the tests               |
| -- -- test_core.py                                    | Tests of the program logic (unittest)                         |
| -- -- reference/                                      | Test logs with fictitious call signs (ADIF, CSV, Cabrillo)    |

<br>

## Quick start

1. Install Python 3.8 or newer (on Windows with the option "tcl/tk and IDLE", which is selected by default).
2. Install matplotlib: `python -m pip install matplotlib`
3. Start the program in the project folder: `python log2swissmap.py`
4. Open a log (ADIF, Cabrillo or CSV) with "Open log file...", assign the columns and draw the map with "Confirm and draw map". Unclear locations can be clarified in a table before drawing.

At the first start, the program prepares the map data from the files in `data/raw/` (a few seconds) and stores it together with the settings in `%APPDATA%\log2swissmap\` (macOS: `~/Library/Application Support/log2swissmap/`, Linux: `~/.config/log2swissmap/`).

Run the tests: `python -m unittest discover tests`

<br>

## License

The own program code and the own documents are licensed under the MIT License (see `LICENSE`).

Third-party material is excluded from this and remains under the terms of the respective rights holders (section "Third-party material" in `LICENSE`):

- Geodata in `data/` (postal codes, boundaries, geographical names, lakes and rivers): Open Government Data from swisstopo (Swiss Federal Office of Topography), free use with source attribution (© swisstopo).
- HB Voice Repeater List of the USKA in `data/raw/`: © USKA, published on the USKA webpage without a license statement.
- Relay list SEC 2026 in `data/`: rights not yet clarified.

<br>

## **Author**

Pepe HB9EVT, https://github.com/pepe-hb9evt<br>
with support from the AI Claude by Anthropic<br>(see chapter "Spec-Driven Development with an AI").

<br>

## Is this tool worth a coffee to you?

If you like this software and use it regularly, the author would be happy about a contribution to his coffee fund and a short message:<br>
https://buymeacoffee.com/pepe.hb9evt
