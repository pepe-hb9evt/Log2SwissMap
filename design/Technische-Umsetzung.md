# Log2SwissMap – Technische Umsetzung

## 1. Zu diesem Dokument

| Nr. | Inhalt |
|---|---|
| T001 | Dieses Dokument setzt Programmierkenntnisse voraus. |
| T002 | Dieses Dokument beschreibt, wie die Anforderungen aus `Funktionsbeschreibung.md` technisch umgesetzt werden. |
| T003 | Jeder Wissensblock hat eine eindeutige Nummer `Tnnn` (oder `TnnnX`). Sie dient zur Referenzierung in Begleitdokumenten und im Code. |
| T004 | Die Abkürzung **EE** steht für Entwicklungsetappe (vgl. D021). |

---

<br>

## 2. Rahmenbedingungen

| Nr. | Inhalt |
|---|---|
| T005 | Das Programm ist in Python 3.8+ geschrieben (D013, B22). Zusatzpakete nur mit Bewilligung des Benutzers (vgl. T030). Die Oberfläche verwendet `tkinter` (D014). |
| T006 | Alle Koordinaten werden im Schweizer Landeskoordinatensystem LV95 verarbeitet. LV95-Koordinaten sind ebene Koordinaten in Metern. Die Karte kann darum ohne Kartenprojektion direkt gezeichnet werden, und Distanzen lassen sich nach Pythagoras berechnen. |
| T007 | Die Versionsnummer steht an genau einer Stelle im Programmcode (D012). |

---

<br>

## 3. Datenquellen

| Nr. | Inhalt |
|---|---|
| T008 | **Ortschaften:** Amtliches Ortschaftenverzeichnis von swisstopo in LV95, Datei `data/raw/ortschaftenverzeichnis_plz_2056.csv.zip` (wird monatlich aktualisiert; D035). Verwendet werden die Spalten `Ortschaftsname`, `PLZ4`, `Gemeindename` (D035A), `Adressenanteil`, `E` und `N`. Die Mitte mehrerer Einträge (D036) ist der Mittelwert ihrer Koordinaten. Der Standort einer Gemeinde ist der nach `Adressenanteil` gewichtete Mittelwert ihrer Einträge. Gibt es einen Namen sowohl als Ortschaft als auch als Gemeinde, gilt die Ortschaft. |
| T008A | **Vergleich von Namen (D035B):** Beide Namen werden in Kleinbuchstaben ohne Akzente umgewandelt; Bindestriche werden zu Leerzeichen. Danach werden die Schreibweisen vereinheitlicht: `sant'` → `san `; die Wörter `b.`/`bei` → `bei`, `st.`/`st`/`sankt`/`saint` → `st`, `s.`/`san` → `san`, `sta.`/`santa` → `santa`. |
| T008B | **Namen in anderen Sprachen (D035C):** aus swissNAMES3D (T015), Datei `swissNAMES3D_PKT.csv`, Objektart `Ort`, Namenstypen `Exonym`, `Endonym` und `Namenspaar`; ein Namenspaar wird beim `/` in seine Teile zerlegt. Standort ist der Punkt aus swissNAMES3D. Punkte mit gleichem Namen, die weniger als 5 km auseinanderliegen, gelten als ein Ort (Mittelwert); liegen sie weiter auseinander, ist der Name mehrdeutig (D038A). Diese Namen gelten nur, wenn der Name nicht als Ortschaft oder Gemeinde vorkommt (T008). |
| T008C | **Reihenfolge der Auswertung einer Standortangabe:** (1) Postleitzahl (4 Ziffern); (2) Postleitzahl mit Name (z. B. `3714 Frutigen`; der Name hat Vorrang); (3) Kantonskürzel; (4) `Kanton`/`canton`/`cantone`/`chantun` mit Kantonsname; (5) Ortschaft, Gemeinde, Name in anderer Sprache (T008, T008B); (6) Kantonsname (T038A); (7) mögliche Standorte für D038A: alle Ortschaften und Gemeinden, deren Name ohne Zusatz gleich lautet. Als Zusatz gelten ein Teil in Klammern (`Matten (St. Stephan)`), ein Teil ab `bei` (`Matten b. Interlaken`) und ein angehängtes Kantonskürzel (`Wil SG`). Ein einzelner möglicher Standort wird ebenfalls nur vorgeschlagen, nicht direkt übernommen. |
| T008D | **Suche zum Eingetippten (D038B):** Durchsucht werden die Namen der Ortschaften und Gemeinden sowie die Postleitzahlen (angezeigt als `PLZ Ortschaft`), verglichen nach T008A. |
| T009 | **Karte:** swissBOUNDARIES3D von swisstopo (Landes-, Kantons-, Bezirks- und Gemeindegrenzen), Stand 2026-01, in LV95. Datei `swissboundaries3d_2026-01_2056_5728.gpkg.zip` (ca. 37 MB) von data.geo.admin.ch. Wird jährlich aktualisiert (D039). |
| T009A | **Ortschaften auf der Karte (D039, D041 bis D041B):** Berechnet mit `studies/city_selection.py` (Daten 2026-01, 64 Ortschaften) und als Liste mit Name, LV95-Punkt und Lage der Beschriftung (`right`, `left`, `above`, `below`) im Programm abgelegt. Grundlagen: Gemeinden mit Einwohnerzahl aus swissBOUNDARIES3D (Ebene `tlm_hoheitsgebiet`, `objektart` = `Gemeindegebiet`, Feld `einwohnerzahl`), Kantonsflächen aus `tlm_kantonsgebiet` (Feld `kantonsflaeche`), Hauptorte als Tabelle im Skript (AR: Herisau, Sitz von Regierung und Parlament). Der Abstand wird zwischen den Punkten gemessen. Punkt einer Ortschaft: Mittelwert ihrer Einträge im Ortschaftenverzeichnis (T008). Grösste Ortschaft einer zusammengelegten Gemeinde (D041B): höchste Einwohnerkategorie der Objektart `Ort` in swissNAMES3D. |
| T010 | **Seen und Flüsse:** Swiss Map Vector 1000 von swisstopo (Landeskarte 1:1 Million als Vektordaten), Stand 2025-06, in LV95. Datei `data/raw/swiss-map-vector1000_2056.gpkg.zip` (ca. 40 MB). Sie enthält alle grösseren Seen als Flächen (Ebene `T22_DKM1M_GEWAESSER_PLY`) und die Flüsse mit Namen als Linien (Ebene `T26_DKM1M_GEWAESSER_LIN`, u. a. Rhein, Rhône, Aare, Reuss, Limmat, Inn, Ticino). Die Daten reichen über die Schweiz hinaus: Seen, die ganz oder teilweise in der Schweiz liegen, werden ganz übernommen (D040); Flüsse werden auf die Landesgrenze zugeschnitten. |
| T011 | **Lizenz:** Alle Daten von swisstopo sind seit 1.3.2021 frei nutzbar, auch kommerziell. Einzige Bedingung ist die Quellenangabe (`© swisstopo`, D047). |
| T012 | **Aufbereitung:** Die Rohdaten sind für die Darstellung zu gross und zu detailliert. Ein Hilfsskript liest sie einmalig, vereinfacht die Linien und schreibt eine kleine Kartendatei, die das Programm verwendet. Das GeoPackage ist eine SQLite-Datenbank und lässt sich mit dem Python-Modul `sqlite3` lesen; die Geometrien (GeoPackage-Binärformat mit WKB) werden mit `struct` entschlüsselt. Ablageort der Kartendatei: ausserhalb von `data/` (P01) oder mit Bewilligung darin. Die Aufbereitung ist Teil des Programms, damit der Knopf „Daten aktualisieren“ sie erneut ausführen kann (D017). |
| T013 | **Vereinfachung:** Douglas-Peucker-Verfahren mit einer Toleranz von 250 m; Koordinaten auf ganze Meter gerundet. Gemeinsame Grenzen benachbarter Kantone werden nur einmal vereinfacht, damit keine Lücken oder Doppellinien entstehen. |

---

<br>

## 4. Namen von Bergen und Hügeln (EE 4 und EE 5)

| Nr. | Inhalt |
|---|---|
| T014 | Die Kartendaten swissBOUNDARIES3D (T009) enthalten nur Grenzen, keine Namen von Bergen oder Hügeln. Dafür ist eine weitere Datenquelle nötig. |
| T015 | **swissNAMES3D** von swisstopo ist die umfassendste Sammlung geografischer Namen der Schweiz und Liechtensteins (über 400 000 Einträge), u. a. mit Geländenamen wie Gipfeln und Pässen, in LV95 und mit Höhenangabe. Ausgabe 2026 als `swissnames3d_2026_2056.csv.zip` (ca. 33 MB) von data.geo.admin.ch. Lizenz wie T011. |
| T016 | Das Hilfsskript (T012) filtert aus swissNAMES3D nur die Objektarten für Berge (Gipfel) und Hügel und schreibt eine kleine Namensliste mit Name, Objektart und Koordinaten (D059, D061). Objektarten (Ausgabe 2026): Berge = `Hauptgipfel`, `Gipfel` und `Alpiner Gipfel` (5443 verschiedene Namen), Hügel = `Haupthuegel` und `Huegel` (3346 verschiedene Namen). Viele Namen kommen mehrfach vor; eindeutig werden sie mit dem Kanton (T019, T020). |
| T017 | **Zerlegen des Relais-Namens:** Ein Relais-Name besteht aus einem Amateurfunk-Rufzeichen und einem Standortnamen, eventuell ergänzt um eine Frequenzangabe (z. B. `Relais HB9T Niederhorn 439.300`), eine Relais-Kanalnummer (z. B. `Relais HB9F Niesen RU 724`), eine Mode-Bezeichnung (FM, DMR, C4FM) oder ein Kantonskürzel. Häufig kommen diese Elemente in dieser Reihenfolge vor, garantiert ist das aber nicht. Die einzelnen Elemente werden wie folgt erkannt:<br />-- Rufzeichen: Es beginnt mit „HB“ und entspricht den Formatvorgaben nach T026. In der USKA-Liste sind 305 Schweizer Relais aufgeführt (303 mit einem HB9- und zwei mit einem HB4-Rufzeichen) sowie ein Liechtensteiner Relais (HB0).<br />-- Frequenzangabe: eine Zahl mit zwei bis vier Stellen vor und drei oder vier Stellen nach dem Dezimalzeichen (Punkt oder Komma), eventuell mit dem Zusatz „MHz“ (z. B. `29.650`, `145.2875`, `1298.475`). In der SEC-Liste ist sie oft gekürzt (`438.4...`).<br />-- Relais-Kanalnummer: im 70-cm-Band „RU“ gefolgt von einer dreistelligen Zahl, im 2-m-Band „RV“ gefolgt von einer zweistelligen Zahl; dazwischen kann ein Leerzeichen stehen.<br />-- Kantonskürzel: eines der 26 amtlichen Kürzel, als eigenes Wort oder mit Schrägstrich angehängt (z. B. `Alp Stofel SZ`, `Schmiedrued/AG`). Es wird abgetrennt und bei mehreren Treffern zur Auswahl verwendet.<br />-- Standortname: der verbleibende Text. Lange Namen sind in Relais-Listen oder Logs manchmal gekürzt (oft mit `...`); sie werden dann über den Wortanfang abgeglichen. |
| T018 | **Suchreihenfolge (D061):** Gesucht wird der Standortname (QTH) aus der USKA-Liste: (1) Berge in der Namensliste, (2) Hügel in der Namensliste, (3) Ortschaften in `data/sec-zip-list.csv`, jeweils eingeschränkt auf den Kanton aus der USKA-Liste. Der erste eindeutige Treffer gilt. Ohne Treffer gilt die Mitte des Locator-Felds aus der USKA-Liste (Genauigkeit ca. 5 km). |
| T019 | **Relais-Dateien (D065, D067):** Zwei getrennte Dateien:<br />-- `data/raw/uska-hb-voice-repeaters_2026-11-18.json`: die HB-Voice-Repeater-Liste der USKA, unverändert so abgelegt, wie sie von der Schnittstelle der USKA-webpage geliefert wird (306 Einträge; pro Relais u. a. `call`, `qth`, `kanton`, `locator`, `alt`, `tx`, `rx`, `status`). Quelle siehe `data/README.md`.<br />-- `data/relais-handeintraege.json`: die Handeinträge des Entwicklungsteams; pro Eintrag Relais-Name wie im Log, Rufzeichen, Frequenzen, Standortname, LV95-Koordinaten und Bemerkung zur Herkunft.<br />Abgleich der SEC-Liste 2026 (Stand 2026-11-28): 163 von 166 Relais sind in der USKA-Liste eindeutig; `HB9FS Bad Ramsach` (2×) und `HB9FS Basel` fehlen und kommen in die Handeinträge. |
| T020 | **Abgleich mit der USKA-Liste (D065):** (1) Rufzeichen und Ausgabefrequenz vergleichen. Die USKA-Liste nennt die Frequenzen aus Sicht des Relais (`tx` = Ausgabe), Logs und die SEC-Liste aus Sicht des Benutzers (Empfangsfrequenz = Ausgabe des Relais). (2) Bleiben mehrere Treffer, entscheidet der Standortname (Vergleich ohne Akzente, Leer- und Satzzeichen; gekürzte Namen über den Wortanfang; ein genau passender Name hat Vorrang). (3) Fehlt die Frequenz, wird nur über Rufzeichen und Standortname abgeglichen. |

---

<br>

## 5. Einlesen der Log-Datei

| Nr. | Inhalt |
|---|---|
| T021 | **ADIF:** Felder haben die Form `<NAME:Länge>Wert`; der Kopfteil endet mit `<EOH>`, jede Verbindung mit `<EOR>`. Feldnamen sind unabhängig von Gross- und Kleinschreibung. Der Kopfteil enthält kein Feld für das eigene Rufzeichen; dieses steht pro Verbindung in `STATION_CALLSIGN` oder `OPERATOR` (T027). Lesbar mit der Standardbibliothek (D023). |
| T022 | **Cabrillo:** Jede Zeile hat die Form `SCHLÜSSEL: Wert`. Der Kopfteil enthält u. a. `CALLSIGN:`, `GRID-LOCATOR:`, `ADDRESS-CITY:` und `ADDRESS-POSTALCODE:` (T027). Die QSO-Zeilen (`QSO: ...`) sind durch Leerzeichen getrennt; welches Feld was enthält, hängt vom Contest ab. Die Felder werden darum nummeriert (1 = erstes Feld nach `QSO:`, D027). |
| T023 | **Formatbeschreibungen:**<br />-- ADIF: https://adif.org/318/ADIF_318.htm<br />-- Cabrillo: https://wwrof.org/cabrillo/ |
| T024 | **CSV:** Modul `csv`. Zulässig sind Dateien mit oder ohne Kopfzeile; für die Namen in der Kopfzeile gibt es keine Vorgaben. Trennzeichen ist Komma oder Semikolon. Trennzeichen und Kopfzeile werden mit `csv.Sniffer` erkannt. Ohne Kopfzeile werden die Spalten mit Buchstaben bezeichnet (A, B, ..., vgl. D027). |
| T025 | **Automatische Spaltenerkennung (D030, D033):** Rufzeichen über das Format nach T026 und über bekannte ADIF-Namen (`CALL`); Postleitzahl als 4-stellige Zahl, die in der PLZ-Tabelle steht; Ortschaft als Text, der in der Ortschaftstabelle steht; Kantonskürzel als eines der 26 amtlichen Kürzel oder `FL` für Liechtenstein. Vorgeschlagen wird eine Spalte nur, wenn mindestens 70 % ihrer nicht leeren Zellen passen (D033); bei mehreren Kandidaten die Spalte mit dem höchsten Anteil. Verbindungen auf dem Band `11m` (CB-Rufzeichen, T026 Punkt 6) werden bei der Erkennung der Rufzeichen-Spalte nicht mitgezählt; dazu muss die Band-Spalte bekannt sein (ADIF `BAND`). Spalten, deren Name (bei `NOTES`-Werten der Teil nach `NOTES:`) mit `MY` beginnt (z. B. `MY_CITY`, `NOTES:MyPLZ`), gelten als Angaben zur eigenen Station: Sie werden nicht als Standort des Funkpartners, sondern bevorzugt als eigener Standort vorgeschlagen. |
| T026 | **Format eines Rufzeichens (D030):** 1) Ein Rufzeichen (ohne allfällige Vor- und Zusätze) besteht aus mindestens drei Zeichen.<br />2) Als Zeichen sind nur Buchstaben (A–Z) und Ziffern (0–9) zulässig.<br />3) Mindestens eine Ziffer muss an zweiter oder dritter Stelle stehen.<br />3a) Vor dem letzten Ziffernblock muss mindestens ein Buchstabe stehen. Rufzeichen sind z. B. `A99EVT`, `9A9EVT`, `AA9999E`, `HB9EVT`; keine Rufzeichen sind Bandangaben wie `20M`, `160M`, `70CM`.<br />4) Das letzte Zeichen muss ein Buchstabe sein.<br />5) Ein Rufzeichen kann einen Vorsatz haben, der aus ein bis drei Zeichen besteht, mit einem Schrägstrich vom Rufzeichen abgetrennt ist und nicht dem unter 1) bis 4) genannten Format entspricht (z. B. `HB9/DL0ZZZ`). Ein Rufzeichen-Zusatz wird nach einem Schrägstrich angehängt (z. B. `/P`, `/M`).<br />6) Ausnahme CB-Rufzeichen: Steht im Log beim Band `11m`, ist das Rufzeichen ein CB-Rufzeichen. Es besteht aus beliebig vielen Zeichen (Ziffern sowie Gross- und Kleinbuchstaben); das erste Zeichen ist ein Grossbuchstabe. |
| T027 | **Eigenes Rufzeichen und eigener Standort (D028, D029):** Das eigene Rufzeichen und der eigene Standort<br />-- stehen beim ADIF-Format nicht im Kopfteil, sondern in jeder Funkverbindung, z. B. in den Feldern `STATION_CALLSIGN` oder `OPERATOR` bzw. `MY_POSTAL_CODE`, `MY_CITY`, `MY_GRIDSQUARE`; beim SEC-HTML-Logger im Feld `NOTES` (`MyPLZ = ...`),<br />-- stehen beim Cabrillo-Format im Kopfteil unter `CALLSIGN:` bzw. `ADDRESS-POSTALCODE:`, `ADDRESS-CITY:`, `GRID-LOCATOR:`,<br />-- sind in einer CSV-Datei nur unter Umständen zu finden (als Spalte mit immer dem gleichen Inhalt in allen Zeilen).<br />Erkennung des eigenen Rufzeichens nach D033A: (1) ADIF-Feld `STATION_CALLSIGN`; (2) Kopfangabe (Cabrillo `CALLSIGN:`); (3) Spalte, in der jede nicht leere Zelle ein Wort im Format nach T026 enthält und das Rufzeichen ohne Vorsatz und Zusatz überall gleich ist. Aus einer Zelle wird das erste Wort im Rufzeichenformat übernommen. |
| T028 | **Standort des Funkpartners (D029):** Für den Standort des Funkpartners gibt es im ADIF-Format kein Feld für die Postleitzahl. Mögliche Felder sind `QTH`, `GRIDSQUARE`, `SRX_STRING` (empfangener Contest-Austausch), `NOTES` und `COMMENT`. Beim Cabrillo-Format kann er im empfangenen Austausch der QSO-Zeile stehen. |
| T028A | **Band, Mode und Submode (D029A, D051A):** Im ADIF-Format stehen sie in den Feldern `BAND`, `MODE` und `SUBMODE` (z. B. `MODE` = `MFSK`, `SUBMODE` = `FT4`). Diese Felder werden immer vorgeschlagen; sonst wird eine Spalte über ihre Inhalte erkannt (Bandangaben wie `2m`, `70cm`; bekannte Mode-Bezeichnungen). |
| T029 | **Werte in Freitextfeldern (D025):** Werte wie `HisPLZ = 1003` oder `TRX Route = ...` im ADIF-Feld `NOTES` werden über das Muster `Name = Wert` (getrennt durch `;`) als eigene Spalten angeboten. |

---

<br>

## 6. Darstellung und PNG-Export: Varianten

| Nr. | Inhalt |
|---|---|
| T030 | **Variante A, nur Standardbibliothek:** Anzeige mit `tkinter` (Canvas). `tkinter` kann eine Zeichnung aber nur als PostScript speichern, nicht als PNG. Für PNG müsste das Programm die Karte selbst in Pixel umrechnen und die PNG-Datei mit `zlib` und `struct` schreiben. Machbar, aber aufwendig, besonders für Beschriftungen. |
| T031 | **Variante B, mit `matplotlib`:** Zeichnet Flächen, Grenzen, Striche, Markierungen und Beschriftungen und speichert die Karte direkt als PNG (D049, D050). Lässt sich in ein `tkinter`-Fenster einbetten (D014). Gebogene Striche als Bézierkurve (T034). Braucht die Bewilligung des Benutzers (B22). |
| T032 | **Variante C, Python erzeugt SVG/HTML:** Die Karte wird als SVG geschrieben und im Browser angezeigt. Für PNG braucht es wieder eine Umwandlung (Browser oder Zusatzpaket). |
| T033 | **Empfehlung:** Variante B. Sie erfüllt D049 und D050 mit wenig Code; die Aufbereitung der Daten (T012, T016) bleibt bei der Standardbibliothek. |
| T034 | **Gebogener Strich (D045):** quadratische Bézierkurve; der Kontrollpunkt liegt rechtwinklig zur Mitte der Verbindung, um etwa 10 % der Streckenlänge versetzt. |

---

<br>

## 7. Koordinaten und Gipfel (EE 2 und EE 4)

| Nr. | Inhalt |
|---|---|
| T035 | **Reihenfolge Ost/Nord (D055):** In LV95 liegt der Ostwert der Schweiz zwischen ca. 2 480 000 und 2 840 000, der Nordwert zwischen ca. 1 070 000 und 1 300 000; in LV03 entsprechend ohne die führende 2 bzw. 1 (ca. 480 000–840 000 und 70 000–300 000). Die Werte sind darum eindeutig unterscheidbar. LV03 wird durch Addition von 2 000 000 (Ost) und 1 000 000 (Nord) näherungsweise in LV95 umgerechnet. |
| T036 | **WGS84 (D053, D054):** Eingelesen werden Grad mit Dezimalstellen, Grad und Minuten mit Dezimalstellen sowie Grad/Minuten/Sekunden; das Gradzeichen und die Minuten- und Sekundenzeichen sind optional. Ausgabe immer als Grad/Minuten/Sekunden.<br />Genauigkeit (geprüft 2026-11-28 an 102 Referenzpunkten gegen swisstopo REFRAME, Details in `studies/README.md`): Näherungsformel WGS84 → LV95 höchstens 0,33 m, LV95 → WGS84 höchstens 2,2 m, LV03 → LV95 durch Addition höchstens 1,4 m. Die Mitte eines QTH-Locator-Felds weicht bei 6 Zeichen bis 3,8 km ab, bei 8 Zeichen bis 350 m, bei 10 Zeichen bis 15 m. |
| T037 | **SOTA-Gipfelkennungen (D058):** Die Gipfelliste des SOTA-Programms enthält pro Gipfel Kennung, Name und WGS84-Koordinaten. Bezugsquelle und Lizenz sind zu prüfen (T807). |

---

<br>

## 8. Kantone und Offline-Betrieb

| Nr. | Inhalt |
|---|---|
| T038 | **Mitte des Kantons (D037):** Das Hilfsskript (T012) berechnet für jeden Kanton und für Liechtenstein den Flächenschwerpunkt aus den Grenzen von swissBOUNDARIES3D und speichert ihn mit dem Kantonskürzel. Liegt der Schwerpunkt ausserhalb des Kantons (z. B. bei Kantonen mit Exklaven oder stark gebogener Form), wird ein Punkt im Innern gewählt. |
| T038A | **Kantonsnamen (D037A):** Die Namen der 26 Kantone und Liechtensteins in Deutsch, Französisch, Italienisch, Rätoromanisch und Englisch stehen als Tabelle im Programm. Verglichen wird nach T008A. |
| T039 | **Offline oder online (D017):**<br />**Offline** (alle Daten lokal): + funktioniert ohne Internet (z. B. im Feld oder am Contest-Standort); + unabhängig von Webdiensten, deren Adressen oder Schnittstellen sich ändern können; + schnell und immer gleiches Ergebnis; – Daten müssen von Hand aktualisiert werden (Ortschaften monatlich, Grenzen jährlich); – Programmpaket einige MB grösser; – nur die eigene, vereinfachte Vektorkarte, keine detaillierte Landeskarte als Hintergrund.<br />**Online** (Daten oder Kartenkacheln beim Start bzw. bei Bedarf von swisstopo laden): + immer aktuelle Daten; + detaillierte Landeskarte als Hintergrund möglich; + kleineres Programmpaket; – braucht Internet; – abhängig von Verfügbarkeit und Änderungen der Dienste; – langsamer; – Kartenkacheln im PNG-Export brauchen zusätzliche Pakete und eine sorgfältige Quellenangabe.<br />**Mischform:** offline als Standard, dazu ein Knopf „Daten aktualisieren“, der die Rohdaten bei Bedarf herunterlädt und neu aufbereitet.<br />**Gewählt:** Mischform (D017). |
| T040 | **Parameterdatei (D018):** JSON-Datei `log2swissmap-settings.json` im Ordner `%APPDATA%\log2swissmap\` des Benutzers; geschrieben mit dem Modul `json` (UTF-8). Sie enthält eine Formatversion, damit eine spätere Programmversion ältere Dateien erkennt (D011). Ab Programmversion 0.02.00 gilt Formatversion 2 (Schlüssel `my_call` und `my_location` statt `own_call` und `own_location`); Dateien mit Formatversion 1 werden nicht übernommen. |

---

<br>

## 9. Zu prüfen

| Nr. | Inhalt |
|---|---|
| T807 | Bezugsquelle, Format und Lizenz der SOTA-Gipfelliste für die Schweiz (T037). |
