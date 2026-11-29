# Log2SwissMap - under development

Amateur radio (and CB): This is a program that reads a log file (ADIF, Cabrillo or CSV) and shows the radio contacts within Switzerland and Liechtenstein on a map, provided that the log contains location information about the contacted stations (e.g. postal code, locality name, canton abbreviation, QTH locator or coordinates).

<br>

## Project status

The specification has been written (see `design/Funktionsbeschreibung.md` and `design/Technische-Umsetzung.md`). Development is the next step. There is no executable program yet.

<br>

## Documentation partly in German

The author has deliberately decided to write certain documents in his native language German, in order to word texts precisely and unambiguously. Part of them has been translated into English:

- `README.md` -- English translation of the German original (`README_deutsch_german.md`).
- PLANNED: `DOCUMENTATION.md` -- English translation of the German original (`DOCUMENTATION_deutsch_german.md`).
- PLANNED: Comments in the program code -- all in English.
- PLANNED: User interface of the program -- German and English (switchable).
- Specification (Spec-Driven Development) in `design/Funktionsbeschreibung.md` and `design/Technische-Umsetzung.md` -- available in German only.

<br>

## Spec-Driven Development with an AI

This project is created according to the principle of "Spec-Driven Development" with an AI:

First, a binding specification defines what the program must be able to do (see `design/Funktionsbeschreibung.md`). Based on this, technical conditions are defined (see `design/Technische-Umsetzung.md`). On this basis, the AI is then instructed to write the program code.

Every specification in the documents mentioned above has a number. Every implemented function refers to such a requirement number in the code, so that every part of the code can be traced back to the specification.

Basic working rules for the AI are laid down in the document `CLAUDE.md`.

<br>

## Folder structure

```
Log2SwissMap/
├── CLAUDE.md                        # Rules for Claude
├── README_deutsch_german.md         # German original of this file
├── README.md                        # This file (English translation)
├── CHANGELOG_deutsch_german.md      # Change log. Not in the repository
├── .gitignore                       # Allow-list of the files in the repository
├── .gitattributes                   # Git settings (line endings)
├── data/                            # Reference data (do not change)
│   ├── README.md                    # Contents, sources and licenses of the data
│   ├── sec-zip-list.csv             # Postal codes CH/FL with LV95 coordinates. Not in the repository
│   ├── SEC2026_Relais-Liste.csv     # Relay list SEC 2026. Not in the repository
│   ├── SEC2026_Relais-Liste.md      # Relay list as a Markdown table. Not in the repository
│   └── raw/                         # Unchanged source data
│       ├── ortschaftenverzeichnis_plz_2056.csv.zip       # swisstopo, postal codes (LV95)
│       ├── ortschaftenverzeichnis_plz_4326.csv.zip       # swisstopo, postal codes (WGS84)
│       ├── swissboundaries3d_2026-01_2056_5728.gpkg.zip  # swisstopo, boundaries
│       ├── swissnames3d_2026_2056.csv.zip                # swisstopo, geographical names
│       ├── swiss-map-vector1000_2056.gpkg.zip            # swisstopo, lakes and rivers
│       ├── uska-hb-voice-repeaters_2026-11-18.json       # USKA, relay list
│       └── SEC2026_relais-liste als video.mpg            # Source of the SEC relay list. Not in the repository
├── design/                          # Own specifications
│   ├── Funktionsbeschreibung.md     # Functional specification with numbers Dnnn
│   └── Technische-Umsetzung.md      # Technical implementation with numbers Tnnn
└── test/                            # Results of clarifications. Not in the repository
    ├── README.md
    ├── T803-Probekarte_*.svg        # Sample maps for simplifying the map data
    ├── T806_check_transformations.py  # Check of the coordinate transformations
    └── T806-Referenzpunkte.csv      # Reference points from swisstopo REFRAME
```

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
