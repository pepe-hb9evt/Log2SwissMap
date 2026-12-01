# Funktionsbeschreibung für Log2SwissMap

## 1. Zu diesem Dokument

| Nr. | Funktion |
|---|---|
| D001 | Dieses Dokument setzt voraus, dass der Leser die üblichen Fachbegriffe des Amateurfunks kennt und mit Contest-Logs vertraut ist. |
| D002 | Gestützt auf die *Project Rules* (vgl. Datei `CLAUDE.md` im Projektordner) wird in diesem Dokument die Funktionalität der Software und allfälliger ergänzender Tools beschrieben. Es wurde zu Projektbeginn erstellt, bevor auch nur eine Zeile Programmcode geschrieben wurde. |
| D003 | Während der Entwicklung, der Alpha-/Beta-Tests und der Weiterentwicklung sind Anpassungen und Ergänzungen möglich. Bei Anpassungen im Rahmen der Weiterentwicklung ist jeweils anzugeben, ab welcher Programmversion sie gelten. |
| D004 | In diesem Dokument hat jede Bestimmung eine eindeutige Nummer `Dnnn` (oder `DnnnX`). Sie dient zur Referenzierung in Begleitdokumenten und im Code. |
| D005 | G02 und G03 (vgl. `CLAUDE.md` im Projektordner) gelten sinngemäss auch für dieses Dokument: Später hinzugefügte Bestimmungen erhalten die nächste freie Nummer oder eine eingeschobene Nummer mit Buchstaben; bestehende Nummern ändern sich nicht; entfernte Bestimmungen werden in Kapitel 16 aufgeführt. |
| D006 | Bestimmungen mit dem Vermerk (Wunsch) beschreiben eine erwünschte, aber nicht zwingende Funktion. Alle übrigen Bestimmungen sind Pflicht. |

---

<br>

## 2. Zweck der Software

| Nr. | Funktion |
|---|---|
| D007 | Das Programm zeichnet eine Karte der Schweiz, auf der der eigene Standort und die Standorte aller Funkpartner aus einem Contest-Log eingetragen und miteinander verbunden sind. |
| D008 | Die Standortangaben können vielfältig sein, zum Beispiel Schweizer Postleitzahlen, Ortschaftsnamen, Kantonskürzel, QTH-Locator, Schweizer Landeskoordinaten (LV03, LV95), WGS84-Koordinaten, Namen von Schweizer Bergen oder deren SOTA-Gipfelkennungen. |
| D009 | Hauptanwendung sind Logs von Schweizer Funkrunden, Schweizer Contests usw., bei denen der Standort der Funkpartner bekannt ist (z. B. aus einer Teilnehmerliste) oder bekannt gegeben wird (z. B. als Teil des Contest-Rapports oder in einer Vorstellungsrunde, die protokolliert wird). Jedes andere Log ist ebenfalls verwendbar, sofern es pro Funkverbindung eine maschinell auswertbare Standortangabe enthält (vgl. D056). |

---

<br>

## 3. Versionierung

| Nr. | Funktion |
|---|---|
| D010 | Programmversion: Sie hat die Form `MAJOR.MINOR.PATCH`; MINOR und PATCH sind von Beginn an zweistellig. Vor der ersten finalen Version gilt `0.xx.yy` (erste Version `0.01.00`), danach `1.xx.yy`. |
| D011 | MAJOR wird erhöht, wenn sich das Format der Parameterdatei (D018) so ändert, dass ältere Parameterdateien nicht mehr eingelesen werden können. MINOR wird bei neuen Funktionen erhöht, PATCH bei Fehlerkorrekturen. |
| D012 | Die Versionsnummer wird in der Statuszeile der Benutzeroberfläche (unten rechts in der Form `log2swissmap Version 0.02.00`) und auf der Karte angezeigt (D048) und in jeden Eintrag des Changelogs geschrieben (technisch: T007). Git-Tags setzt der Benutzer selbst (vgl. B25). |

---

<br>

## 4. Technische Rahmenbedingungen

| Nr. | Funktion |
|---|---|
| D013 | Das Programm ist ein Python-Programm. |
| D014 | Die Bedienung erfolgt über eine grafische Benutzeroberfläche (Fenster mit Knöpfen; technisch: T005). |
| D015 | Unterstützt wird Windows. |
| D015A | (Wunsch) Das Programm läuft auch unter macOS und Linux. |
| D016 | Der Programmname ist „log2swissmap“, die Programmdatei heisst `log2swissmap.py`. |
| D017 | Das Programm läuft offline; alle benötigten Daten liegen lokal vor. Ein Knopf „Daten aktualisieren“ lädt bei Bedarf die aktuellen Rohdaten von swisstopo herunter und bereitet sie neu auf (T012, T039). |
| D018 | Das Programm darf eigene Dateien erstellen. Es speichert seine Einstellungen (z. B. gewählte Markierung und Strichart, letzte Spaltenzuordnung) und verwendet sie beim nächsten Start wieder (technisch: T040). |
| D019 | Regelungen zur Sprache der Benutzeroberfläche sind in P03 und P04 in `CLAUDE.md` festgelegt. |

---

<br>

## 5. Ablauf und Entwicklungsetappen

| Nr. | Funktion |
|---|---|
| D020 | Der Ablauf hat vier Schritte:<br />(1) Log-Datei wählen und einlesen (Kapitel 6),<br />(2) Spalten zuordnen und bestätigen (Kapitel 7),<br />(3) Karte zeichnen und anzeigen (Kapitel 9),<br />(4) auf Wunsch die Karte als PNG-Datei exportieren (D050). |
| D021 | Das Programm wird in fünf Entwicklungsetappen entwickelt (in diesem Dokument abgekürzt mit „EE“):<br />-- EE 1: Grundfunktionen mit Postleitzahlen, Ortschaftsnamen und Kantonskürzeln (Kapitel 5 bis 9),<br />-- EE 2: zusätzlich Auswertung von QTH-Locator (Maidenhead-Locator) und Koordinaten (Kapitel 10),<br />-- EE 3: zusätzlich Standorte aus einer Teilnehmerliste (Kapitel 11),<br />-- EE 4: zusätzlich Auswertung von SOTA-Gipfelkennungen und Bergnamen (Kapitel 12),<br />-- EE 5: grafisch korrekte Darstellung von Relais-Verbindungen (Kapitel 13). |
| D022 | Mit einer weiteren Entwicklungsetappe wird erst begonnen, wenn die Alpha-Tests der vorhergehenden Entwicklungsetappe erfolgreich abgeschlossen worden sind. |

---

<br>

## 6. EE 1: Einlesen der Log-Datei

| Nr. | Funktion |
|---|---|
| D023 | Das Programm fordert den Benutzer auf, eine Log-Datei mit den Logging-Daten anzugeben. Zulässig sind die Formate ADIF, Cabrillo und CSV (technisch: T021 bis T024). Das Programm liest die Datei ein. |
| D024 | In keinem dieser Formate ist einheitlich festgelegt, wie das Feld bzw. die Spalte für das Rufzeichen, die Postleitzahl oder die Ortschaft heissen muss. Daher müssen die für dieses Programm relevanten Spalten zugeordnet werden (Kapitel 7). |
| D025 | Insbesondere kann das Programm das Datenformat des SEC-HTML-Loggers auswerten. Dazu gehören die Angaben der Form `Schlüssel = Wert` im ADIF-Feld `NOTES` (z. B. `HisPLZ = 1003`). Sie erscheinen in der Spaltenzuordnung als eigene Spalten (technisch: T029). |
| D023A | Nach dem Start zeigt das Programm einen Startbildschirm in grosser Schrift mit dem Text „Welcome to Log2SwissMap by HB9EVT“, der URL der Bezugsquelle (D048), einem kurzen Hinweis zum Zweck des Programms, den zwei grossen Knöpfen „Log-Datei öffnen“ und „Daten aktualisieren“ (D017) und darunter dem Hinweis auf die Kaffeekasse des Autors mit der URL https://buymeacoffee.com/pepe.hb9evt. Beide URLs sind Links, die die webpage im Standard-Browser öffnen. |
| D026 | Kann die Datei nicht gelesen werden, zeigt das Programm eine Fehlermeldung an, und der Benutzer kann eine andere Datei wählen. |

---

<br>

## 7. EE 1: Zuordnung der Spalten

| Nr. | Funktion |
|---|---|
| D027 | Nach dem Einlesen zeigt das Programm die ersten 5 Funkverbindungen mit allen verfügbaren Spalten. Als Spaltenüberschriften dienen beim ADIF-Format die Feldnamen, beim Cabrillo-Format die Feldnummern der QSO-Zeile (1 = erstes Feld nach `QSO:`) und beim CSV-Format die Namen aus der Kopfzeile, sofern vorhanden, ersatzweise Buchstaben (1. Spalte = „A“, 2. Spalte = „B“ usw.). |
| D028 | Bei Datenformaten mit Kopfteil (z. B. Cabrillo `CALLSIGN:`) sucht das Programm dort nach Rufzeichen und Standort der eigenen Station. Erkannte Angaben zeigt es ebenfalls an (technisch: T027). |
| D029 | Der Benutzer gibt an:<br />(1) in welcher Spalte das Rufzeichen des Funkpartners steht,<br />(2) in welcher Spalte die Standortangabe des Funkpartners steht (Postleitzahl, Ortschaftsname oder Kantonskürzel),<br />(3) wie das eigene Rufzeichen und die Standortangabe des eigenen Standorts lauten, entweder durch Wahl einer Spalte bzw. einer Kopfangabe oder durch direkte Eingabe. |
| D029A | Zusätzlich gibt der Benutzer an, in welchen Spalten Band, Mode und Submode stehen. Diese Angaben sind freiwillig; sie werden für den Filter (D051) und die Beschriftung (D052) gebraucht. |
| D029B | Eigenes Rufzeichen und eigener Standort werden für jede Funkverbindung einzeln aus der gewählten Spalte gelesen, das Rufzeichen mit Vorsatz und Zusatz so, wie es im Log steht. Eine direkte Eingabe gilt für alle Funkverbindungen des Logs. |
| D030 | (Wunsch) Das Programm erkennt am Format der Inhalte die richtigen Spalten selbst und schlägt sie vor. Der Benutzer muss die Zuordnung dann bestätigen oder ändern. |
| D031 | Haben nicht alle Spalten im Fenster Platz, erscheint ein horizontaler Scrollbalken. |
| D032 | Mit zwei Knöpfen blättert der Benutzer in der Anzeige um jeweils 5 Funkverbindungen vorwärts bzw. rückwärts. Am Anfang des Logs ist der Knopf „zurück“ deaktiviert, am Ende des Logs der Knopf „vorwärts“. |
| D033 | Zu D030: Das Programm schlägt eine Spalte nur dann vor, wenn mindestens 70 % ihrer nicht leeren Zellen dem erwarteten Inhalt entsprechen (Rufzeichen, Postleitzahl, Ortschaftsname oder Kantonskürzel). So verhindern einzelne falsch erfasste Einträge die Erkennung nicht. Die Erkennungsregeln stehen in T025 bis T028. |
| D033A | Zu D030, eigenes Rufzeichen: Enthält ein ADIF-Log das Feld `STATION_CALLSIGN`, wird immer dieses vorgeschlagen. Sonst schlägt das Programm eine Spalte nur vor, wenn jede nicht leere Zelle ein Wort im Rufzeichenformat enthält und dieses Rufzeichen ohne Vorsatz und Zusatz in allen Zellen gleich ist. Weitere Wörter, Vorsatz, Zusatz und Gross-/Kleinschreibung dürfen sich unterscheiden (z. B. `Pepe HB9EVT`, `PEPE HB9EVT`, `Pepe HB9EVT/P`, `DL/HB9EVT`). Die 70-%-Regel nach D033 gilt hier nicht. |
| D034 | Hat der Benutzer alle Angaben gemacht, bestätigt er mit einem Knopf, dass alle Angaben stimmen. Erst danach wird die Karte gezeichnet. |

---

<br>

## 8. EE 1: Bestimmung der Standorte

| Nr. | Funktion |
|---|---|
| D035 | Der Standort einer Funkstation ist der Standort ihrer Ortschaft. Er wird aus der Postleitzahl oder dem Ortschaftsnamen bestimmt (Datenquelle: T008). |
| D035A | Als Ortschaftsname gelten auch die Namen der politischen Gemeinden (z. B. `Matten bei Interlaken`). |
| D035B | Beim Vergleich der Namen gelten folgende Schreibweisen als gleich: `b.` = `bei`; `St.` = `Sankt` = `Saint`; `S.` = `San` = `Sant'`; `Sta.` = `Santa`. Gross-/Kleinschreibung und Akzente spielen keine Rolle. |
| D035C | Erkannt werden auch Ortsnamen in anderen Sprachen (z. B. `Genf`, `Neuenburg`, `Sitten`, `Coire`), und die Teile von zweisprachigen Namen einzeln (z. B. `Biel` und `Bienne` für `Biel/Bienne`; technisch: T008B). |
| D036 | Gibt es zu einer Postleitzahl oder zu einem Ortschaftsnamen mehrere Einträge (z. B. `1000` mit `Lausanne 25`, `Lausanne 26`, `Lausanne 27`), so gilt als Standort die Mitte aller dieser Einträge. |
| D037 | Ist die Standortangabe ein Kantonskürzel, liegt der Standort in der Mitte der Kantonsfläche (technisch: T038). |
| D037A | Statt des Kantonskürzels kann auch der Name des Kantons stehen, auf Deutsch, Französisch, Italienisch, Rätoromanisch oder Englisch (z. B. `Tessin`, `Ticino`, `Wallis`, `Valais`; technisch: T038A). Ist der Name zugleich ein Ortschaftsname (z. B. `Genf`, `Bern`, `Zug`), gilt er als Ortschaft; als Kanton gilt er nur mit vorangestelltem `Kanton`, `canton`, `cantone` oder `chantun` (z. B. `Kanton Bern`). |
| D038 | Kann für eine oder mehrere Funkverbindungen kein Standort bestimmt werden, werden deren Rufzeichen ohne Verbindungsstrich in einer Zeile am unteren Rand der Karte aufgelistet. Zudem meldet das Programm die Anzahl solcher Verbindungen und zeigt sie in einer Liste an. Dies gilt auch, wenn der eigene Standort einer Funkverbindung nicht bestimmt werden kann. |
| D038A | Gibt es Funkverbindungen ohne eindeutigen Standort, fragt das Programm vor dem Zeichnen, ob der Benutzer die Standorte präzisieren will. Bejaht er, zeigt es eine Tabelle mit allen nicht zuweisbaren Standortangaben (die Liste nach D038). Gleiche Angaben stehen nur einmal in der Tabelle; die Wahl gilt für alle betroffenen Funkverbindungen.<br />-- Hat eine Angabe mehrere mögliche Standorte (z. B. `Matten`: `Matten b. Interlaken` oder `Matten (St. Stephan)`), wählt der Benutzer in einem Auswahlmenü einen der Vorschläge.<br />-- Ist eine Angabe ganz unbekannt, tippt der Benutzer in einem leeren Eingabefeld einen Ortschaftsnamen oder eine Postleitzahl ein (D038B). |
| D038B | Zum Eingetippten sucht das Programm passende Ortschaften. Sind es höchstens 9 Ortschaften, deren Name den eingetippten Text irgendwo enthält, erscheinen sie neben dem Eingabefeld zum Anklicken. Sonst erscheinen die Ortschaften, deren Name mit dem eingetippten Text beginnt, sofern es höchstens 9 sind. Sind es auch so 10 oder mehr, erscheint keine Auswahl; eine bereits angezeigte Auswahl verschwindet wieder, wenn der Benutzer Zeichen löscht und es dadurch mehr Treffer werden. Eine Postleitzahl wird über ihren Anfang gesucht. |
| D038C | Nach der Tabelle zeichnet das Programm alle Funkverbindungen, deren Standort nun eindeutig ist. Die Rufzeichen der weiterhin unklaren Funkverbindungen stehen in der Statuszeile und nach D038 am unteren Rand der Karte. |

---

<br>

## 9. EE 1: Karte

| Nr. | Funktion |
|---|---|
| D039 | Das Programm zeichnet eine Karte der Schweiz und des Fürstentums Liechtenstein mit Landes- und Kantonsgrenzen, Seen, den Flüssen Rhein, Rhone, Aare, Reuss, Limmat, Inn und Ticino sowie ausgewählten Ortschaften (D041). Die Ortschaften sind beschriftet. |
| D040 | Seen an der Landesgrenze (z. B. Genfersee, Bodensee, Lago Maggiore, Lago di Lugano) werden ganz gezeichnet, auch der Teil ausserhalb der Schweiz. |
| D041 | Die Ortschaften auf der Karte werden pro Kanton nach folgender Regel ausgewählt (technisch: T009A):<br />(1) Jeder Kanton erhält in jedem Fall seine grösste Gemeinde und seinen Hauptort; das kann dieselbe Gemeinde sein.<br />(2) Die Anzahl Ortschaften pro Kanton hängt von der Kantonsfläche ab: unter 500 km² 1, unter 1000 km² 2, unter 2000 km² 3, unter 4000 km² 4, sonst 5. Die Ortschaften nach (1) zählen mit, werden aber auch dann gezeichnet, wenn sie die Anzahl überschreiten.<br />(3) Freie Plätze werden mit den grössten weiteren Gemeinden ab 3000 Einwohnern gefüllt, sofern sie mindestens 12 km von allen bereits gewählten Ortschaften entfernt liegen.<br />(4) Für Liechtenstein wird Vaduz gezeichnet.<br />Die Liste wird bei der Entwicklung des Programms einmalig ermittelt und für die Karte aufbereitet. Eine erneute Aufbereitung in späteren Versionen ist nicht vorgesehen, auch nicht über den Knopf „Daten aktualisieren“ (D017). |
| D041A | Die Beschriftung steht rechts vom Punkt. Liegen zwei Ortschaften weniger als 12 km auseinander (nur bei Ortschaften nach D041 (1) möglich), stehen die Beschriftungen links und rechts der Punkte oder, wenn die Ortschaften eher übereinander liegen, oberhalb und unterhalb, damit beide lesbar sind (z. B. Allschwil/Basel, Appenzell/Schwende-Rüte). |
| D041B | Als Name und Standort einer Gemeinde gilt die Ortschaft mit gleichem Namen (auch mit einem Teil des Namens, z. B. Ilanz für Ilanz/Glion). Hat eine zusammengelegte Gemeinde keine solche Ortschaft, gilt ihre grösste Ortschaft mit deren Namen (z. B. Näfels für Glarus Nord). |
| D042 | Eingezeichnet werden der eigene Standort mit dem eigenen Rufzeichen (D029) und die Standorte der Funkpartner mit deren Rufzeichen. |
| D042A | Enthält das Log mehrere eigene Standorte (z. B. erster Tag `HB9EVT` in Frutigen, zweiter Tag `HB9EVT/P` in Thun; D029B), werden alle eigenen Standorte eingezeichnet. |
| D043 | Liegen mehrere Funkpartner am selben Standort, stehen ihre Rufzeichen untereinander bei der Markierung. Dasselbe gilt für mehrere eigene Rufzeichen am selben eigenen Standort (z. B. `HB9EVT` und `HB9EVT/P`). |
| D044 | Jeder Standort erhält an der Stelle der Ortschaft eine Markierung. Der Benutzer wählt die Art der Markierung: Fähnchen, Punkt, Kreis oder Kreuz. |
| D045 | Ein Strich verbindet den eigenen Standort der jeweiligen Funkverbindung mit dem Standort des Funkpartners. Der Benutzer wählt die Art des Strichs: gerade oder leicht gebogen. |
| D046 | Mehrere Verbindungen mit demselben Funkpartner vom selben eigenen Standort aus (z. B. auf verschiedenen Bändern) ergeben nur einen Strich. Wurde derselbe Funkpartner von zwei eigenen Standorten aus gearbeitet, ergibt das zwei Striche. |
| D047 | Die Karte enthält die Quellenangabe der Kartendaten (`© swisstopo`, T011). |
| D048 | Die Karte zeigt zudem den Programmnamen, die Version (D012), den Autor und die URL der Bezugsquelle des Programms (https://github.com/pepe-hb9evt/Log2SwissMap). |
| D049 | Die Karte wird in der Benutzeroberfläche angezeigt. Ein Knopf vergrössert sie auf Bildschirmgrösse. |
| D049A | In der Anzeige auf Bildschirmgrösse steht oben links der Hinweis „Press ESC to return“. Mit der Taste ESC kehrt der Benutzer zur normalen Anzeige zurück. |
| D050 | Ein Knopf exportiert die angezeigte Karte als PNG-Datei. |
| D051 | Der Benutzer kann die Karte nach Band und nach Mode filtern: Angezeigt werden nur die Verbindungen auf den gewählten Bändern bzw. in den gewählten Modes. |
| D051A | Im Filter nach Mode erscheint der Mode allein, wenn kein Submode angegeben ist, sonst die Kombination in der Form `Mode\Submode` (z. B. `MFSK`, `MFSK\FT4`, `MFSK\FT8`). Jede Kombination ist ein eigener Eintrag. |
| D052 | Mit je einem Knopf wählt der Benutzer, ob auf der Karte hinter dem Rufzeichen in Klammern das Band, der Mode oder beides angezeigt wird. Ist ein Submode angegeben, wird statt des Modes der Submode angezeigt (z. B. `FT8` statt `MFSK`). Bei mehreren Verbindungen mit demselben Funkpartner (D046) werden alle Bänder bzw. Modes aufgeführt, zuerst die Bänder, dann die Modes, z. B. `HB9ZZA (2m, 70cm, FM)`. |

---

<br>

## 10. EE 2: QTH-Locator und Koordinaten

| Nr. | Funktion |
|---|---|
| D053 | Folgende Locator- und Koordinatenformate können ausgewertet werden:<br />-- QTH-Locator (Maidenhead-Locator; Eingabeformat: 6 (üblich), 8 oder 10 Zeichen),<br />-- CH1903/LV03 (Eingabeformat: je 6 Ziffern für Nord und Ost),<br />-- CH1903+/LV95 (Eingabeformat: je 7 Ziffern für Nord und Ost),<br />-- WGS84 (Eingabeformate: Grad mit Dezimalstellen, z. B. `46.94809`; Grad und Minuten mit Dezimalstellen, z. B. `46°56.885'`; Grad/Minuten/Sekunden, z. B. `46°56'53"`; als Dezimalzeichen werden Punkt und Komma akzeptiert). |
| D054 | Gibt das Programm selbst WGS84-Koordinaten aus, verwendet es die Schreibweise Grad/Minuten/Sekunden mit Komma als Dezimalzeichen. |
| D055 | Bei LV03 und LV95 erkennt das Programm die Reihenfolge von Ost- und Nordwert selbst (T035). |

---

<br>

## 11. EE 3: Teilnehmerliste

| Nr. | Funktion |
|---|---|
| D056 | Steht der Standort der Funkpartner nicht im Log, sondern in einer publizierten Teilnehmerliste (z. B. Swiss Mountain Day Contest), kann der Benutzer diese Liste zusätzlich einlesen. Der Standort eines Funkpartners wird dann über sein Rufzeichen aus der Liste übernommen. |
| D057 | Die Teilnehmerliste ist eine CSV-Datei. Wie bei den Log-Dateien ist nicht bekannt, in welcher Spalte welche Information steht und ob es eine Kopfzeile gibt bzw. wie deren Überschriften lauten. Für das Einlesen und die Zuordnung der Spalten gelten darum die Kapitel 6 und 7 sinngemäss. |

---

<br>

## 12. EE 4: SOTA-Gipfelkennungen und Bergnamen

| Nr. | Funktion |
|---|---|
| D058 | Als Standortangaben werden zusätzlich SOTA-Gipfelkennungen der Schweiz (Form `HB/BE-001`) und Namen von Schweizer Bergen ausgewertet. |
| D059 | Der Standort ist der Gipfel (Datenquellen: T015, T037). |

---

<br>

## 13. EE 5: Relais-Verbindungen

| Nr. | Funktion |
|---|---|
| D060 | Bei Funkverbindungen über ein Relais wird der Standort des Relais anhand des Relais-Namens bestimmt. |
| D061 | Ein Relais ist nach einem Berg, einem Hügel oder einer Ortschaft benannt. Der Standortname des Relais (aus der USKA-Liste, D065) wird in dieser Reihenfolge gesucht: zuerst unter den Bergen, dann unter den Hügeln, dann unter den Ortschaften, jeweils im angegebenen Kanton (T015 bis T020). |
| D062 | Der Strich einer Relais-Verbindung führt vom eigenen Standort zum Relais und von dort zum Funkpartner. |
| D063 | Wurde ein Relais für mehrere Funkverbindungen verwendet, wird der Strich vom eigenen Standort zum Relais nur einmal gezeichnet. Vom Relais aus führt je ein Strich zu den einzelnen Funkpartnern. |
| D064 | Der Benutzer gibt in der Spaltenzuordnung (Kapitel 7) zusätzlich an, wo der Verbindungsweg (direkt oder Relais-Name) steht. Im SEC-HTML-Logger ist das die CSV-Spalte 6 (`TRX Route`) bzw. im ADIF-Export das Feld `NOTES` (`TRX Route = ...`). |
| D065 | Alle Logs werden gleich behandelt: Die Relais-Angaben eines Logs werden primär mit der HB-Voice-Repeater-Liste der USKA abgeglichen (Rufzeichen, Frequenz und Standortname; T019, T020). Nur wenn sich dort kein eindeutiges Resultat ergibt, kommen andere Listen zum Einsatz, zuerst die Handeinträge (D067). |
| D066 | Einträge der USKA-Liste werden unabhängig von ihrem Status verwendet (qrv = in Betrieb, qrx = zurzeit ausser Betrieb, qrt = definitiv ausser Betrieb, planned = geplant), weil ein Log aus einer Zeit stammen kann, in der das Relais noch oder schon in Betrieb war. |
| D067 | Relais, die in der USKA-Liste fehlen oder dort nicht eindeutig sind, ermittelt das Entwicklungsteam von Hand. Diese Handeinträge stehen in einer eigenen Datei und werden nicht mit der USKA-Liste vermischt (T019). |
| D068 | Wird auch in den anderen Listen kein eindeutiger Standort gefunden, wird die Verbindung wie eine direkte Verbindung gezeichnet und in der Meldung nach D038 aufgeführt. |

---

<br>

## 14. Test

| Nr. | Funktion |
|---|---|
| D069 | Getestet wird nur mit eigens erstellten Testdaten oder mit Testdaten, die der Benutzer zur Verfügung stellt, nie mit echten Logs (vgl. P11 in `CLAUDE.md`). |
| D070 | Als Ausgangspunkt dienen die Referenzdateien aus dem Projekt SEC-HTML-Logger (`tests/reference/expected.ADI` und `expected.CSV`). |

---

<br>

## 15. Offene Punkte

| Nr. | Funktion |
|---|---|
| – | (keine) |

---

<br>

## 16. Nicht mehr gültige Bestimmungen

Hier stehen Bestimmungen, die nicht mehr gelten, mit ihrem letzten Wortlaut. Ihre Nummern werden nicht wieder vergeben (G02).

| Nr. | Funktion |
|---|---|
| – | (keine) |
