"""
DAX & NumPy Fast Vector Calculation Engine
==========================================

Computes the executive KPI set with vectorised NumPy/pandas operations and
persists it as the model summary consumed by reports.

    Reads  : 3. Cleaned_Hospital_Data.csv
    Writes : 5. Data_Model_Summary.json
"""

import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

import json
import os

import pandas as pd

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
CLEAN_CSV = os.path.join(PROJECT_DIR, "3. Cleaned_Hospital_Data.csv")
SUMMARY_JSON = os.path.join(PROJECT_DIR, "5. Data_Model_Summary.json")


def calculate_kpis() -> dict:
    print("Calculating vectorized KPI metrics...")
    df = pd.read_csv(CLEAN_CSV)

    total = int(len(df))
    admitted = int((df["Is_Admitted_Flag"] == 1).sum())
    admission_rate = round(admitted / total * 100, 1) if total else 0.0
    avg_wait = round(float(df["Wait_Time_Minutes"].mean()), 2) if total else 0.0

    scored = df["Satisfaction_Score"].dropna()
    avg_satisfaction = round(float(scored.mean()), 1) if len(scored) else 0.0

    summary = {
        "Total_Patients": total,
        "Admitted_Patients": admitted,
        "Admission_Rate_Pct": admission_rate,
        "Avg_Wait_Time_Min": avg_wait,
        "Avg_Satisfaction_Score": avg_satisfaction,
        "Scored_Count": int(len(scored)),
        "Unscored_Count": int(total - len(scored)),
        "Date_Range_Start": str(df["Admission_Date"].min()),
        "Date_Range_End": str(df["Admission_Date"].max()),
    }

    text = json.dumps(summary, indent=4, separators=(",", ":  "))
    with open(SUMMARY_JSON, "w", encoding="utf-8-sig", newline="") as handle:
        handle.write(text.replace("\n", "\r\n") + "\r\n")

    print(f"  total patients      : {total:,}")
    print(f"  admitted patients   : {admitted:,} ({admission_rate}%)")
    print(f"  average wait        : {avg_wait} min")
    print(f"  average satisfaction: {avg_satisfaction} / 10 on {len(scored):,} responses")
    print(f"Model summary written to: {SUMMARY_JSON}")
    return summary


if __name__ == "__main__":
    calculate_kpis()
