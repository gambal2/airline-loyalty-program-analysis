"""Rebuild loyalty_dashboard.html, the standalone version that opens without Python.

Run:  .venv/bin/python build_html.py
"""
import json

from loyalty_dashboard import CHARTS, COLORS, FILTERS, FIRST_MONTH, HERE, LEDE, MONTHLY, NOTES, TITLE, TYPES

data = {
    "title": TITLE, "lede": LEDE, "notes": NOTES, "types": TYPES, "colors": COLORS,
    "filters": FILTERS, "first": FIRST_MONTH, "charts": CHARTS,
    "months": [f"{m:%Y-%m}" for m in MONTHLY.index],
    "values": {k: {t: MONTHLY[k][t].tolist() for t in TYPES} for k in ("Enrollments", "Cancellations", "Flights")},
}
page = (HERE / "dashboard_template.html").read_text(encoding="utf-8")
page = page.replace("__CSS__", (HERE / "assets" / "dashboard.css").read_text(encoding="utf-8"))
page = page.replace("__DATA__", json.dumps(data, separators=(",", ":")))
(HERE / "loyalty_dashboard.html").write_text(page, encoding="utf-8")
print(f"Wrote loyalty_dashboard.html ({len(page) / 1000:.0f} KB)")
