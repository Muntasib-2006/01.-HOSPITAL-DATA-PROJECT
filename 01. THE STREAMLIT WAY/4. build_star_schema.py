"""
Kimball Star Schema Builder
===========================

Builds the dimensional model from the cleaned dataset.

    Reads  : 3. Cleaned_Hospital_Data.csv
    Writes : 5. Fact_Admissions.csv
             5. Dim_Patient.csv
             5. Dim_Department.csv
             5. Dim_Date.csv
             5. Dim_Time.csv

One row per admission is kept in the fact table; every foreign key is
resolved against its dimension so the model is referentially complete.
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
CLEAN_CSV = os.path.join(PROJECT_DIR, "3. Cleaned_Hospital_Data.csv")

# Stable surrogate-key order for the department dimension.
DEPT_ORDER = [
    "No Referral (Walk-in)",
    "General Practice",
    "Orthopedics",
    "Gastroenterology",
    "Physiotherapy",
    "Neurology",
    "Cardiology",
    "Renal",
]
DEPT_TYPE = {name: ("Direct Emergency" if name == "No Referral (Walk-in)" else "Specialty Care")
             for name in DEPT_ORDER}


def build_dim_patient(clean: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame(
        {
            "Patient_Key": clean["Admission_ID"],
            "Patient_ID": clean["Patient_ID"],
            "First_Initial": clean["First_Initial"],
            "Last_Name": clean["Last_Name"],
            "Patient_Name": clean["Patient_Name"],
            "Gender": clean["Gender"],
            "Age": clean["Age"],
            "Age_Group": clean["Age_Group"],
            "Race": clean["Race"],
        }
    )


def build_dim_department() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "Department_Key": np.arange(1, len(DEPT_ORDER) + 1),
            "Department_Name": DEPT_ORDER,
            "Department_Type": [DEPT_TYPE[name] for name in DEPT_ORDER],
        }
    )


def build_dim_date(clean: pd.DataFrame) -> pd.DataFrame:
    dates = pd.to_datetime(clean["Admission_Date"]).drop_duplicates().sort_values()
    return pd.DataFrame(
        {
            "Date_Key": dates.dt.strftime("%Y%m%d").astype(int),
            "Full_Date": dates.dt.strftime("%Y-%m-%d"),
            "Year": dates.dt.year,
            "Month_Number": dates.dt.month,
            "Month_Name": dates.dt.strftime("%B"),
            "Month_Year": dates.dt.strftime("%b %Y"),
            "Quarter": "Q" + ((dates.dt.month - 1) // 3 + 1).astype(str),
            "Day_Of_Week": dates.dt.strftime("%A"),
            "Day_Type": np.where(dates.dt.dayofweek >= 5, "Weekend", "Weekday"),
        }
    ).reset_index(drop=True)


def build_dim_time() -> pd.DataFrame:
    hours = np.arange(24)
    return pd.DataFrame(
        {
            "Hour": hours,
            "Hour_Label": [f"{(h % 12) or 12} {'AM' if h < 12 else 'PM'}" for h in hours],
            "Time_Of_Day": np.select(
                [
                    (hours >= 6) & (hours <= 11),
                    (hours >= 12) & (hours <= 16),
                    (hours >= 17) & (hours <= 20),
                ],
                ["Morning", "Afternoon", "Evening"],
                default="Night",
            ),
        }
    )


def build_fact(clean: pd.DataFrame, dept_key: dict) -> pd.DataFrame:
    return pd.DataFrame(
        {
            "Admission_ID": clean["Admission_ID"],
            "Patient_Key": clean["Admission_ID"],
            "Department_Key": clean["Department"].map(dept_key).astype(int),
            "Date_Key": clean["Date_Key"],
            "Hour": clean["Hour"],
            "Wait_Time_Minutes": clean["Wait_Time_Minutes"],
            "Satisfaction_Score": clean["Satisfaction_Score"],
            "Has_Satisfaction_Score": clean["Has_Satisfaction_Score"],
            "Admission_Flag": clean["Is_Admitted_Flag"],
            "Admission_Status": clean["Admission_Status"],
        }
    )


def _write_csv(df: pd.DataFrame, path: str) -> None:
    """Write a quoted, BOM-prefixed CSV matching the project's existing format."""
    text = df.to_csv(index=False, quoting=csv.QUOTE_ALL, float_format="%g")
    with open(path, "w", encoding="utf-8-sig", newline="") as handle:
        handle.write(text)


def build_schema() -> dict:
    print("Constructing Kimball Star Schema tables...")
    clean = pd.read_csv(CLEAN_CSV)
    dept_key = {name: i for i, name in enumerate(DEPT_ORDER, start=1)}

    tables = {
        "5. Fact_Admissions.csv": build_fact(clean, dept_key),
        "5. Dim_Patient.csv": build_dim_patient(clean),
        "5. Dim_Department.csv": build_dim_department(),
        "5. Dim_Date.csv": build_dim_date(clean),
        "5. Dim_Time.csv": build_dim_time(),
    }

    for filename, table in tables.items():
        _write_csv(table, os.path.join(PROJECT_DIR, filename))
        print(f"  {filename:28} rows={len(table):>5,}  cols={len(table.columns)}")

    # Referential integrity guard.
    fact = tables["5. Fact_Admissions.csv"]
    checks = [
        ("Patient_Key", "5. Dim_Patient.csv", "Patient_Key"),
        ("Department_Key", "5. Dim_Department.csv", "Department_Key"),
        ("Date_Key", "5. Dim_Date.csv", "Date_Key"),
        ("Hour", "5. Dim_Time.csv", "Hour"),
    ]
    for fk, dim_file, dim_key in checks:
        dim = tables[dim_file]
        orphans = set(fact[fk]) - set(dim[dim_key])
        if orphans:
            raise ValueError(f"Referential integrity failed: {fk} has {len(orphans)} orphan keys.")
    print("Model serialized with 1 Fact and 4 Dimensions (0 orphan keys).")
    return tables


if __name__ == "__main__":
    build_schema()
