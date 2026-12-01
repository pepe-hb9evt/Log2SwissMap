# tests

Automated tests of the program logic (rule P10). They use only the Python standard library (`unittest`) plus matplotlib for the drawing test.

Run them from the project folder:

```
python -m unittest discover tests
```

The tests read the raw files in `data/raw/` and prepare the map data on the first run (a few seconds).

| File | Content |
| --- | --- |
| `test_core.py` | Tests of reading, column detection, locations, stations and map drawing |
| `reference/sample.adi` | ADIF test log with key=value pairs in NOTES |
| `reference/sample.CSV` | CSV test log without header row, including one CB contact |
| `reference/sample.cbr` | Cabrillo test log with canton abbreviations |
| `reference/sample_portable.adi` | ADIF test log with two own locations, submodes, an ambiguous and an unknown location |

All call signs in the test logs are fictitious. Logs of real contests must never be added (P11).
