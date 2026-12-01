# Folder `data/`

**Project Log2SwissMap** – reference data for the program.

Do not change the files in this folder without explicit permission (rule P01 in `CLAUDE.md`).

<br>

## Contents

| Folder and files                                   | Description                                |
| -------------------------------------------------- | ------------------------------------------ |
| -- README.md                                       | This file                                  |
| -- sec-zip-list.csv                                | Postal codes CH/FL with LV95 coordinates   |
| -- SEC2026_Relais-Liste.csv                        | Relay list SEC 2026                        |
| -- SEC2026_Relais-Liste.md                         | Same relay list as a Markdown table        |
| -- **raw/**                                        | Unchanged source files                     |
| -- -- ortschaftenverzeichnis_plz_2056.csv.zip      | swisstopo, postal codes, LV95              |
| -- -- ortschaftenverzeichnis_plz_4326.csv.zip      | swisstopo, postal codes, WGS84             |
| -- -- swissboundaries3d_2026-01_2056_5728.gpkg.zip | swisstopo, administrative boundaries, LV95 |
| -- -- swissnames3d_2026_2056.csv.zip               | swisstopo, geographical names, LV95        |
| -- -- swiss-map-vector1000_2056.gpkg.zip           | swisstopo, vector map 1:1 million, LV95    |
| -- -- uska-hb-voice-repeaters_2026-11-18.json      | USKA, HB voice repeater list               |
| -- -- SEC2026_relais-liste als video.mpg           | Source of the SEC relay list               |

<br>

## Files

| File | Description |
|---|---|
| `sec-zip-list.csv` | Postal codes of Switzerland and Liechtenstein with locality name and LV95 coordinates (`zip;town;e;n`). Taken over from the project SEC-HTML-Logger, derived from `raw/ortschaftenverzeichnis_plz_2056.csv.zip`. |
| `SEC2026_Relais-Liste.csv` | Relay list of the Swiss Emergency Contest 2026 (166 relays), taken over from the project SEC-HTML-Logger. Extracted by OCR from `raw/SEC2026_relais-liste als video.mpg`. |
| `SEC2026_Relais-Liste.md` | Same relay list as a Markdown table. |
| `raw/uska-hb-voice-repeaters_2026-11-18.json` | HB voice repeater list of the USKA (306 repeaters, data state 2026-11-18), stored unchanged as delivered by the USKA webpage. Primary source for relay locations (D065 in `design/Funktionsbeschreibung.md`). |
| `raw/swissboundaries3d_2026-01_2056_5728.gpkg.zip` | National, cantonal and municipal boundaries with population per municipality, edition 2026-01. |
| `raw/swissnames3d_2026_2056.csv.zip` | Geographical names, including peaks and hills, edition 2026. |
| `raw/swiss-map-vector1000_2056.gpkg.zip` | Swiss Map Vector 1000 (vector map 1:1 million, data state 2025-06): lakes, rivers, boundaries and names. Covers Switzerland and the surrounding area. |
| `raw/ortschaftenverzeichnis_plz_*.csv.zip` | Official directory of towns and cities with postal codes, in LV95 (`2056`) and WGS84 (`4326`). |

<br>

## Sources and licenses

| Data | Source | License |
|---|---|---|
| swisstopo data (`ortschaftenverzeichnis_plz_*`, `swissboundaries3d_*`, `swissnames3d_*`, `swiss-map-vector1000_*`) | Federal Office of Topography swisstopo, download server https://data.geo.admin.ch/ (retrieved 2026-11-09, 2026-11-13 and 2026-11-28) | Open Government Data: free use, source attribution required (© swisstopo) |
| `uska-hb-voice-repeaters_2026-11-18.json` | USKA, HB Voice Repeater List, publicly accessible webpage https://uska.ch/de/funkamateure/repeater-liste-und-bandplaene/hb-voice-repeater-list/ (retrieved 2026-11-28) | © USKA; no license stated on the webpage |
| `SEC2026_Relais-Liste.*` | Relay list of the Swiss Emergency Contest 2026, published by the USKA | © USKA |
