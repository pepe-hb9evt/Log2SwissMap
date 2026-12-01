"""Tests of the program logic without user interface (P10).

Run from the project folder: python -m unittest discover tests
The map data tests need the raw files in data/raw and take a few seconds.
"""
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import log2swissmap as app  # noqa: E402

REF = os.path.join(HERE, "reference")


def places():
    """Prepared places, cached for all tests."""
    if not hasattr(places, "cache"):
        os.environ.setdefault("XDG_CONFIG_HOME", tempfile.mkdtemp())
        os.environ.setdefault("APPDATA", os.environ["XDG_CONFIG_HOME"])
        data = app.load_mapdata()
        places.cache = (data, app.Places(data["places"]))
    return places.cache


class CallsignTest(unittest.TestCase):
    def test_valid(self):  # T026
        for call in ("HB9ZZA", "HB3ZZC", "HB9/DL0ZZD", "HB9ZZA/P", "W1AW", "3B8ZZ", "HB0ZZE"):
            self.assertTrue(app.is_callsign(call), call)

    def test_invalid(self):
        for call in ("HB9", "1234", "Bravo7", "SSB", "HB9ZZ1", "", "59"):
            self.assertFalse(app.is_callsign(call), call)

    def test_rule_3a(self):  # T026 3a): letter before the last block of digits
        for call in ("A99EVT", "9A9EVT", "AA9999E", "HB9EVT", "2E0ZZA"):
            self.assertTrue(app.is_callsign(call), call)
        for band in ("20M", "40m", "160M", "70CM"):
            self.assertFalse(app.is_callsign(band), band)

    def test_call_in_text(self):  # D033A
        self.assertEqual(app.call_in_text("Pepe HB9ZZZ/P"), "HB9ZZZ/P")
        self.assertEqual(app.call_in_text("20m SSB"), "")

    def test_base_call(self):
        self.assertEqual(app.base_call("HB9/DL0ZZD"), "DL0ZZD")
        self.assertEqual(app.base_call("HB9ZZA/P"), "HB9ZZA")


class ReadTest(unittest.TestCase):
    def test_adif_notes(self):  # D025, T021, T029
        log = app.read_log(os.path.join(REF, "sample.adi"))
        self.assertEqual(log.fmt, "ADIF")
        self.assertEqual(len(log.rows), 8)
        self.assertIn("NOTES:HisPLZ", log.columns)
        self.assertEqual(log.rows[0]["NOTES:HisPLZ"], "8050")
        self.assertEqual(log.header["PROGRAMID"], "SEC-HTML-Logger")

    def test_csv_without_header(self):  # D027, T024
        log = app.read_log(os.path.join(REF, "sample.CSV"))
        self.assertEqual(log.fmt, "CSV")
        self.assertEqual(log.columns[:3], ["A", "B", "C"])
        self.assertEqual(log.rows[0]["G"], "HB9ZZA")

    def test_csv_with_header(self):
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8") as f:
            f.write("Call,Locality,Band\nHB9ZZA,Frutigen,2m\nHB9ZZB,Olten,70cm\n")
        try:
            log = app.read_log(f.name)
        finally:
            os.unlink(f.name)
        self.assertEqual(log.columns, ["Call", "Locality", "Band"])
        self.assertEqual(len(log.rows), 2)

    def test_cabrillo(self):  # D027, D028, T022
        log = app.read_log(os.path.join(REF, "sample.cbr"))
        self.assertEqual(log.fmt, "Cabrillo")
        self.assertEqual(log.columns[0], "1")
        self.assertEqual(log.header["CALLSIGN"], "HB9ZZZ")
        self.assertEqual(log.rows[0]["8"], "HB9ZZA")

    def test_unreadable(self):  # D026
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False) as f:
            f.write("")
        try:
            with self.assertRaises(ValueError):
                app.read_log(f.name)
        finally:
            os.unlink(f.name)

    def test_column_letters(self):
        self.assertEqual([app.column_letters(i) for i in (0, 25, 26, 27)], ["A", "Z", "AA", "AB"])


class PlacesTest(unittest.TestCase):
    def test_normalize(self):  # D035B, T008A
        same = [("Matten b. Interlaken", "Matten bei Interlaken"), ("St. Gallen", "Sankt Gallen"),
                ("Saint-Imier", "St-Imier"), ("S. Antonino", "Sant'Antonino"), ("Sta. Maria", "Santa Maria"),
                ("Genève", "geneve")]
        for a, b in same:
            self.assertEqual(app.normalize(a), app.normalize(b), (a, b))

    def test_municipality_and_spelling(self):  # D035A, D035B
        _, p = places()
        self.assertEqual(p.resolve("Matten bei Interlaken"), p.resolve("Matten b. Interlaken"))
        self.assertIsNotNone(p.resolve("matten b interlaken"))

    def test_other_languages(self):  # D035C, T008B
        _, p = places()
        self.assertEqual(p.resolve("Biel"), p.resolve("Bienne"))
        for name, ref in (("Genf", "Genève"), ("Neuenburg", "Neuchâtel"), ("Sitten", "Sion")):
            e1, n1 = p.resolve(name)
            e2, n2 = p.resolve(ref)
            self.assertLess(abs(e1 - e2) + abs(n1 - n2), 5000, name)

    def test_canton_names(self):  # D037A, T038A
        _, p = places()
        self.assertEqual(p.resolve("Tessin"), p.resolve("TI"))
        self.assertEqual(p.resolve("Ticino"), p.resolve("TI"))
        self.assertEqual(p.resolve("Wallis"), p.resolve("VS"))
        self.assertEqual(p.resolve("Kanton Bern"), p.resolve("BE"))
        self.assertNotEqual(p.resolve("Bern"), p.resolve("BE"))  # Bern is a locality

    def test_ambiguous(self):  # D038A, T008C
        _, p = places()
        pos, proposals = p.lookup("Matten")
        self.assertIsNone(pos)
        self.assertEqual([name for name, _ in proposals], ["Matten (St. Stephan)", "Matten b. Interlaken"])
        self.assertEqual(p.lookup("Xyzzy"), (None, []))

    def test_search(self):  # D038B, T008D
        _, p = places()
        self.assertIn("Matten b. Interlaken", [n for n, _ in p.search("Interl")])
        self.assertEqual(p.search("a"), [])  # too many hits
        self.assertTrue(all(n.startswith("3714") for n, _ in p.search("3714")))

    def test_resolve(self):  # D035 to D037
        _, p = places()
        self.assertIsNotNone(p.resolve("3714"))
        self.assertIsNotNone(p.resolve("Frutigen"))
        self.assertIsNotNone(p.resolve("frutigen"))
        self.assertIsNotNone(p.resolve("3714 Frutigen"))
        self.assertIsNotNone(p.resolve("BE"))
        self.assertIsNotNone(p.resolve("FL"))
        self.assertIsNone(p.resolve("9999"))
        self.assertIsNone(p.resolve("Nowhere"))

    def test_mean_of_several_entries(self):  # D036: postal code 1000 has Lausanne 25, 26 and 27
        _, p = places()
        e, n = p.resolve("1000")
        self.assertTrue(2541000 < e < 2544000 and 1154000 < n < 1158000, (e, n))

    def test_canton_centre_inside(self):  # D037, T038
        data, p = places()
        e, n = p.resolve("BE")
        self.assertTrue(2560000 < e < 2680000 and 1130000 < n < 1250000, (e, n))


class MappingTest(unittest.TestCase):
    def test_suggest_adif(self):  # D030, D033
        _, p = places()
        log = app.read_log(os.path.join(REF, "sample.adi"))
        m = app.suggest_mapping(log, p)
        self.assertEqual(m["partner_call"], "CALL")
        self.assertEqual(m["partner_location"], "NOTES:HisPLZ")
        self.assertEqual(m["my_call"], "STATION_CALLSIGN")
        self.assertEqual(m["my_location"], "NOTES:MyPLZ")
        self.assertEqual(m["band"], "BAND")
        self.assertEqual(m["mode"], "MODE")

    def test_suggest_csv(self):
        _, p = places()
        log = app.read_log(os.path.join(REF, "sample.CSV"))
        m = app.suggest_mapping(log, p)
        self.assertEqual(m["partner_call"], "G")  # 5 of 5 without the CB contact (T025)
        self.assertEqual(m["partner_location"], "K")
        self.assertEqual(m["my_location"], "I")
        self.assertEqual(m["my_call"], "P")
        self.assertEqual(m["band"], "D")

    def test_suggest_cabrillo(self):
        _, p = places()
        log = app.read_log(os.path.join(REF, "sample.cbr"))
        m = app.suggest_mapping(log, p)
        self.assertEqual(m["partner_call"], "8")
        self.assertEqual(m["partner_location"], "10")
        self.assertEqual(m["my_call"], "Header:CALLSIGN")
        self.assertEqual(m["my_location"], "Header:ADDRESS-POSTALCODE")

    def test_my_call_column(self):  # D033A same call sign with varying additions
        _, p = places()
        rows = [{"Call": c, "Op": o, "Band": "20m"} for c, o in (
            ("HB9ZZA", "Pepe HB9ZZZ"), ("HB9ZZB", "PEPE HB9ZZZ"), ("HB9ZZC", "Pepe HB9ZZZ/P"), ("HB9ZZD", "DL/HB9ZZZ"))]
        log = app.LogData("CSV", ["Call", "Op", "Band"], rows, {})
        self.assertEqual(app.suggest_mapping(log, p)["my_call"], "Op")  # Band (20m) is no call sign
        rows[1]["Op"] = "HB9ZZY"
        self.assertIsNone(app.suggest_mapping(log, p)["my_call"])


class StationsTest(unittest.TestCase):
    def setUp(self):
        _, self.places = places()
        self.log = app.read_log(os.path.join(REF, "sample.adi"))
        self.mapping = {"partner_call": "CALL", "partner_location": "NOTES:HisPLZ", "band": "BAND", "mode": "MODE",
                        "my_call": "STATION_CALLSIGN", "my_location": "NOTES:MyPLZ"}

    def test_group_and_unresolved(self):  # D038, D046
        result = app.collect_stations(self.log, self.mapping, self.places)
        self.assertEqual(len(result["stations"]), 6)
        self.assertEqual(result["unresolved"], ["HB9ZZG"])
        self.assertEqual(list(result["problems"]), [("partner", "9999")])
        zzb = [s for s in result["stations"] if s["call"] == "HB9ZZB"][0]
        self.assertEqual(zzb["bands"], ["2m", "70cm"])
        self.assertEqual(app.station_label(zzb, True, True), "HB9ZZB (2m, 70cm, FM)")  # D052

    def test_filter(self):  # D051
        result = app.collect_stations(self.log, self.mapping, self.places, bands={"80m"}, modes=None)
        self.assertEqual(sorted(s["call"] for s in result["stations"]), ["HB9/DL0ZZD", "HB9ZZA"])

    def test_fixed_values(self):  # D029B direct entry for all contacts
        result = app.collect_stations(self.log, self.mapping, self.places, fixed={"my_call": "HB9ZZY", "my_location": "Thun"})
        self.assertEqual(result["mine"], [{"pos": self.places.resolve("Thun"), "calls": ["HB9ZZY"]}])


class PortableTest(unittest.TestCase):
    """Two own locations, submodes and unclear locations (reference/sample_portable.adi)."""

    def setUp(self):
        _, self.places = places()
        self.log = app.read_log(os.path.join(REF, "sample_portable.adi"))
        self.mapping = app.suggest_mapping(self.log, self.places)

    def test_mapping(self):  # D029A, D033A
        self.assertEqual(self.mapping["partner_location"], "NOTES:HisQTH")
        self.assertEqual(self.mapping["my_call"], "STATION_CALLSIGN")
        self.assertEqual(self.mapping["submode"], "SUBMODE")

    def test_two_own_locations(self):  # D042A, D043, D045, D046
        result = app.collect_stations(self.log, self.mapping, self.places)
        mine = {tuple(m["pos"]): m["calls"] for m in result["mine"]}
        self.assertEqual(mine[tuple(self.places.resolve("3714"))], ["HB9ZZZ"])
        self.assertEqual(mine[tuple(self.places.resolve("3600"))], ["HB9ZZZ/P"])
        zza = [s for s in result["stations"] if s["call"] == "HB9ZZA"]
        self.assertEqual(len(zza), 2)  # same partner from two own locations: two lines
        self.assertEqual(sorted(result["unresolved"]), ["HB9ZZB", "HB9ZZD"])
        self.assertEqual(result["problems"][("partner", "Xyzzy")]["proposals"], [])
        self.assertEqual(len(result["problems"][("partner", "Matten")]["proposals"]), 2)

    def test_clarified(self):  # D038C
        pos = self.places.resolve("Matten b. Interlaken")
        result = app.collect_stations(self.log, self.mapping, self.places, overrides={("partner", "Matten"): pos})
        self.assertEqual(result["unresolved"], ["HB9ZZD"])

    def test_submode(self):  # D051A, D052
        keys = sorted({app.mode_key(r, self.mapping) for r in self.log.rows})
        self.assertEqual(keys, ["FM", "MFSK", "MFSK\\FT4", "MFSK\\FT8", "SSB"])
        result = app.collect_stations(self.log, self.mapping, self.places, modes={"MFSK\\FT8"})
        self.assertEqual([(s["call"], s["modes"]) for s in result["stations"]], [("HB9ZZC", ["FT8"])])


class MapDataTest(unittest.TestCase):
    def test_simplify_shared_keeps_common_borders(self):  # T013
        square_a = [(0, 0), (10, 0), (10, 10), (0, 10), (0, 0)]
        square_b = [(10, 0), (20, 0), (20, 10), (10, 10), (10, 0)]
        a, b = app.simplify_shared([square_a, square_b], 1)
        self.assertIn((10, 0), a)
        self.assertIn((10, 10), b)

    def test_cities(self):  # D041, D041A
        names = [c[0] for c in app.CITIES]
        for name in ("Bern", "Altdorf", "Appenzell", "Liestal", "Bellinzona", "Vaduz", "Näfels", "Davos"):
            self.assertIn(name, names)
        self.assertEqual(len(names), len(set(names)))
        positions = {c[0]: c[3] for c in app.CITIES}
        self.assertTrue(set(positions.values()) <= set(app.LABEL_OFFSETS))
        self.assertEqual((positions["Allschwil"], positions["Basel"]), ("left", "right"))
        self.assertEqual((positions["Appenzell"], positions["Schwende-Rüte"]), ("above", "below"))

    def test_draw_map(self):  # D039 to D048, renders without user interface
        import matplotlib
        matplotlib.use("Agg")
        from matplotlib.figure import Figure
        data, p = places()
        log = app.read_log(os.path.join(REF, "sample.adi"))
        mapping = {"partner_call": "CALL", "partner_location": "NOTES:HisPLZ", "band": "BAND", "mode": "MODE"}
        result = app.collect_stations(log, mapping, p, fixed={"my_call": "HB9ZZZ", "my_location": "3714"})
        for marker in app.TEXT["markers"]:
            for line in app.TEXT["lines"]:
                fig = Figure(figsize=(10, 7))
                app.draw_map(fig, data, result["mine"], result["stations"], result["unresolved"],
                             {"marker": marker, "line": line, "show_band": True, "show_mode": True})
                path = os.path.join(tempfile.gettempdir(), "log2swissmap_test.png")
                fig.savefig(path, dpi=60)
                self.assertGreater(os.path.getsize(path), 10000)


if __name__ == "__main__":
    unittest.main()
