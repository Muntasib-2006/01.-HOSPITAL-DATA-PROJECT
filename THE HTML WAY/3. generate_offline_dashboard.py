"""
Standalone Offline HTML Dashboard Compiler
==========================================

Re-bakes the cleaned dataset into the self-contained HTML dashboard. The HTML
file holds the presentation layer (CSS + vanilla JS); this script refreshes the
embedded ``rawPatients`` JSON so the dashboard always matches the current CSV.

    Reads  : 1. Cleaned_Hospital_Data.csv
    Writes : 2. Hospital_Dashboard.html

The output stays 100% offline: no CDN links, no network calls, no server.
"""

import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

import json
import os
import re

import numpy as np
import pandas as pd

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
LOCAL_CLEANED_CSV = os.path.join(PROJECT_DIR, "1. Cleaned_Hospital_Data.csv")
PIPELINE_CLEANED_CSV = os.path.normpath(
    os.path.join(PROJECT_DIR, "..", "THE STREAMLIT WAY", "3. Cleaned_Hospital_Data.csv")
)
# Prefer the canonical pipeline output so the HTML never bakes a stale snapshot.
CLEANED_CSV = PIPELINE_CLEANED_CSV if os.path.exists(PIPELINE_CLEANED_CSV) else LOCAL_CLEANED_CSV
HTML_OUT = os.path.join(PROJECT_DIR, "2. Hospital_Dashboard.html")

DATA_PATTERN = re.compile(r"const rawPatients\s*=\s*\[.*?\];", re.DOTALL)


def _json_safe(value):
    """Convert pandas/NumPy scalars to plain JSON types (NaN -> empty string)."""
    if isinstance(value, float) and np.isnan(value):
        return ""
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating,)):
        return float(value)
    if isinstance(value, (np.bool_,)):
        return bool(value)
    return value


def build_payload(df: pd.DataFrame) -> str:
    records = [{key: _json_safe(value) for key, value in row.items()}
               for row in df.to_dict(orient="records")]
    return "const rawPatients = " + json.dumps(records, ensure_ascii=False) + ";"


def generate_offline_html() -> str:
    print("Baking clean dataset into Standalone Offline HTML Dashboard...")
    df = pd.read_csv(CLEANED_CSV)

    if not os.path.exists(HTML_OUT):
        raise FileNotFoundError(
            f"Dashboard template not found: {HTML_OUT}\n"
            "Keep the HTML shell in place; this script only refreshes its data block."
        )

    with open(HTML_OUT, encoding="utf-8") as handle:
        html = handle.read()

    payload = build_payload(df)
    updated, replacements = DATA_PATTERN.subn(lambda _match: payload, html, count=1)
    if replacements != 1:
        raise RuntimeError("Could not find the `const rawPatients = [...]` block in the dashboard HTML.")

    with open(HTML_OUT, "w", encoding="utf-8") as handle:
        handle.write(updated)

    print(f"  source CSV       : {CLEANED_CSV}")
    print(f"  embedded records : {len(df):,}")
    print(f"  embedded columns : {len(df.columns)}")
    print(f"  external assets  : 0 (fully offline)")
    print(f"Compilation complete: {HTML_OUT}")
    return HTML_OUT


if __name__ == "__main__":
    generate_offline_html()
