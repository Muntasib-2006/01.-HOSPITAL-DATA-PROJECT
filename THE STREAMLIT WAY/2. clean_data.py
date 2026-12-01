"""
Data Cleansing Pipeline
=======================

Transforms the raw hospital extract into the analysis-ready dataset.

    Reads  : 1. Raw_Hospital_Data.csv
    Writes : 3. Cleaned_Hospital_Data.csv

The transformation is deterministic: running it again on the same raw file
reproduces the same cleaned dataset (no randomness, no external calls).
"""

import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

import csv
import os

import numpy as np
import pandas as pd

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
RAW_CSV = os.path.join(PROJECT_DIR, "1. Raw_Hospital_Data.csv")
CLEAN_CSV = os.path.join(PROJECT_DIR, "3. Cleaned_Hospital_Data.csv")

AGE_BINS = [0, 17, 35, 50, 65, 200]
AGE_LABELS = [
    "0-17 (Pediatric)",
    "18-35 (Young Adult)",
    "36-50 (Adult)",
    "51-65 (Middle Age)",
    "65+ (Senior)",
]


def build_cleaned_frame(raw: pd.DataFrame) -> pd.DataFrame:
    """Map the raw extract to the canonical 28-column analytic schema."""
    df = pd.DataFrame()

    df["Admission_ID"] = np.arange(1, len(raw) + 1)
    df["Patient_ID"] = raw["Patient Id"].astype(str)

    first = raw["Patient First Inital"].astype(str).str.strip()
    last = raw["Patient Last Name"].astype(str).str.strip()
    df["Patient_Name"] = first + ". " + last
    df["First_Initial"] = first
    df["Last_Name"] = last

    df["Gender"] = raw["Patient Gender"].map(
        {"M": "Male", "F": "Female", "Male": "Male", "Female": "Female"}
    )
    df["Age"] = raw["Patient Age"].astype(int)
    df["Age_Group"] = pd.cut(df["Age"], bins=AGE_BINS, labels=AGE_LABELS).astype(str)
    df["Race"] = raw["Patient Race"]
    df["Department"] = raw["Department Referral"].fillna("No Referral (Walk-in)")

    dt = pd.to_datetime(raw["Patient Admission Date"], format="%d-%m-%Y %H:%M", errors="coerce")
    if dt.isna().any():
        raise ValueError(f"{int(dt.isna().sum())} admission timestamps could not be parsed.")

    df["Admission_DateTime"] = dt.dt.strftime("%Y-%m-%d %H:%M:%S")
    df["Admission_Date"] = dt.dt.strftime("%Y-%m-%d")
    df["Date_Key"] = dt.dt.strftime("%Y%m%d").astype(int)
    df["Time_Key"] = dt.dt.hour * 100 + dt.dt.minute
    df["Hour"] = dt.dt.hour

    hour = dt.dt.hour
    df["Time_Of_Day"] = np.select(
        [hour.between(6, 11), hour.between(12, 16), hour.between(17, 20)],
        [
            "Morning (6 AM - 12 PM)",
            "Afternoon (12 PM - 5 PM)",
            "Evening (5 PM - 9 PM)",
        ],
        default="Night (9 PM - 6 AM)",
    )

    df["Year"] = dt.dt.year
    df["Month_Num"] = dt.dt.month
    df["Month_Name"] = dt.dt.strftime("%B")
    df["Month_Year"] = dt.dt.strftime("%b %Y")
    df["Day_Of_Week"] = dt.dt.strftime("%A")
    df["Quarter"] = "Q" + ((dt.dt.month - 1) // 3 + 1).astype(str)

    df["Wait_Time_Minutes"] = raw["Patient Waittime"].astype(int)
    df["Satisfaction_Score"] = raw["Patient Satisfaction Score"].astype(float)
    df["Has_Satisfaction_Score"] = raw["Patient Satisfaction Score"].notna().astype(int)

    admitted = raw["Patient Admission Flag"].astype(bool)
    df["Is_Admitted_Bool"] = admitted
    df["Is_Admitted_Flag"] = admitted.astype(int)
    df["Admission_Status"] = np.where(admitted, "Admitted", "Not Admitted")

    return df


def _write_csv(df: pd.DataFrame, path: str) -> None:
    """Write a quoted, BOM-prefixed CSV matching the project's existing format."""
    text = df.to_csv(index=False, quoting=csv.QUOTE_ALL, float_format="%g")
    text = text.replace(',""', ",")  # blank optional values stay truly empty
    with open(path, "w", encoding="utf-8-sig", newline="") as handle:
        handle.write(text)


def clean_dataset() -> pd.DataFrame:
    print("Cleaning raw dataset...")
    raw = pd.read_csv(RAW_CSV)
    cleaned = build_cleaned_frame(raw)
    _write_csv(cleaned, CLEAN_CSV)

    missing = int(cleaned.isna().sum().sum())
    print(f"  raw rows      : {len(raw):,}")
    print(f"  cleaned rows  : {len(cleaned):,}")
    print(f"  cleaned cols  : {len(cleaned.columns)}")
    print(f"  missing cells : {missing:,} (satisfaction is optional)")
    print(f"Clean dataset serialized to: {CLEAN_CSV}")
    return cleaned


if __name__ == "__main__":
    clean_dataset()
