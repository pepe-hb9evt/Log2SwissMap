# Folder `studies/`

**Project Log2SwissMap** – results of studies (sample maps, accuracy checks, proposals). Not part of the repository; the automated tests are in `tests/`.

<br>

## Contents

| Folder and files                            | Description                                                            |
| ------------------------------------------- | ---------------------------------------------------------------------- |
| -- README.md                                | This file                                                              |
| -- city_selection.py                        | Computes the places on the map (T009A) and draws the sample maps below |
| -- Probekarte_Staedte.png                   | Sample map with the selected places and test contacts                  |
| -- Probekarte_Staedte_ohne_Verbindungen.png | Same map without contacts                                              |
| -- T803-Probekarte_0025m.svg                | Sample map, simplification tolerance 25 m                              |
| -- T803-Probekarte_0100m.svg                | Sample map, simplification tolerance 100 m                             |
| -- T803-Probekarte_0250m.svg                | Sample map, simplification tolerance 250 m                             |
| -- T803-Probekarte_0500m.svg                | Sample map, simplification tolerance 500 m                             |
| -- T803-Probekarte_1000m.svg                | Sample map, simplification tolerance 1000 m                            |
| -- T806_check_transformations.py            | Accuracy check of the coordinate transformations                       |
| -- T806-Referenzpunkte.csv                  | Reference points from the swisstopo REFRAME service                    |
| -- t803_samples.py                          | Builds the simplified map data and the sample maps                     |
| -- testmap_frutigen.py                      | Builds the test map Frutigen                                           |
| -- Testkarte_Frutigen.svg                   | Test map with six radio contacts from Frutigen                         |
| -- Testkarte_Frutigen.png                   | Same test map as PNG                                                   |

<br>

## Sample maps

Sample maps for choosing the simplification tolerance of the map data (T013 in `design/Technische-Umsetzung.md`): how far the map data can be simplified without the map looking coarse. Each map shows the national border CH/FL, the cantonal borders, the lakes and the rivers of D039. The tolerance is the maximum deviation of a simplified line from the original.

| Tolerance | Points | Map data |
|---|---|---|
| 25 m | 41 346 | 727 kB |
| 100 m | 15 276 | 269 kB |
| 250 m | 7 663 | 135 kB |
| 500 m | 4 368 | 77 kB |
| 1000 m | 2 490 | 44 kB |

Data: © swisstopo (swissBOUNDARIES3D, Swiss Map Vector 1000), see `data/README.md`.

<br>

## Coordinate transformations

`T806_check_transformations.py` (Python 3.8+, standard library only) checks the approximate coordinate transformations (T035 and T036 in `design/Technische-Umsetzung.md`) against reference values of the rigorous swisstopo transformation service REFRAME (https://geodesy.geo.admin.ch/reframe/).

- `python T806_check_transformations.py fetch ../data/sec-zip-list.csv T806-Referenzpunkte.csv` retrieves the reference values (every 40th locality of `data/sec-zip-list.csv`, 102 points).
- `python T806_check_transformations.py check T806-Referenzpunkte.csv` prints the deviations.

Result of 2026-11-28 (102 reference points):

| Transformation | Mean | Max |
|---|---|---|
| WGS84 → LV95 (swisstopo approximate formula) | 0.11 m | 0.33 m |
| LV95 → WGS84 (swisstopo approximate formula) | 0.58 m | 2.18 m |
| LV03 → LV95 (+2 000 000 / +1 000 000) | 0.67 m | 1.37 m |
| QTH locator, 6 characters → centre of the field | 2055 m | 3795 m |
| QTH locator, 8 characters → centre of the field | 210 m | 354 m |
| QTH locator, 10 characters → centre of the field | 8.9 m | 14.4 m |

`T806-Referenzpunkte.csv`: `zip;town;e_lv95;n_lv95;lat_wgs84;lon_wgs84;e_lv03_ref;n_lv03_ref` (UTF-8, `;`-separated, LF). Data: © swisstopo.

<br>

## Test map Frutigen

`Testkarte_Frutigen.svg` (and `.png`) shows a first test of the map with six fictitious radio contacts from Frutigen (own location) to Oerlikon, Wallisellen, Aarau, Olten, Allschwil and Vernier. It uses the simplified map data (tolerance 250 m), the 50 largest cities (political municipalities by population), slightly curved lines and the program information line (D048).

- Locations from `data/sec-zip-list.csv`: Frutigen, Wallisellen, Olten, Allschwil and Vernier by locality name or postal code; Aarau has two postal codes and is placed at the centre of both (D036). Oerlikon is not an official locality name; postal code 8050 (Zürich) is used.
- `python testmap_frutigen.py <swissBOUNDARIES3D.gpkg> <SMV1000.gpkg> ../data/sec-zip-list.csv Testkarte_Frutigen.svg` creates the SVG (Python 3.8+, standard library only, uses `t803_samples.py`). The GeoPackages are the unzipped files from `data/raw/`. The PNG was converted from the SVG with `rsvg-convert`.
- Simple label rule for this test: if another partner lies within 8 km to the east, the label is placed to the west of the marker.

<br>

## Cities on the map (proposal)

`city_selection.py` computes a proposal for the cities on the map (D039, D041) and draws `Probekarte_Staedte.png` (with the contacts of `tests/reference/sample.adi`) and `Probekarte_Staedte_ohne_Verbindungen.png`. Run it from the project folder: `python studies/city_selection.py` (uses `log2swissmap.py` and the raw files in `data/raw/`).

Rule of the proposal (2026-12-01):

- Every canton gets its largest municipality and its capital (may be the same); no minimum distance for these.
- Number of places per canton by area, mandatory places included: below 500 km² 1, below 1000 km² 2, below 2000 km² 3, below 4000 km² 4, otherwise 5.
- Free places are filled with municipalities of at least 3000 inhabitants, largest first, if they are at least 12 km away from all places already chosen.
- Liechtenstein: Vaduz.
- Label and point: the locality of the same name; for merged municipalities without such a locality (e.g. Glarus Nord) the locality with the largest population category in swissNAMES3D (Näfels). The point is the mean of its entries in the postal code directory.
- Labels: right of the point. For two places closer than 12 km (only possible for mandatory places) the labels are placed left and right, or above and below if the places lie more one above the other (e.g. Allschwil/Basel, Buchs/Vaduz, Appenzell/Schwende-Rüte, Näfels/Glarus).

Result: 64 places. Data: © swisstopo.
