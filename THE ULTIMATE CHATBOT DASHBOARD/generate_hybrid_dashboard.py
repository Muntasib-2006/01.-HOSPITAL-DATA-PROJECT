# =============================================================================
# PROCESS STEP 03 of 11 - Re-bake the 1,000 patient rows into the generated HTML
# =============================================================================
"""
Hybrid Dashboard Compiler for THE ULTIMATE CHATBOT DASHBOARD
============================================================
Reads the canonical cleaned hospital CSV (`THE STREAMLIT WAY/3. Cleaned_Hospital_Data.csv`
or `THE HTML WAY/1. Cleaned_Hospital_Data.csv`) and injects `const rawPatients = [...];`
into `Hospital_RAG_Dashboard.html` so Tab 1 always stays 100% synced with the dataset.
"""

import json
import os
import re
import csv

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(BASE_DIR, ".."))
STREAMLIT_CSV = os.path.join(PROJECT_ROOT, "THE STREAMLIT WAY", "3. Cleaned_Hospital_Data.csv")
HTML_CSV = os.path.join(PROJECT_ROOT, "THE HTML WAY", "1. Cleaned_Hospital_Data.csv")
CLEANED_CSV = STREAMLIT_CSV if os.path.exists(STREAMLIT_CSV) else HTML_CSV
HTML_OUT = os.path.join(BASE_DIR, "Hospital_RAG_Dashboard.html")

DATA_PATTERN = re.compile(r"const rawPatients\s*=\s*\[.*?\];", re.DOTALL)


def _coerce_row(row: dict) -> dict:
    out = {}
    int_fields = {"Admission_ID", "Age", "Date_Key", "Time_Key", "Hour", "Year", "Month_Num", "Wait_Time_Minutes", "Has_Satisfaction_Score", "Is_Admitted_Flag"}
    float_fields = {"Satisfaction_Score"}
    bool_fields = {"Is_Admitted_Bool"}
    for k, v in row.items():
        if v is None or v == "":
            out[k] = ""
        elif k in int_fields:
            try:
                out[k] = int(float(v))
            except Exception:
                out[k] = v
        elif k in float_fields:
            try:
                out[k] = float(v)
            except Exception:
                out[k] = ""
        elif k in bool_fields:
            out[k] = str(v).strip().lower() == "true"
        else:
            out[k] = v
    return out


def compile_dashboard() -> int:
    with open(CLEANED_CSV, "r", encoding="utf-8-sig", newline="") as f:
        records = [_coerce_row(r) for r in csv.DictReader(f)]

    with open(HTML_OUT, "r", encoding="utf-8") as f:
        html = f.read()

    payload = "const rawPatients = " + json.dumps(records, ensure_ascii=False) + ";"
    updated, count = DATA_PATTERN.subn(lambda _m: payload, html, count=1)
    if count != 1:
        raise RuntimeError("Could not locate `const rawPatients = [...];` placeholder in Hospital_RAG_Dashboard.html")

    with open(HTML_OUT, "w", encoding="utf-8") as f:
        f.write(updated)

    print(f"Compiled {len(records):,} patient records from {CLEANED_CSV} into {HTML_OUT}")
    return len(records)


if __name__ == "__main__":
    compile_dashboard()
