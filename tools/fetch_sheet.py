"""Download the Google Sheet to content/sheet.csv. If that fails or looks wrong, keep the last good copy."""
import csv, io, os, sys, urllib.request

URL = "https://docs.google.com/spreadsheets/d/1Mic0tKfpnE4qebj2y7ZPT_zfRRmMrx2brbuJr4l7aDo/gviz/tq?tqx=out:csv&headers=1"
out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "content", "sheet.csv")
try:
    text = urllib.request.urlopen(URL, timeout=60).read().decode("utf-8")
    rows = list(csv.DictReader(io.StringIO(text)))
    if len(rows) < 20 or not {"bulgarian", "english", "topic"} <= set(rows[0]):
        raise ValueError(f"unexpected sheet: {len(rows)} rows")
    open(out, "w", encoding="utf-8", newline="").write(text)
    print(len(rows), "rows")
except Exception as e:
    print("::warning::Kept the last copy of the sheet:", e, file=sys.stderr)
