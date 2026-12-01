"""Log2SwissMap - shows the radio contacts of an amateur radio log on a map of Switzerland.

Development stage EE 1 (design/Funktionsbeschreibung.md, chapters 5 to 9).
Python 3.8+, standard library plus matplotlib (approved, P08).
Requirement numbers Dnnn refer to design/Funktionsbeschreibung.md,
knowledge blocks Tnnn to design/Technische-Umsetzung.md.
"""
import csv
import glob
import io
import json
import math
import os
import re
import sqlite3
import struct
import sys
import tempfile
import unicodedata
import urllib.request
import zipfile
from collections import OrderedDict

# T007 The version number is defined only here
VERSION = "0.02.00"
PROGRAM_NAME = "log2swissmap"
AUTHOR = "Pepe HB9EVT"
SOURCE_URL = "https://github.com/pepe-hb9evt/Log2SwissMap"
COFFEE_URL = "https://buymeacoffee.com/pepe.hb9evt"

SETTINGS_FORMAT = 2  # T040
MAPDATA_FORMAT = 2
SUGGESTION_LIMIT = 9  # D038B maximum number of suggestions shown
CLUSTER_M = 5000  # T008B points closer than this are one place
TOLERANCE_M = 250  # T013 simplification tolerance
DETECTION_SHARE = 0.70  # D033 minimum share of matching cells
PAGE_SIZE = 5  # D027, D032

# P04 All user interface texts in one central place (P03: English only during early development)
TEXT = {
    "title": "Log2SwissMap",
    "open_log": "Open log file...",
    "update_data": "Update data",
    "prev": "< Previous 5",
    "next": "Next 5 >",
    "partner_call": "Call sign of the station worked",
    "partner_location": "Location of the station worked",
    "my_call": "My Call Sign",
    "my_location": "My Location (postal code or locality)",
    "band": "Band (optional, for filter and labels)",
    "mode": "Mode (optional, for filter and labels)",
    "submode": "Submode (optional, for filter and labels)",
    "none": "(none)",
    "manual": "(manual entry)",
    "header_prefix": "Header",
    "confirm": "Confirm and draw map",
    "header_info": "Header information found: ",
    "no_header_info": "No header information found.",
    "marker": "Marker",
    "line": "Line",
    "show_band": "Show band",
    "show_mode": "Show mode",
    "filter_band": "Bands",
    "filter_mode": "Modes",
    "apply": "Apply",
    "fullscreen": "Full screen",
    "export_png": "Export PNG...",
    "back": "Back to column mapping",
    "markers": OrderedDict([("flag", "Flag"), ("dot", "Dot"), ("circle", "Circle"), ("cross", "Cross")]),
    "lines": OrderedDict([("curved", "Slightly curved"), ("straight", "Straight")]),
    "err_read": "The file could not be read:\n{0}\n\nPlease choose another file.",
    "err_no_rows": "The file contains no radio contacts.",
    "err_mapping": "Please choose the columns for the call sign and the location of the stations worked.",
    "err_my_location": "Please choose a column for My Location or enter it directly.",
    "err_mapdata": "The map data could not be prepared:\n{0}",
    "unresolved_title": "Locations not found",
    "unresolved_msg": "{0} radio contact(s) without location:\n\n{1}",
    "clarify_ask": "{0} radio contact(s) have no unique location.\n\nDo you want to clarify the locations now?",
    "clarify_title": "Clarify locations",
    "clarify_info": "Choose a proposal or type a locality name or postal code. Leave empty to skip.",
    "clarify_text": "Location in log",
    "clarify_calls": "Call signs",
    "clarify_choice": "Location",
    "clarify_ok": "Draw map",
    "clarify_cancel": "Skip",
    "clarify_empty": "(empty)",
    "fullscreen_hint": "Press ESC to return",
    "welcome": "Welcome to Log2SwissMap by HB9EVT",
    "welcome_text": "Show the radio contacts of your log on a map of Switzerland and Liechtenstein.\nOpen a log file (ADIF, Cabrillo or CSV) to start.",
    "coffee_text": "If you like this software and use it regularly, the author would be happy about\na contribution to his coffee fund and a short message:",
    "version_label": "{0} Version {1}",
    "unresolved_line": "Without location: ",
    "my_suffix": "my location",
    "status_ready": "Ready.",
    "status_loaded": "{0}: {1} radio contacts",
    "status_map": "{0} stations worked on the map, {1} without location",
    "status_unclear": "{0} stations worked on the map; still without location: {1}",
    "preparing": "Preparing map data, please wait...",
    "update_confirm": "Download the latest data from swisstopo and prepare the map data again?\nThis needs an internet connection.",
    "update_replace": "The file {0} already exists in data/raw. Replace it?",
    "update_done": "Map data updated.",
    "update_failed": "Update failed:\n{0}",
    "png_saved": "Map saved as {0}",
    "footer": "{0} {1} - {2} - {3}",
    "source": "Map data: © swisstopo",
}

# D037 Official canton abbreviations by canton number (swissBOUNDARIES3D)
CANTONS = {1: "ZH", 2: "BE", 3: "LU", 4: "UR", 5: "SZ", 6: "OW", 7: "NW", 8: "GL", 9: "ZG",
           10: "FR", 11: "SO", 12: "BS", 13: "BL", 14: "SH", 15: "AR", 16: "AI", 17: "SG",
           18: "GR", 19: "AG", 20: "TG", 21: "TI", 22: "VD", 23: "VS", 24: "NE", 25: "GE", 26: "JU"}

CANTON_CODES = set(CANTONS.values()) | {"FL"}

# D037A T038A Canton names in German, French, Italian, Romansh and English
CANTON_NAMES = {
    "ZH": ["Zürich", "Zurich", "Zurigo", "Turitg"],
    "BE": ["Bern", "Berne", "Berna"],
    "LU": ["Luzern", "Lucerne", "Lucerna"],
    "UR": ["Uri"],
    "SZ": ["Schwyz", "Schwytz", "Svitto", "Sviz"],
    "OW": ["Obwalden", "Obwald", "Obvaldo", "Sursilvania"],
    "NW": ["Nidwalden", "Nidwald", "Nidvaldo", "Sutsilvania"],
    "GL": ["Glarus", "Glaris", "Glarona", "Glaruna"],
    "ZG": ["Zug", "Zoug", "Zugo"],
    "FR": ["Freiburg", "Fribourg", "Friburgo", "Friburg"],
    "SO": ["Solothurn", "Soleure", "Soletta", "Soloturn"],
    "BS": ["Basel-Stadt", "Bâle-Ville", "Basilea Città", "Basilea-Citad", "Basel-City"],
    "BL": ["Basel-Landschaft", "Bâle-Campagne", "Basilea Campagna", "Basilea-Champagna", "Basel-Country"],
    "SH": ["Schaffhausen", "Schaffhouse", "Sciaffusa", "Schaffusa"],
    "AR": ["Appenzell Ausserrhoden", "Appenzell Rhodes-Extérieures", "Appenzello Esterno", "Appenzell Dadora",
           "Appenzell Outer Rhodes"],
    "AI": ["Appenzell Innerrhoden", "Appenzell Rhodes-Intérieures", "Appenzello Interno", "Appenzell Dadens",
           "Appenzell Inner Rhodes"],
    "SG": ["St. Gallen", "Saint-Gall", "San Gallo", "Son Gagl", "St. Gall"],
    "GR": ["Graubünden", "Grisons", "Grigioni", "Grischun"],
    "AG": ["Aargau", "Argovie", "Argovia"],
    "TG": ["Thurgau", "Thurgovie", "Turgovia"],
    "TI": ["Tessin", "Ticino", "Tessin"],
    "VD": ["Waadt", "Vaud", "Vad"],
    "VS": ["Wallis", "Valais", "Vallese", "Vallais"],
    "NE": ["Neuenburg", "Neuchâtel"],
    "GE": ["Genf", "Genève", "Ginevra", "Genevra", "Geneva"],
    "JU": ["Jura"],
    "FL": ["Liechtenstein", "Fürstentum Liechtenstein", "Principality of Liechtenstein"],
}
CANTON_PREFIXES = ("kanton", "canton", "cantone", "chantun", "kt")

# D041 D041A Places on the map, selected once during development (T009A, studies/city_selection.py,
# data 2026-01): name, LV95 point, position of the label relative to the point
CITIES = [
    ("Genève", 2500113, 1117906, "right"), ("Frauenfeld", 2709870, 1268264, "right"),
    ("Sion", 2593812, 1120000, "right"), ("Baden", 2664140, 1257495, "right"), ("Aarau", 2646492, 1249552, "right"),
    ("Freienbach", 2699795, 1229035, "right"), ("Schwyz", 2692391, 1208841, "right"),
    ("Zürich", 2682477, 1248289, "right"), ("Sarnen", 2661518, 1194163, "left"),
    ("Fribourg", 2578371, 1183816, "right"), ("Näfels", 2723008, 1217639, "above"),
    ("Glarus", 2723578, 1211371, "below"), ("Altdorf", 2691539, 1192698, "right"),
    ("Stans", 2670439, 1201511, "below"), ("Olten", 2635345, 1244330, "right"),
    ("Solothurn", 2607094, 1228788, "right"), ("Herisau", 2738993, 1249942, "left"),
    ("Delémont", 2593116, 1246158, "right"), ("Chur", 2759418, 1191614, "right"),
    ("Lausanne", 2538390, 1152949, "right"), ("Luzern", 2665282, 1211719, "above"),
    ("Lugano", 2717247, 1096351, "right"), ("Bellinzona", 2722244, 1117842, "right"),
    ("Zug", 2681775, 1224987, "right"), ("Allschwil", 2608119, 1266785, "left"),
    ("Liestal", 2622319, 1259243, "right"), ("St. Gallen", 2745590, 1254177, "above"),
    ("Schaffhausen", 2690654, 1284944, "right"), ("Bern", 2598928, 1199587, "right"),
    ("Basel", 2611203, 1267213, "right"), ("Neuchâtel", 2561091, 1204938, "right"),
    ("Schwende-Rüte", 2750949, 1240583, "below"), ("Appenzell", 2748674, 1244133, "above"),
    ("Winterthur", 2697841, 1261746, "right"), ("Biel/Bienne", 2585627, 1220844, "right"),
    ("Thun", 2613107, 1177751, "right"), ("La Chaux-de-Fonds", 2553518, 1216847, "right"),
    ("Uster", 2696678, 1244980, "right"), ("Yverdon-les-Bains", 2539046, 1181074, "right"),
    ("Bulle", 2570739, 1163327, "right"), ("Montreux", 2559594, 1142748, "right"),
    ("Wil", 2721342, 1258486, "right"), ("Kreuzlingen", 2730373, 1278580, "right"),
    ("Nyon", 2507196, 1137793, "right"), ("Martigny", 2571875, 1105781, "right"),
    ("Monthey", 2562486, 1122611, "right"), ("Sierre", 2607190, 1126764, "right"),
    ("Wohlen", 2663402, 1244675, "right"), ("Burgdorf", 2613761, 1211833, "right"),
    ("Locarno", 2704228, 1114340, "right"), ("Langenthal", 2626210, 1229118, "right"),
    ("Mendrisio", 2720015, 1081085, "right"), ("Brig-Glis", 2642684, 1129605, "right"),
    ("Buchs", 2754473, 1225393, "left"), ("Sursee", 2650828, 1224745, "right"), ("Davos", 2783773, 1186656, "right"),
    ("Estavayer", 2554942, 1188726, "right"), ("Widnau", 2766027, 1252782, "right"),
    ("Hochdorf", 2664752, 1224318, "right"), ("Landquart", 2761706, 1203460, "right"),
    ("Porrentruy", 2572488, 1251729, "right"), ("Ilanz/Glion", 2734731, 1181757, "right"),
    ("St. Moritz", 2783866, 1151052, "right"), ("Vaduz", 2757674, 1223440, "right"),
]

# D039 Rivers shown on the map (values of NAME_LANG in Swiss Map Vector 1000, T010)
RIVERS = ["Rhein [GER]", "Rhône", "Le Rhône [FRA]", "Aare [GER]", "Reuss [GER]", "Limmat [GER]",
          "En/Inn", "Inn [GER]", "Ticino [ITA]", "Fiume Ticino [ITA]"]

# D017 Data sets that the button "Update data" downloads (swisstopo STAC API)
STAC_URL = "https://data.geo.admin.ch/api/stac/v0.9/collections/{0}/items"
DOWNLOADS = [
    ("ch.swisstopo.swissboundaries3d", r"swissboundaries3d_.*_2056_5728\.gpkg\.zip$"),
    ("ch.swisstopo.swiss-map-vector1000", r"swiss-map-vector1000_2056\.gpkg\.zip$"),
    ("ch.swisstopo-vd.ortschaftenverzeichnis_plz", r"ortschaftenverzeichnis_plz_2056\.csv\.zip$"),
]

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RAW_DIR = os.path.join(BASE_DIR, "data", "raw")


# ---------------------------------------------------------------------------
# Settings and data folder (D018, T040)
# ---------------------------------------------------------------------------

def app_dir():
    """Folder for settings and prepared map data (T040)."""
    if sys.platform.startswith("win"):
        base = os.environ.get("APPDATA") or os.path.expanduser("~")
    elif sys.platform == "darwin":
        base = os.path.expanduser("~/Library/Application Support")
    else:
        base = os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config")
    path = os.path.join(base, PROGRAM_NAME)
    os.makedirs(path, exist_ok=True)
    return path


def settings_path():
    return os.path.join(app_dir(), PROGRAM_NAME + "-settings.json")


def load_settings():
    """D018 Load stored settings; unknown or broken files are ignored."""
    defaults = {"format": SETTINGS_FORMAT, "marker": "flag", "line": "curved", "show_band": False,
                "show_mode": False, "mapping": {}, "last_dir": "", "my_call": "", "my_location": ""}
    try:
        with open(settings_path(), encoding="utf-8") as f:
            data = json.load(f)
        if data.get("format") == SETTINGS_FORMAT:
            defaults.update(data)
        if defaults["marker"] not in TEXT["markers"]:
            defaults["marker"] = "flag"
        if defaults["line"] not in TEXT["lines"]:
            defaults["line"] = "curved"
    except (OSError, ValueError):
        pass
    return defaults


def save_settings(settings):
    """D018 Store settings as JSON (T040)."""
    settings["format"] = SETTINGS_FORMAT
    try:
        with open(settings_path(), "w", encoding="utf-8") as f:
            json.dump(settings, f, ensure_ascii=False, indent=2)
    except OSError:
        pass


# ---------------------------------------------------------------------------
# Reading log files (D023 to D026, T021 to T024, T029)
# ---------------------------------------------------------------------------

class LogData:
    """Log as table: column names, rows (dicts) and header information."""

    def __init__(self, fmt, columns, rows, header):
        self.fmt = fmt
        self.columns = columns
        self.rows = rows
        self.header = header


def read_text(path):
    with open(path, "rb") as f:
        raw = f.read()
    for encoding in ("utf-8-sig", "cp1252", "latin-1"):
        try:
            return raw.decode(encoding)
        except UnicodeDecodeError:
            continue
    return raw.decode("latin-1", errors="replace")


def read_log(path):
    """D023 Read an ADIF, Cabrillo or CSV file; raises ValueError if unreadable (D026)."""
    text = read_text(path)
    stripped = text.lstrip()
    if re.search(r"<eoh>|<eor>", text, re.IGNORECASE) or path.lower().endswith((".adi", ".adif")):
        data = parse_adif(text)
    elif stripped.upper().startswith("START-OF-LOG") or re.search(r"^QSO:", text, re.MULTILINE):
        data = parse_cabrillo(text)
    else:
        data = parse_csv(text)
    if not data.rows:
        raise ValueError(TEXT["err_no_rows"])
    return data


def parse_adif(text):
    """T021 ADIF: <NAME:length>value, header ends with <EOH>, each record with <EOR>."""
    tag = re.compile(r"<([A-Za-z0-9_]+)(?::(\d+)(?::[A-Za-z])?)?>")
    header, rows, record = {}, [], OrderedDict()
    in_header = not text.lstrip().startswith("<")
    pos = 0
    while True:
        m = tag.search(text, pos)
        if not m:
            break
        name, length = m.group(1).upper(), m.group(2)
        value = ""
        pos = m.end()
        if length is not None:
            value = text[pos:pos + int(length)]
            pos += int(length)
        if name == "EOH":
            in_header = False
        elif name == "EOR":
            if record:
                rows.append(expand_notes(record))
            record = OrderedDict()
        elif in_header:
            header[name] = value.strip()
        else:
            record[name] = value.strip()
    if record:
        rows.append(expand_notes(record))
    columns = []
    for row in rows:
        for key in row:
            if key not in columns:
                columns.append(key)
    return LogData("ADIF", columns, rows, header)


def expand_notes(record):
    """D025, T029 Values of the form 'key = value' in NOTES/COMMENT become own columns."""
    for field in ("NOTES", "COMMENT"):
        if field in record:
            for part in record[field].split(";"):
                if "=" in part:
                    key, value = part.split("=", 1)
                    key = key.strip()
                    if key:
                        record["%s:%s" % (field, key)] = value.strip()
    return record


def parse_cabrillo(text):
    """T022 Cabrillo: header lines 'KEY: value'; QSO lines numbered by field (D027)."""
    header, rows = OrderedDict(), []
    width = 0
    for line in text.splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        key = key.strip().upper()
        if key == "QSO":
            fields = value.split()
            width = max(width, len(fields))
            rows.append(OrderedDict((str(i + 1), v) for i, v in enumerate(fields)))
        elif key not in ("END-OF-LOG", "SOAPBOX"):
            header[key] = value.strip()
    columns = [str(i + 1) for i in range(width)]
    return LogData("Cabrillo", columns, rows, header)


def column_letters(index):
    """D027 Column names A, B, ..., Z, AA, AB, ..."""
    name = ""
    index += 1
    while index:
        index, rest = divmod(index - 1, 26)
        name = chr(ord("A") + rest) + name
    return name


def parse_csv(text):
    """T024 CSV with or without header row, separator comma or semicolon."""
    sample = text[:20000]
    try:
        dialect = csv.Sniffer().sniff(sample, delimiters=",;")
    except csv.Error:
        class dialect(csv.excel):  # fallback when the sniffer fails
            delimiter = ";" if sample.count(";") > sample.count(",") else ","
    table = [r for r in csv.reader(io.StringIO(text), dialect) if any(c.strip() for c in r)]
    if not table:
        raise ValueError(TEXT["err_no_rows"])
    width = max(len(r) for r in table)
    has_header = looks_like_header(table)
    if has_header:
        names, used = [], set()
        for i in range(width):
            name = table[0][i].strip() if i < len(table[0]) else ""
            name = name or column_letters(i)
            while name in used:
                name += "_"
            used.add(name)
            names.append(name)
        body = table[1:]
    else:
        names = [column_letters(i) for i in range(width)]
        body = table
    rows = [OrderedDict((names[i], (r[i].strip() if i < len(r) else "")) for i in range(width)) for r in body]
    return LogData("CSV", names, rows, {})


def looks_like_header(table):
    """A first row without call signs or postal codes, followed by rows with such values, is a header."""
    if len(table) < 2:
        return False
    def score(row):
        return sum(1 for c in row if is_callsign(c) or re.fullmatch(r"\d{4}", c.strip() or "x"))
    first = score(table[0])
    rest = sum(score(r) for r in table[1:6]) / max(1, len(table[1:6]))
    numeric_first = sum(1 for c in table[0] if re.fullmatch(r"[\d.:,]+", c.strip() or "x"))
    return first == 0 and numeric_first == 0 and rest > 0


# ---------------------------------------------------------------------------
# Recognition of contents (D030, D033, T025 to T028)
# ---------------------------------------------------------------------------

def base_call(call):
    """T026 Remove prefix and suffix (separated by '/') and return the base call sign."""
    parts = [p for p in call.strip().upper().split("/") if p]
    if not parts:
        return ""
    return max(parts, key=lambda p: (is_base_call(p), len(p)))


def is_base_call(part):
    """T026 Rules 1) to 4) and 3a): at least 3 characters A-Z/0-9, a digit at position 2 or 3,
    last a letter, at least one letter before the last block of digits (excludes 20M, 70CM)."""
    if not re.fullmatch(r"[A-Z0-9]{3,}", part):
        return False
    if not (part[1].isdigit() or part[2].isdigit()):
        return False
    m = re.fullmatch(r"([A-Z0-9]*?)(\d+)([A-Z]+)", part)
    return bool(m and re.search(r"[A-Z]", m.group(1)))


def call_in_text(text):
    """D033A First word in call sign format, e.g. 'HB9EVT/P' in 'Pepe HB9EVT/P'."""
    for word in (text or "").upper().split():
        if is_callsign(word):
            return word
    return ""


def is_callsign(value):
    """T026 Amateur radio call sign, optionally with prefix/suffix (e.g. HB9/DL0ZZZ, HB9ZZA/P)."""
    value = value.strip().upper()
    if not value or not re.fullmatch(r"[A-Z0-9/]+", value):
        return False
    parts = [p for p in value.split("/") if p]
    return sum(1 for p in parts if is_base_call(p)) == 1


SPELLINGS = {"b": "bei", "st": "st", "sankt": "st", "saint": "st", "s": "san", "sta": "santa"}


def normalize(text):
    """T008A Comparison key: lower case, without accents, uniform spellings (b. = bei, St. = Saint ...)."""
    text = unicodedata.normalize("NFKD", (text or "").strip()).encode("ascii", "ignore").decode().lower()
    text = re.sub(r"\bsant'\s*", "san ", text).replace("-", " ")
    words = [w[:-1] if re.fullmatch(r"[a-z]+\.", w) else w for w in text.split()]
    return " ".join(SPELLINGS.get(w, w) for w in words)


def base_key(key):
    """T008C Name key without addition: '(...)', 'bei ...' or an appended canton abbreviation."""
    key = re.sub(r"\s*\(.*?\)", "", key)
    key = re.sub(r"\s+bei\s.*$", "", key)
    parts = key.split()
    if len(parts) > 1 and parts[-1].upper() in CANTON_CODES:
        parts = parts[:-1]
    return " ".join(parts)


def column_share(rows, column, test, skip=None):
    """D033 Share of non-empty cells that pass the test."""
    values = [r.get(column, "") for r in rows if r.get(column, "").strip() and not (skip and skip(r))]
    if not values:
        return 0.0
    return sum(1 for v in values if test(v)) / len(values)


def same_call_column(rows, column):
    """D033A Every non-empty cell contains the same call sign (prefix, suffix and other words may vary)."""
    values = [r.get(column, "").strip() for r in rows if r.get(column, "").strip()]
    calls = [call_in_text(v) for v in values]
    return bool(values) and all(calls) and len({base_call(c) for c in calls}) == 1


def suggest_mapping(log, places):
    """D030 Suggest columns for call sign, location, my call/location, band, mode and submode."""
    rows = log.rows
    band_col = next((c for c in log.columns if c.upper() in ("BAND", "NOTES:BAND")), None)  # T028A
    if band_col is None:
        band_col = best_column(log, lambda v: re.fullmatch(r"\d+(\.\d+)?\s?(m|cm|mm)", v.strip().lower()) is not None)
    mode_col = next((c for c in log.columns if c.upper() == "MODE"), None)
    if mode_col is None:
        mode_col = best_column(log, lambda v: v.strip().upper() in ("SSB", "FM", "AM", "CW", "FT8", "FT4", "RTTY",
                                                                   "PH", "DIG", "DMR", "C4FM", "DSTAR", "MFSK"))
    submode_col = next((c for c in log.columns if c.upper() == "SUBMODE"), None)

    def cb_row(r):  # T025 CB call signs (band 11m) are not counted
        return band_col is not None and r.get(band_col, "").replace(" ", "").lower() == "11m"

    constant = {c for c in log.columns if len({r.get(c, "") for r in rows if r.get(c, "")}) == 1}
    call_candidates = [c for c in log.columns if c not in constant]
    partner_call = best_column(log, is_callsign, call_candidates, skip=cb_row)
    if "CALL" in log.columns and column_share(rows, "CALL", is_callsign, cb_row) >= DETECTION_SHARE:
        partner_call = "CALL"
    own = [c for c in log.columns if c.split(":")[-1].upper().startswith("MY")]  # T025 own station fields
    loc_candidates = [c for c in log.columns if c not in constant and c != partner_call and c not in own]
    partner_location = best_column(log, lambda v: places.resolve(v) is not None, loc_candidates)
    my_call = my_location = None
    if "STATION_CALLSIGN" in log.columns:  # D033A ADIF field has priority
        my_call = "STATION_CALLSIGN"
    for key in ("CALLSIGN", "STATION_CALLSIGN", "OPERATOR"):
        if my_call is None and key in log.header and call_in_text(log.header[key]):
            my_call = "%s:%s" % (TEXT["header_prefix"], key)
    if my_call is None:
        my_call = next((c for c in log.columns if c != partner_call and same_call_column(rows, c)), None)
    for key in ("ADDRESS-POSTALCODE", "ADDRESS-CITY", "MY_POSTAL_CODE", "MY_CITY"):
        if key in log.header and places.resolve(log.header[key]):
            my_location = "%s:%s" % (TEXT["header_prefix"], key)
            break
    if my_location is None:
        preferred = [c for c in own if c.upper() not in ("MY_GRIDSQUARE", "MY_LAT", "MY_LON")]
        rest = [c for c in log.columns if c in constant and c not in (partner_call, partner_location)]
        my_location = best_column(log, lambda v: places.resolve(v) is not None, preferred + rest)
    return {"partner_call": partner_call, "partner_location": partner_location, "my_call": my_call,
            "my_location": my_location, "band": band_col, "mode": mode_col, "submode": submode_col}


def best_column(log, test, candidates=None, skip=None):
    """D033 Column with the highest share of matching cells, at least 70 %."""
    best, best_share = None, 0.0
    for column in candidates if candidates is not None else log.columns:
        share = column_share(log.rows, column, test, skip)
        if share >= DETECTION_SHARE and share > best_share:
            best, best_share = column, share
    return best


# ---------------------------------------------------------------------------
# Locations (D035 to D037, T008, T038)
# ---------------------------------------------------------------------------

class Places:
    """Look-up of postal codes, locality and municipality names and cantons (LV95; D035 to D037A)."""

    def __init__(self, data):
        self.by_zip = data["by_zip"]
        self.places = data["places"]
        self.labels = data["labels"]
        self.zip_names = data["zip_names"]
        self.alt = data["alt"]
        self.cantons = data["cantons"]
        self.bases = {}
        for key in self.places:
            self.bases.setdefault(base_key(key), []).append(key)
        self.canton_names = {}
        for code, names in CANTON_NAMES.items():
            for name in names:
                self.canton_names[normalize(name)] = code

    def lookup(self, value):
        """T008C Position of a location text, or None and a list of (name, position) proposals."""
        value = (value or "").strip()
        if not value:
            return None, []
        if re.fullmatch(r"\d{4}", value):
            return self.by_zip.get(value), []
        m = re.match(r"^(\d{4})\s+(.+)$", value)  # e.g. "3714 Frutigen", the name has priority
        if m:
            return self.places.get(normalize(m.group(2))) or self.by_zip.get(m.group(1)), []
        if re.fullmatch(r"[A-Za-z]{2}", value) and value.upper() in self.cantons:
            return self.cantons[value.upper()], []
        key = normalize(value)
        words = key.split(" ", 1)
        if len(words) == 2 and words[0] in CANTON_PREFIXES and words[1] in self.canton_names:
            return self.cantons.get(self.canton_names[words[1]]), []
        if key in self.places:
            return self.places[key], []
        alt = self.alt.get(key, [])
        if len(alt) == 1:
            return alt[0][:2], []
        if key in self.canton_names:
            return self.cantons.get(self.canton_names[key]), []
        proposals = [(self.labels[k], self.places[k]) for k in self.bases.get(base_key(key), [])]
        proposals += [(a[2], a[:2]) for a in alt]
        kept = []  # locality and municipality of the same place (e.g. 'Wil SG', 'Wil (SG)') count once
        for label, pos in sorted(proposals, key=lambda p: ("(" in p[0], p[0])):
            if all(math.hypot(pos[0] - q[0], pos[1] - q[1]) >= CLUSTER_M for _, q in kept):
                kept.append((label, pos))
        return None, sorted(kept)

    def resolve(self, value):
        return self.lookup(value)[0]

    def search(self, text):
        """D038B T008D Localities matching the typed text; empty if there are 10 or more."""
        text = (text or "").strip()
        if not text:
            return []
        if text.isdigit():
            hits = ["%s %s" % (z, n) for z in sorted(self.zip_names) if z.startswith(text) for n in self.zip_names[z]]
            hits = hits if len(hits) <= SUGGESTION_LIMIT else []
            return [(h, self.resolve(h)) for h in hits]
        key = normalize(text)
        hits = [k for k in self.places if key in k]
        if len(hits) > SUGGESTION_LIMIT:
            hits = [k for k in hits if k.startswith(key)]
            if len(hits) > SUGGESTION_LIMIT:
                return []
        return sorted((self.labels[k], self.places[k]) for k in hits)


def mean_points(points, weights=None):
    weights = weights or [1.0] * len(points)
    total = sum(weights) or 1.0
    return [round(sum(p[0] * w for p, w in zip(points, weights)) / total),
            round(sum(p[1] * w for p, w in zip(points, weights)) / total)]


def build_places(plz_zip_path, names_zip_path, cantons):
    """T008 D036 Postal codes, localities and municipalities; T008B names in other languages."""
    with zipfile.ZipFile(plz_zip_path) as z:
        name = [n for n in z.namelist() if n.lower().endswith(".csv")][0]
        text = z.read(name).decode("utf-8-sig")
    zips, localities, municipalities, labels, zip_names, municipality_labels = {}, {}, {}, {}, {}, {}
    for row in csv.DictReader(io.StringIO(text), delimiter=";"):
        try:
            point = (float(row["E"]), float(row["N"]))
            share = float(row["Adressenanteil"].replace("%", "").strip() or 0)
        except (KeyError, ValueError):
            continue
        zip_code, locality, municipality = row["PLZ4"].strip(), row["Ortschaftsname"].strip(), row["Gemeindename"].strip()
        zips.setdefault(zip_code, []).append(point)
        localities.setdefault(normalize(locality), []).append(point)
        labels.setdefault(normalize(locality), locality)
        municipalities.setdefault(normalize(municipality), []).append((point, max(share, 0.001)))
        municipality_labels.setdefault(normalize(municipality), municipality)
        names = zip_names.setdefault(zip_code, [])
        if locality not in names:
            names.append(locality)
    places = {k: mean_points(v) for k, v in localities.items()}
    for key, entries in municipalities.items():  # D035A a locality has priority
        if key not in places:
            places[key] = mean_points([p for p, w in entries], [w for p, w in entries])
            labels[key] = municipality_labels[key]
    return {"by_zip": {k: mean_points(v) for k, v in zips.items()}, "places": places, "labels": labels,
            "zip_names": zip_names, "alt": build_alt_names(names_zip_path, places), "cantons": cantons}


def build_alt_names(names_zip_path, places):
    """T008B Exonyms, endonyms and parts of name pairs from swissNAMES3D; clusters within 5 km."""
    groups = {}
    with zipfile.ZipFile(names_zip_path) as z:
        member = [n for n in z.namelist() if n.endswith("_PKT.csv")][0]
        with z.open(member) as f:
            reader = csv.DictReader(io.TextIOWrapper(f, encoding="utf-8-sig"), delimiter=";")
            for row in reader:
                if row["OBJEKTART"] != "Ort" or row["NAMEN_TYP"] not in ("Exonym", "Endonym", "Namenspaar"):
                    continue
                groups.setdefault(row["NAMENGRUPPE_UUID"], []).append(row)
    points = {}
    for rows in groups.values():
        label_row = next((r for r in rows if r["NAMEN_TYP"] == "Namenspaar"), None) or \
            next((r for r in rows if r["NAMEN_TYP"] == "Endonym"), rows[0])
        for row in rows:
            names = [row["NAME"]] + (row["NAME"].split("/") if row["NAMEN_TYP"] == "Namenspaar" else [])
            for name in names:
                key = normalize(name)
                if key and key not in places:
                    points.setdefault(key, []).append((float(row["E"]), float(row["N"]), label_row["NAME"]))
    alt = {}
    for key, entries in points.items():
        clusters = []
        for e, n, label in entries:
            for c in clusters:
                if math.hypot(e - c[0][0], n - c[0][1]) < CLUSTER_M:
                    c[1].append((e, n))
                    break
            else:
                clusters.append([(e, n), [(e, n)], label])
        alt[key] = [mean_points(c[1]) + [c[2]] for c in clusters]
    return alt


# ---------------------------------------------------------------------------
# Map data from swisstopo GeoPackages (T009 to T013, T038)
# ---------------------------------------------------------------------------

ENVELOPE_SIZES = {0: 0, 1: 32, 2: 48, 3: 48, 4: 64}


def parse_gpkg_geometry(blob):
    """T012 GeoPackage blob -> list of rings/lines (lists of (x, y))."""
    envelope = ENVELOPE_SIZES[(blob[3] >> 1) & 0b111]
    parts = []
    _read_wkb(memoryview(blob)[8 + envelope:], 0, parts)
    return parts


def _read_wkb(buf, pos, parts):
    order = "<" if buf[pos] == 1 else ">"
    gtype = struct.unpack_from(order + "I", buf, pos + 1)[0]
    pos += 5
    has_z = bool(gtype & 0x80000000) or (gtype % 10000) // 1000 in (1, 3)
    has_m = bool(gtype & 0x40000000) or (gtype % 10000) // 1000 in (2, 3)
    base = (gtype & 0x0FFFFFFF) % 1000
    dims = 2 + has_z + has_m
    if base == 2:
        pos = _read_points(buf, pos, order, dims, parts)
    elif base == 3:
        count = struct.unpack_from(order + "I", buf, pos)[0]
        pos += 4
        for _ in range(count):
            pos = _read_points(buf, pos, order, dims, parts)
    elif base in (5, 6, 7):
        count = struct.unpack_from(order + "I", buf, pos)[0]
        pos += 4
        for _ in range(count):
            pos = _read_wkb(buf, pos, parts)
    else:
        raise ValueError("unsupported geometry type %d" % gtype)
    return pos


def _read_points(buf, pos, order, dims, parts):
    count = struct.unpack_from(order + "I", buf, pos)[0]
    pos += 4
    values = struct.unpack_from(order + "%dd" % (count * dims), buf, pos)
    parts.append([(values[i], values[i + 1]) for i in range(0, count * dims, dims)])
    return pos + 8 * count * dims


def simplify(points, tolerance):
    """T013 Douglas-Peucker simplification; first and last point are kept."""
    if len(points) < 3:
        return list(points)
    keep = [False] * len(points)
    keep[0] = keep[-1] = True
    stack = [(0, len(points) - 1)]
    while stack:
        first, last = stack.pop()
        ax, ay = points[first]
        bx, by = points[last]
        dx, dy = bx - ax, by - ay
        length = math.hypot(dx, dy)
        max_dist, index = -1.0, None
        for i in range(first + 1, last):
            px, py = points[i]
            dist = math.hypot(px - ax, py - ay) if length == 0 else abs(dy * px - dx * py + bx * ay - by * ax) / length
            if dist > max_dist:
                max_dist, index = dist, i
        if index is not None and max_dist > tolerance:
            keep[index] = True
            stack.append((first, index))
            stack.append((index, last))
    return [p for p, k in zip(points, keep) if k]


def simplify_shared(rings, tolerance):
    """T013 Simplify rings so that common borders are simplified only once (no gaps)."""
    keyed = [[(round(x, 2), round(y, 2)) for x, y in ring] for ring in rings]
    owners = {}
    for index, ring in enumerate(keyed):
        for p in ring[:-1] if ring[0] == ring[-1] else ring:
            owners.setdefault(p, set()).add(index)
    cache, result = {}, []
    for index, ring in enumerate(keyed):
        pts = ring[:-1] if ring[0] == ring[-1] else ring
        count = len(pts)
        nodes = [i for i in range(count)
                 if len(owners[pts[i]]) >= 3 or owners[pts[i]] != owners[pts[i - 1]] or owners[pts[i]] != owners[pts[(i + 1) % count]]]
        if not nodes:
            closed = simplify(pts + [pts[0]], tolerance)
            result.append(closed if len(closed) >= 4 else None)
            continue
        out = []
        for k, start in enumerate(nodes):
            end = nodes[(k + 1) % len(nodes)]
            arc = [pts[(start + j) % count] for j in range(((end - start) % count or count) + 1)]
            key = tuple(arc)
            reverse_key = tuple(reversed(arc))
            if key in cache:
                simple = cache[key]
            elif reverse_key in cache:
                simple = list(reversed(cache[reverse_key]))
            else:
                simple = simplify(arc, tolerance)
                cache[key] = simple
            out.extend(simple[:-1])
        out.append(out[0])
        result.append(out if len(out) >= 4 else None)
    return result  # same order as the input; None for rings that became too small


def point_in_rings(x, y, rings):
    inside = False
    for ring in rings:
        j = len(ring) - 1
        for i in range(len(ring)):
            xi, yi = ring[i]
            xj, yj = ring[j]
            if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
                inside = not inside
            j = i
    return inside


def ring_centroid(ring):
    area = cx = cy = 0.0
    for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1]):
        f = x1 * y2 - x2 * y1
        area += f
        cx += (x1 + x2) * f
        cy += (y1 + y2) * f
    if area == 0:
        return ring[0]
    return cx / (3 * area), cy / (3 * area)


def area_center(rings):
    """T038 Centre of an area: centroid of the largest ring, moved inside if necessary."""
    ring = max(rings, key=lambda r: abs(sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(r, r[1:] + r[:1]))))
    cx, cy = ring_centroid(ring)
    if point_in_rings(cx, cy, [ring]):
        return [round(cx), round(cy)]
    best = min(ring, key=lambda p: math.hypot(p[0] - cx, p[1] - cy))
    return [round(best[0]), round(best[1])]


def find_raw(pattern):
    """Newest file in data/raw matching the pattern."""
    files = sorted(glob.glob(os.path.join(RAW_DIR, pattern)))
    if not files:
        raise FileNotFoundError(os.path.join("data", "raw", pattern))
    return files[-1]


def extract_member(zip_path, suffix, folder):
    with zipfile.ZipFile(zip_path) as z:
        member = [n for n in z.namelist() if n.lower().endswith(suffix)][0]
        return z.extract(member, folder)


def prepare_mapdata():
    """T012 Prepare the map data once from the raw files in data/raw (D017)."""
    boundaries_zip = find_raw("swissboundaries3d_*_2056_*.gpkg.zip")
    smv_zip = find_raw("swiss-map-vector1000_2056.gpkg.zip")
    plz_zip = find_raw("ortschaftenverzeichnis_plz_2056.csv.zip")
    names_zip = find_raw("swissnames3d_*_2056.csv.zip")
    with tempfile.TemporaryDirectory() as tmp:
        bnd = sqlite3.connect(extract_member(boundaries_zip, ".gpkg", tmp))
        country_rings, canton_rings, cantons = [], [], {}
        for icc, blob in bnd.execute("select icc, geom from tlm_landesgebiet where icc in ('CH','LI')"):
            rings = parse_gpkg_geometry(blob)
            country_rings += rings
            if icc == "LI":
                cantons["FL"] = area_center(rings)
        for number, blob in bnd.execute("select kantonsnummer, geom from tlm_kantonsgebiet"):
            rings = parse_gpkg_geometry(blob)
            canton_rings += rings
            cantons[CANTONS[number]] = area_center(rings)  # D037 T038
        bnd.close()
        shared = simplify_shared(country_rings + canton_rings, TOLERANCE_M)
        clip = [simplify(r, 200) for r in country_rings]
        smv = sqlite3.connect(extract_member(smv_zip, ".gpkg", tmp))
        lakes = []
        for (blob,) in smv.execute("select SHAPE from T22_DKM1M_GEWAESSER_PLY"):
            rings = parse_gpkg_geometry(blob)
            step = max(1, len(rings[0]) // 50)
            if any(point_in_rings(x, y, clip) for x, y in rings[0][::step]):  # D040 whole lake
                lakes += [simplify(r, TOLERANCE_M) for r in rings]
        rivers = []
        marks = ",".join("?" * len(RIVERS))
        for (blob,) in smv.execute("select SHAPE from T26_DKM1M_GEWAESSER_LIN where NAME_LANG in (%s)" % marks, RIVERS):
            for line in parse_gpkg_geometry(blob):
                segment = []
                for x, y in line:
                    if point_in_rings(x, y, clip):
                        segment.append((x, y))
                    elif segment:
                        rivers.append(segment)
                        segment = []
                rivers.append(segment)
        smv.close()
    rnd = lambda parts, minimum: [[[round(x), round(y)] for x, y in p] for p in parts if p and len(p) >= minimum]
    data = {
        "format": MAPDATA_FORMAT,
        "sources": [os.path.basename(p) for p in (boundaries_zip, smv_zip, plz_zip, names_zip)],
        "outline": rnd(shared[:len(country_rings)], 4),
        "borders": rnd(shared[len(country_rings):], 4),
        "lakes": rnd(lakes, 4),
        "rivers": rnd([simplify(r, TOLERANCE_M) for r in rivers], 2),
        "places": build_places(plz_zip, names_zip, cantons),
    }
    with open(os.path.join(app_dir(), "mapdata.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
    return data


def load_mapdata():
    """T012 Use the prepared map data; prepare it if missing or outdated."""
    path = os.path.join(app_dir(), "mapdata.json")
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        if data.get("format") == MAPDATA_FORMAT:
            return data
    except (OSError, ValueError):
        pass
    return prepare_mapdata()


def download_latest(confirm_replace):
    """D017 Download the latest swisstopo data into data/raw (T039)."""
    for collection, pattern in DOWNLOADS:
        with urllib.request.urlopen(STAC_URL.format(collection), timeout=60) as response:
            items = json.load(response)["features"]
        hrefs = [a["href"] for item in items for a in item["assets"].values() if re.search(pattern, a["href"])]
        if not hrefs:
            raise ValueError("no download found for " + collection)
        href = sorted(hrefs)[-1]
        target = os.path.join(RAW_DIR, href.rsplit("/", 1)[-1])
        if os.path.exists(target) and not confirm_replace(os.path.basename(target)):
            continue  # B13 never replace a file without asking
        tmp_target = target + ".part"
        with urllib.request.urlopen(href, timeout=300) as response, open(tmp_target, "wb") as f:
            while True:
                chunk = response.read(1 << 20)
                if not chunk:
                    break
                f.write(chunk)
        os.replace(tmp_target, target)


# ---------------------------------------------------------------------------
# Stations for the map (D035 to D038, D042 to D046, D051, D052)
# ---------------------------------------------------------------------------

def mapping_value(log, row, choice):
    """Value of a mapping choice for one row: column or header field."""
    if not choice:
        return ""
    prefix = TEXT["header_prefix"] + ":"
    if choice.startswith(prefix):
        return log.header.get(choice[len(prefix):], "")
    return row.get(choice, "")


def mode_key(row, mapping):
    """D051A Filter value: mode, or 'mode\\submode' if a submode is given."""
    mode = row.get(mapping.get("mode") or "", "").strip()
    submode = row.get(mapping.get("submode") or "", "").strip()
    return "%s\\%s" % (mode, submode) if submode else mode


def collect_stations(log, mapping, places, bands=None, modes=None, fixed=None, overrides=None):
    """D035 to D038C, D042A, D046, D051 Group contacts per station and own location.

    fixed: directly entered 'my_call' / 'my_location' (D029B), overrides: positions chosen by the
    user for location texts (D038A). Returns a dict with stations, my locations, unresolved call
    signs and the problems to clarify: {(kind, text): {"calls": [...], "proposals": [...]}}.
    """
    fixed, overrides = fixed or {}, overrides or {}
    stations, mine, unresolved, problems = OrderedDict(), OrderedDict(), [], OrderedDict()

    def locate(kind, text, call):
        if (kind, text) in overrides:
            return overrides[(kind, text)]
        where, proposals = places.lookup(text)
        if where is None:
            problem = problems.setdefault((kind, text), {"calls": [], "proposals": proposals})
            if call not in problem["calls"]:
                problem["calls"].append(call)
        return where

    for row in log.rows:
        band = row.get(mapping.get("band") or "", "").strip()
        key_mode = mode_key(row, mapping)
        if bands is not None and mapping.get("band") and band not in bands:
            continue
        if modes is not None and mapping.get("mode") and key_mode not in modes:
            continue
        call = row.get(mapping["partner_call"], "").strip().upper()
        if not call:
            continue
        my_text = fixed.get("my_call") or mapping_value(log, row, mapping.get("my_call"))
        my_call = (call_in_text(my_text) or my_text.strip().upper() or "?")
        my_loc = fixed.get("my_location") or mapping_value(log, row, mapping.get("my_location"))
        my_pos = locate("my", my_loc.strip(), my_call)
        where = locate("partner", row.get(mapping["partner_location"], "").strip(), call)
        if where is None or my_pos is None:  # D038 also without own location
            if call not in unresolved:
                unresolved.append(call)
            continue
        calls = mine.setdefault(tuple(my_pos), [])  # D042A, D043
        if my_call not in calls:
            calls.append(my_call)
        key = (call, tuple(where), tuple(my_pos))  # D046 one line per station and own location
        station = stations.setdefault(key, {"call": call, "pos": where, "my_pos": my_pos, "bands": [], "modes": []})
        label_mode = row.get(mapping.get("submode") or "", "").strip() or \
            row.get(mapping.get("mode") or "", "").strip()  # D052 submode instead of mode
        if band and band not in station["bands"]:
            station["bands"].append(band)
        if label_mode and label_mode not in station["modes"]:
            station["modes"].append(label_mode)
    return {"stations": list(stations.values()), "mine": [{"pos": list(p), "calls": c} for p, c in mine.items()],
            "unresolved": unresolved, "problems": problems}


def station_label(station, show_band, show_mode):
    """D052 Call sign with bands, then modes in brackets, e.g. HB9ZZA (2m, 70cm, FM)."""
    extra = (station["bands"] if show_band else []) + (station["modes"] if show_mode else [])
    return "%s (%s)" % (station["call"], ", ".join(extra)) if extra else station["call"]


# ---------------------------------------------------------------------------
# Drawing (D039 to D048, T030 to T034)
# ---------------------------------------------------------------------------

def flag_marker():
    """D044 Marker 'flag': pole with a small pennant."""
    from matplotlib.path import Path
    verts = [(0, 0), (0, 1.0), (0.7, 0.8), (0, 0.6)]
    codes = [Path.MOVETO, Path.LINETO, Path.LINETO, Path.LINETO]
    return Path(verts, codes)


# D041A label position: offset in metres and alignment of the text
LABEL_OFFSETS = {"right": (1200, 0, "left", "center"), "left": (-1200, 0, "right", "center"),
                 "above": (0, 1200, "center", "bottom"), "below": (0, -1200, "center", "top")}


def compound_path(rings):
    """One path from several rings, so that holes (enclaves, islands) stay empty."""
    from matplotlib.path import Path
    verts, codes = [], []
    for ring in rings:
        verts.extend(ring)
        codes.extend([Path.MOVETO] + [Path.LINETO] * (len(ring) - 2) + [Path.CLOSEPOLY])
    return Path(verts, codes)


def draw_map(fig, mapdata, mine, stations, unresolved, options):
    """D039 to D048 Draw the map into a matplotlib figure."""
    from matplotlib.collections import LineCollection
    from matplotlib.patches import PathPatch
    from matplotlib.path import Path

    fig.clear()
    ax = fig.add_axes([0.01, 0.07, 0.98, 0.92])
    ax.set_aspect("equal")
    ax.axis("off")
    ax.add_patch(PathPatch(compound_path(mapdata["outline"]), facecolor="#f4f1e8", edgecolor="none", zorder=1))
    ax.add_collection(LineCollection(mapdata["borders"], colors="#a0a0a0", linewidths=0.6, zorder=2))
    ax.add_patch(PathPatch(compound_path(mapdata["lakes"]), facecolor="#a9d3f0", edgecolor="#5a9bd0", linewidth=0.4, zorder=3))
    ax.add_collection(LineCollection(mapdata["rivers"], colors="#5a9bd0", linewidths=1.0, zorder=3))
    ax.add_collection(LineCollection(mapdata["outline"], colors="#333333", linewidths=1.1, zorder=4))
    xs = [p[0] for ring in mapdata["outline"] for p in ring]
    ys = [p[1] for ring in mapdata["outline"] for p in ring]
    ax.set_xlim(min(xs) - 3000, max(xs) + 3000)
    ax.set_ylim(min(ys) - 3000, max(ys) + 3000)
    for name, e, n, where in CITIES:  # D039 labelled places, D041A label position
        dx, dy, ha, va = LABEL_OFFSETS[where]
        ax.plot(e, n, marker="o", markersize=2, color="#777777", zorder=5)
        ax.text(e + dx, n + dy, name, fontsize=6, color="#777777", ha=ha, va=va, zorder=5)
    # D045 connection lines, one per station (D046), straight or slightly curved (T034)
    for station in stations:
        (x0, y0), (x1, y1) = station["my_pos"], station["pos"]
        if options["line"] == "curved":
            dx, dy = x1 - x0, y1 - y0
            cx, cy = (x0 + x1) / 2 - dy * 0.1, (y0 + y1) / 2 + dx * 0.1
            path = Path([(x0, y0), (cx, cy), (x1, y1)], [Path.MOVETO, Path.CURVE3, Path.CURVE3])
        else:
            path = Path([(x0, y0), (x1, y1)], [Path.MOVETO, Path.LINETO])
        ax.add_patch(PathPatch(path, fill=False, edgecolor="#c0392b", linewidth=1.4, alpha=0.85, zorder=6))
    # D043 several stations at the same location: call signs one below the other
    by_place = OrderedDict()
    for station in stations:
        group = by_place.setdefault(tuple(station["pos"]), OrderedDict())
        merged = group.setdefault(station["call"], {"call": station["call"], "bands": [], "modes": []})
        for key in ("bands", "modes"):  # one label per call sign, also if worked from two own locations
            merged[key] += [v for v in station[key] if v not in merged[key]]
    marker_style = {"flag": dict(marker=flag_marker(), markersize=14, markerfacecolor="#c0392b", markeredgecolor="#c0392b"),
                    "dot": dict(marker="o", markersize=6, markerfacecolor="#c0392b", markeredgecolor="white"),
                    "circle": dict(marker="o", markersize=8, markerfacecolor="none", markeredgecolor="#c0392b", markeredgewidth=1.8),
                    "cross": dict(marker="x", markersize=8, markeredgecolor="#c0392b", markeredgewidth=2)}[options["marker"]]
    for (e, n), group in by_place.items():  # D042, D044
        ax.plot(e, n, linestyle="none", zorder=7, **marker_style)
        label = "\n".join(station_label(s, options["show_band"], options["show_mode"]) for s in group.values())
        ax.text(e + 2500, n, label, fontsize=8, fontweight="bold", va="center", zorder=8,
                bbox=dict(boxstyle="round,pad=0.15", facecolor="white", edgecolor="none", alpha=0.7))
    my_style = dict(marker_style, markerfacecolor="#1f4e9c",
                    markeredgecolor="#1f4e9c" if options["marker"] != "dot" else "white")
    for place in mine:  # D042, D042A, D043 own locations with own call signs
        (e, n), calls = place["pos"], place["calls"]
        label = "%s (%s)" % (calls[0], TEXT["my_suffix"]) if len(calls) == 1 else \
            "\n".join(calls + ["(%s)" % TEXT["my_suffix"]])
        ax.plot(e, n, linestyle="none", zorder=9, **my_style)
        ax.text(e + 2500, n, label, fontsize=9, fontweight="bold", color="#1f4e9c", va="center", zorder=10,
                bbox=dict(boxstyle="round,pad=0.15", facecolor="white", edgecolor="none", alpha=0.7))
    if unresolved:  # D038 call signs without location in one line at the bottom
        fig.text(0.01, 0.045, TEXT["unresolved_line"] + ", ".join(unresolved), fontsize=7, color="#a33")
    # D047, D048 source and program information
    fig.text(0.01, 0.015, TEXT["footer"].format(PROGRAM_NAME, VERSION, AUTHOR, SOURCE_URL), fontsize=7, color="#444")
    fig.text(0.99, 0.015, TEXT["source"], fontsize=7, color="#444", ha="right")


# ---------------------------------------------------------------------------
# User interface (D014, D020, D027 to D034, D049 to D052)
# ---------------------------------------------------------------------------

class App:
    """Main window with start screen, column mapping and map (D020, D023A)."""

    def __init__(self, root):
        import tkinter as tk
        from tkinter import ttk
        self.tk, self.ttk = tk, ttk
        self.root = root
        self.settings = load_settings()
        self.log = None
        self.page = 0
        self.mapdata = None
        self.places = None
        self.overrides = {}
        root.title("%s %s" % (TEXT["title"], VERSION))
        root.geometry("1200x800")
        style = ttk.Style(root)
        style.configure("Big.TButton", font=("TkDefaultFont", 18), padding=(30, 18))
        self.toolbar = ttk.Frame(root, padding=4)  # shown after the start screen
        ttk.Button(self.toolbar, text=TEXT["open_log"], command=self.open_log).pack(side="left")
        ttk.Button(self.toolbar, text=TEXT["update_data"], command=self.update_data).pack(side="left", padx=6)
        self.status = tk.StringVar(value=TEXT["status_ready"])
        bar = ttk.Frame(root, relief="sunken", padding=(4, 1))
        bar.pack(side="bottom", fill="x")
        ttk.Label(bar, textvariable=self.status).pack(side="left")
        ttk.Label(bar, text=TEXT["version_label"].format(PROGRAM_NAME, VERSION)).pack(side="right")  # D012
        self.body = ttk.Frame(root)
        self.body.pack(fill="both", expand=True)
        self.show_start()
        root.after(100, self.ensure_mapdata)

    def clear_body(self, with_toolbar=True):
        for child in self.body.winfo_children():
            child.destroy()
        if with_toolbar and not self.toolbar.winfo_ismapped():
            self.toolbar.pack(fill="x", before=self.body)

    def show_start(self):
        """D023A Start screen with welcome text, links and two large buttons."""
        ttk = self.ttk
        self.clear_body(with_toolbar=False)
        frame = ttk.Frame(self.body)
        frame.place(relx=0.5, rely=0.45, anchor="center")
        ttk.Label(frame, text=TEXT["welcome"], font=("TkDefaultFont", 28, "bold")).pack(pady=(0, 6))
        self.link(frame, SOURCE_URL, 14).pack()
        ttk.Label(frame, text=TEXT["welcome_text"], justify="center", font=("TkDefaultFont", 15)).pack(pady=24)
        buttons = ttk.Frame(frame)
        buttons.pack()
        ttk.Button(buttons, text=TEXT["open_log"], style="Big.TButton", command=self.open_log).pack(side="left", padx=12)
        ttk.Button(buttons, text=TEXT["update_data"], style="Big.TButton", command=self.update_data).pack(side="left", padx=12)
        ttk.Label(frame, text=TEXT["coffee_text"], justify="center", font=("TkDefaultFont", 15)).pack(pady=(32, 4))
        self.link(frame, COFFEE_URL, 15).pack()

    def link(self, parent, url, size):
        """D023A Clickable link that opens the webpage in the default browser."""
        import webbrowser
        label = self.ttk.Label(parent, text=url, foreground="#1f4e9c", cursor="hand2",
                               font=("TkDefaultFont", size, "underline"))
        label.bind("<Button-1>", lambda event: webbrowser.open(url))
        return label

    # D017 map data ---------------------------------------------------------
    def ensure_mapdata(self):
        if self.mapdata is not None:
            return True
        self.status.set(TEXT["preparing"])
        self.root.update_idletasks()
        try:
            self.mapdata = load_mapdata()
        except Exception as error:  # D026-like message for missing raw data
            self.messagebox().showerror(TEXT["title"], TEXT["err_mapdata"].format(error))
            self.status.set(TEXT["status_ready"])
            return False
        self.places = Places(self.mapdata["places"])
        self.status.set(TEXT["status_ready"])
        return True

    def update_data(self):
        """D017 Button 'Update data'."""
        mb = self.messagebox()
        if not mb.askyesno(TEXT["title"], TEXT["update_confirm"]):
            return
        self.status.set(TEXT["preparing"])
        self.root.update_idletasks()
        try:
            download_latest(lambda name: mb.askyesno(TEXT["title"], TEXT["update_replace"].format(name)))
            self.mapdata = prepare_mapdata()
            self.places = Places(self.mapdata["places"])
            mb.showinfo(TEXT["title"], TEXT["update_done"])
        except Exception as error:
            mb.showerror(TEXT["title"], TEXT["update_failed"].format(error))
        self.status.set(TEXT["status_ready"])

    def messagebox(self):
        from tkinter import messagebox
        return messagebox

    # D023 to D026 reading --------------------------------------------------
    def open_log(self):
        from tkinter import filedialog
        if not self.ensure_mapdata():
            return
        path = filedialog.askopenfilename(
            initialdir=self.settings.get("last_dir") or None,
            filetypes=[("Log files", "*.adi *.adif *.log *.cbr *.txt *.csv"), ("All files", "*.*")])
        if not path:
            return
        try:
            self.log = read_log(path)
        except Exception as error:  # D026
            self.messagebox().showerror(TEXT["title"], TEXT["err_read"].format(error))
            return
        self.settings["last_dir"] = os.path.dirname(path)
        self.page = 0
        self.status.set(TEXT["status_loaded"].format(os.path.basename(path), len(self.log.rows)))
        self.show_mapping()

    # D027 to D034 column mapping -------------------------------------------
    def show_mapping(self):
        tk, ttk = self.tk, self.ttk
        self.clear_body()
        frame = ttk.Frame(self.body, padding=6)
        frame.pack(fill="both", expand=True)
        table_frame = ttk.Frame(frame)
        table_frame.pack(fill="x")
        columns = self.log.columns
        ids = ["c%d" % i for i in range(len(columns))]  # Tk column ids must not contain spaces
        self.tree = ttk.Treeview(table_frame, columns=ids, show="headings", height=PAGE_SIZE)
        for i, c in zip(ids, columns):  # D027 column headings
            self.tree.heading(i, text=c)
            self.tree.column(i, width=110, stretch=False)
        xscroll = ttk.Scrollbar(table_frame, orient="horizontal", command=self.tree.xview)  # D031
        self.tree.configure(xscrollcommand=xscroll.set)
        self.tree.pack(fill="x")
        xscroll.pack(fill="x")
        nav = ttk.Frame(frame)
        nav.pack(fill="x", pady=4)
        self.prev_button = ttk.Button(nav, text=TEXT["prev"], command=lambda: self.turn_page(-1))
        self.next_button = ttk.Button(nav, text=TEXT["next"], command=lambda: self.turn_page(1))
        self.prev_button.pack(side="left")
        self.next_button.pack(side="left", padx=6)
        header = ", ".join("%s: %s" % (k, v) for k, v in self.log.header.items() if v)  # D028
        ttk.Label(frame, text=(TEXT["header_info"] + header) if header else TEXT["no_header_info"],
                  wraplength=1100).pack(anchor="w", pady=4)
        self.fill_page()
        # D029, D029A choices, D030 suggestions
        suggestion = suggest_mapping(self.log, self.places)
        stored = self.settings.get("mapping", {})
        header_choices = ["%s:%s" % (TEXT["header_prefix"], k) for k in self.log.header]
        grid = ttk.Frame(frame)
        grid.pack(anchor="w", pady=6)
        self.choice = {}
        rows = [("partner_call", columns), ("partner_location", columns),
                ("my_call", [TEXT["manual"]] + header_choices + columns),
                ("my_location", [TEXT["manual"]] + header_choices + columns),
                ("band", [TEXT["none"]] + columns), ("mode", [TEXT["none"]] + columns),
                ("submode", [TEXT["none"]] + columns)]
        self.manual = {}
        for r, (key, values) in enumerate(rows):
            ttk.Label(grid, text=TEXT[key]).grid(row=r, column=0, sticky="w", padx=4, pady=2)
            var = tk.StringVar()
            default = suggestion.get(key) or (stored.get(key) if stored.get(key) in values else None)
            var.set(default or values[0])
            box = ttk.Combobox(grid, textvariable=var, values=values, state="readonly", width=40)
            box.grid(row=r, column=1, sticky="w", padx=4, pady=2)
            self.choice[key] = var
            if key in ("my_call", "my_location"):  # D029B direct entry for all contacts
                entry = tk.StringVar(value=self.settings.get(key, ""))
                ttk.Entry(grid, textvariable=entry, width=24).grid(row=r, column=2, padx=4)
                self.manual[key] = entry
        ttk.Button(frame, text=TEXT["confirm"], command=self.confirm_mapping).pack(anchor="w", pady=8)  # D034

    def fill_page(self):
        """D027 D032 Show 5 radio contacts; disable buttons at the start and end of the log."""
        self.tree.delete(*self.tree.get_children())
        start = self.page * PAGE_SIZE
        for row in self.log.rows[start:start + PAGE_SIZE]:
            self.tree.insert("", "end", values=[row.get(c, "") for c in self.log.columns])
        self.prev_button.state(["disabled"] if self.page == 0 else ["!disabled"])
        last = start + PAGE_SIZE >= len(self.log.rows)
        self.next_button.state(["disabled"] if last else ["!disabled"])

    def turn_page(self, step):
        self.page = max(0, self.page + step)
        self.fill_page()

    def current_mapping(self):
        none = (TEXT["none"], TEXT["manual"])
        return {k: (v.get() if v.get() not in none else None) for k, v in self.choice.items()}

    def confirm_mapping(self):
        """D034 Confirm the mapping; D038A clarify unclear locations; then draw the map."""
        mapping = self.current_mapping()
        if not mapping["partner_call"] or not mapping["partner_location"]:
            self.messagebox().showerror(TEXT["title"], TEXT["err_mapping"])
            return
        self.fixed = {k: self.manual[k].get().strip() for k in ("my_call", "my_location")}
        if not self.fixed["my_location"] and not mapping["my_location"]:
            self.messagebox().showerror(TEXT["title"], TEXT["err_my_location"])
            return
        self.settings["mapping"] = mapping
        self.settings.update(self.fixed)
        save_settings(self.settings)
        self.mapping = mapping
        self.overrides = {}
        result = collect_stations(self.log, mapping, self.places, fixed=self.fixed)
        if result["problems"]:
            calls = len(result["unresolved"])
            if self.messagebox().askyesno(TEXT["clarify_title"], TEXT["clarify_ask"].format(calls)):
                self.overrides = ClarifyDialog(self, result["problems"]).result
            else:  # D038 list of the contacts without location
                self.messagebox().showwarning(TEXT["unresolved_title"], TEXT["unresolved_msg"].format(
                    calls, "\n".join(result["unresolved"])))
        self.show_map()

    # D039 to D052 map ------------------------------------------------------
    def show_map(self):
        tk, ttk = self.tk, self.ttk
        from matplotlib.figure import Figure
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        self.clear_body()
        side = ttk.Frame(self.body, padding=6)
        side.pack(side="left", fill="y")
        self.marker_var = tk.StringVar(value=TEXT["markers"][self.settings["marker"]])
        self.line_var = tk.StringVar(value=TEXT["lines"][self.settings["line"]])
        self.band_var = tk.BooleanVar(value=self.settings["show_band"])
        self.mode_var = tk.BooleanVar(value=self.settings["show_mode"])
        ttk.Label(side, text=TEXT["marker"]).pack(anchor="w")
        ttk.Combobox(side, textvariable=self.marker_var, values=list(TEXT["markers"].values()),
                     state="readonly", width=18).pack(anchor="w")  # D044
        ttk.Label(side, text=TEXT["line"]).pack(anchor="w", pady=(6, 0))
        ttk.Combobox(side, textvariable=self.line_var, values=list(TEXT["lines"].values()),
                     state="readonly", width=18).pack(anchor="w")  # D045
        ttk.Checkbutton(side, text=TEXT["show_band"], variable=self.band_var).pack(anchor="w", pady=(6, 0))  # D052
        ttk.Checkbutton(side, text=TEXT["show_mode"], variable=self.mode_var).pack(anchor="w")
        self.filter_lists = {}
        band_col = self.mapping.get("band")
        filters = (("band", TEXT["filter_band"], lambda r: r.get(band_col or "", "").strip()),
                   ("mode", TEXT["filter_mode"], lambda r: mode_key(r, self.mapping)))  # D051, D051A
        for key, title, value_of in filters:
            values = sorted({value_of(r) for r in self.log.rows if self.mapping.get(key) and value_of(r)})
            if not values:
                continue
            ttk.Label(side, text=title).pack(anchor="w", pady=(6, 0))
            box = tk.Listbox(side, selectmode="multiple", height=min(8, len(values)), exportselection=False)
            for v in values:
                box.insert("end", v)
            box.select_set(0, "end")
            box.pack(anchor="w", fill="x")
            self.filter_lists[key] = (box, values)
        ttk.Button(side, text=TEXT["apply"], command=self.redraw).pack(anchor="w", fill="x", pady=(10, 2))
        ttk.Button(side, text=TEXT["fullscreen"], command=self.fullscreen).pack(anchor="w", fill="x", pady=2)  # D049
        ttk.Button(side, text=TEXT["export_png"], command=self.export_png).pack(anchor="w", fill="x", pady=2)  # D050
        ttk.Button(side, text=TEXT["back"], command=self.show_mapping).pack(anchor="w", fill="x", pady=(10, 2))
        self.figure = Figure(figsize=(10, 7), dpi=100)
        self.canvas = FigureCanvasTkAgg(self.figure, master=self.body)
        self.canvas.get_tk_widget().pack(side="left", fill="both", expand=True)
        self.redraw()

    def options(self):
        reverse = lambda table, label: next(k for k, v in table.items() if v == label)
        return {"marker": reverse(TEXT["markers"], self.marker_var.get()), "line": reverse(TEXT["lines"], self.line_var.get()),
                "show_band": self.band_var.get(), "show_mode": self.mode_var.get()}

    def selected(self, key):
        if key not in self.filter_lists:
            return None
        box, values = self.filter_lists[key]
        return {values[i] for i in box.curselection()}

    def draw_into(self, figure):
        result = collect_stations(self.log, self.mapping, self.places, self.selected("band"), self.selected("mode"),
                                  self.fixed, self.overrides)
        draw_map(figure, self.mapdata, result["mine"], result["stations"], result["unresolved"], self.options())
        return result

    def redraw(self):
        options = self.options()
        self.settings.update(options)
        save_settings(self.settings)
        result = self.draw_into(self.figure)
        self.canvas.draw()
        if result["unresolved"]:  # D038C still unclear call signs in the status line
            self.status.set(TEXT["status_unclear"].format(len(result["stations"]), ", ".join(result["unresolved"])))
        else:
            self.status.set(TEXT["status_map"].format(len(result["stations"]), 0))

    def fullscreen(self):
        """D049, D049A Show the map in screen size; ESC returns."""
        from matplotlib.figure import Figure
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        window = self.tk.Toplevel(self.root)
        window.title(TEXT["title"])
        try:
            window.state("zoomed")
        except self.tk.TclError:
            window.attributes("-zoomed", True)
        figure = Figure(figsize=(16, 10), dpi=100)
        canvas = FigureCanvasTkAgg(figure, master=window)
        canvas.get_tk_widget().pack(fill="both", expand=True)
        self.draw_into(figure)
        canvas.draw()
        self.tk.Label(window, text=TEXT["fullscreen_hint"], bg="white", fg="#444",
                      font=("TkDefaultFont", 11)).place(x=10, y=10)
        window.bind("<Escape>", lambda event: window.destroy())
        window.focus_set()
        return window

    def export_png(self):
        """D050 Export the map shown as PNG file."""
        from tkinter import filedialog
        path = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG", "*.png")],
                                            initialdir=self.settings.get("last_dir") or None)
        if not path:
            return
        self.figure.savefig(path, dpi=200)
        self.status.set(TEXT["png_saved"].format(path))


class ClarifyDialog:
    """D038A, D038B Table of all location texts without unique position; result: {(kind, text): position}."""

    def __init__(self, app, problems, wait=True):
        tk, ttk = app.tk, app.ttk
        self.app, self.problems, self.result, self.rows = app, problems, {}, []
        self.window = window = tk.Toplevel(app.root)
        window.title(TEXT["clarify_title"])
        window.geometry("900x500")
        window.transient(app.root)
        ttk.Label(window, text=TEXT["clarify_info"], padding=6).pack(anchor="w")
        outer = ttk.Frame(window)
        outer.pack(fill="both", expand=True)
        canvas = tk.Canvas(outer, highlightthickness=0)
        scroll = ttk.Scrollbar(outer, orient="vertical", command=canvas.yview)
        table = ttk.Frame(canvas, padding=6)
        table.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=table, anchor="nw")
        canvas.configure(yscrollcommand=scroll.set)
        canvas.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        for c, title in enumerate((TEXT["clarify_text"], TEXT["clarify_calls"], TEXT["clarify_choice"])):
            ttk.Label(table, text=title, font=("TkDefaultFont", 10, "bold")).grid(row=0, column=c, sticky="w", padx=4)
        for r, ((kind, text), problem) in enumerate(problems.items(), start=1):
            calls = ", ".join(problem["calls"])
            if kind == "my":
                calls += " (%s)" % TEXT["my_suffix"]
            ttk.Label(table, text=text or TEXT["clarify_empty"]).grid(row=r, column=0, sticky="nw", padx=4, pady=3)
            ttk.Label(table, text=calls, wraplength=260).grid(row=r, column=1, sticky="nw", padx=4, pady=3)
            self.rows.append(self.make_choice(table, r, (kind, text), problem["proposals"]))
        buttons = ttk.Frame(window, padding=6)
        buttons.pack(fill="x")
        ttk.Button(buttons, text=TEXT["clarify_ok"], command=self.ok).pack(side="right")
        ttk.Button(buttons, text=TEXT["clarify_cancel"], command=window.destroy).pack(side="right", padx=6)
        if wait:
            window.grab_set()
            app.root.wait_window(window)

    def make_choice(self, table, r, key, proposals):
        tk, ttk = self.app.tk, self.app.ttk
        cell = ttk.Frame(table)
        cell.grid(row=r, column=2, sticky="nw", padx=4, pady=3)
        var = tk.StringVar()
        row = {"key": key, "var": var, "choices": {}}
        if proposals:  # several possible locations: selection menu
            row["choices"] = OrderedDict(proposals)
            ttk.Combobox(cell, textvariable=var, values=[TEXT["none"]] + list(row["choices"]),
                         state="readonly", width=40).pack(anchor="w")
            var.set(TEXT["none"])
            return row
        entry = ttk.Entry(cell, textvariable=var, width=30)  # unknown: empty input field
        entry.pack(side="left", anchor="n")
        box = tk.Listbox(cell, height=SUGGESTION_LIMIT, width=40, exportselection=False)
        row["box"] = box

        def update(*_):
            hits = self.app.places.search(var.get())
            row["choices"] = OrderedDict(hits)
            box.delete(0, "end")
            for label, _ in hits:
                box.insert("end", label)
            if hits:
                box.configure(height=len(hits))
                box.pack(side="left", padx=6)
            else:
                box.pack_forget()

        def pick(_):
            if box.curselection():
                var.set(box.get(box.curselection()[0]))

        var.trace_add("write", update)
        box.bind("<<ListboxSelect>>", pick)
        return row

    def ok(self):
        for row in self.rows:
            text = row["var"].get().strip()
            pos = row["choices"].get(text) or (self.app.places.resolve(text) if text != TEXT["none"] else None)
            if pos:
                self.result[row["key"]] = pos
        self.window.destroy()


def main():
    import tkinter as tk
    root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
