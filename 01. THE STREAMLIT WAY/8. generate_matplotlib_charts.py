"""
Matplotlib High-Resolution Visual Plotting Engine
=================================================

Generates the static executive visuals from the cleaned dataset.

    Reads  : 3. Cleaned_Hospital_Data.csv
    Writes : charts/department_volume.png
             charts/age_distribution.png
             charts/wait_time_distribution.png
             charts/satisfaction_distribution.png
             charts/monthly_admissions.png
             charts/time_of_day.png
"""

import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

import os

import matplotlib

matplotlib.use("Agg")  # headless / server-safe backend
import matplotlib.pyplot as plt
import pandas as pd

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
CLEAN_CSV = os.path.join(PROJECT_DIR, "3. Cleaned_Hospital_Data.csv")
CHARTS_DIR = os.path.join(PROJECT_DIR, "charts")

BLUE = "#0284c7"
TEAL = "#0d9488"
AMBER = "#d97706"
ROSE = "#e11d48"
PURPLE = "#7c3aed"
GRID = "#e2e8f0"


def _style(ax, title, xlabel, ylabel):
    ax.set_title(title, fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel(xlabel, fontsize=10)
    ax.set_ylabel(ylabel, fontsize=10)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)


def _save(fig, name):
    path = os.path.join(CHARTS_DIR, name)
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"  saved {name}")
    return path


def generate_plots():
    print("Generating Matplotlib analytical visual charts...")
    os.makedirs(CHARTS_DIR, exist_ok=True)
    df = pd.read_csv(CLEAN_CSV)
    saved = []

    # 1. Department volume
    fig, ax = plt.subplots(figsize=(10, 5))
    counts = df["Department"].value_counts().sort_values()
    ax.barh(counts.index, counts.values, color=BLUE, edgecolor="white")
    _style(ax, "Admissions by Department", "Patients", "")
    for y, value in enumerate(counts.values):
        ax.text(value + 4, y, f"{value:,}", va="center", fontsize=9)
    saved.append(_save(fig, "department_volume.png"))

    # 2. Age distribution
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.hist(df["Age"].dropna(), bins=20, color=TEAL, edgecolor="white")
    _style(ax, "Patient Age Distribution", "Age (years)", "Patients")
    saved.append(_save(fig, "age_distribution.png"))

    # 3. Wait time distribution
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.hist(df["Wait_Time_Minutes"].dropna(), bins=20, color=AMBER, edgecolor="white")
    ax.axvline(30, color=TEAL, linestyle="--", linewidth=1.5, label="SLA target (30 min)")
    ax.axvline(45, color=ROSE, linestyle="--", linewidth=1.5, label="Backlog threshold (45 min)")
    ax.legend(frameon=False, fontsize=9)
    _style(ax, "Emergency Wait Time Distribution", "Wait time (minutes)", "Patients")
    saved.append(_save(fig, "wait_time_distribution.png"))

    # 4. Satisfaction distribution
    fig, ax = plt.subplots(figsize=(10, 5))
    sat = df["Satisfaction_Score"].dropna()
    score_counts = sat.value_counts().sort_index()
    ax.bar(score_counts.index.astype(int).astype(str), score_counts.values, color=PURPLE, edgecolor="white")
    _style(ax, f"Patient Satisfaction ({len(sat):,} responses)", "Score (0-10)", "Patients")
    saved.append(_save(fig, "satisfaction_distribution.png"))

    # 5. Monthly admissions trend
    fig, ax = plt.subplots(figsize=(12, 5))
    monthly = df.groupby("Month_Year").size()
    monthly.index = pd.Categorical(monthly.index, categories=monthly.index, ordered=True)
    ax.plot(monthly.index.astype(str), monthly.values, marker="o", color=BLUE, linewidth=2)
    ax.fill_between(range(len(monthly)), monthly.values, color=BLUE, alpha=0.12)
    _style(ax, "Monthly Admission Volume", "Month", "Admissions")
    ax.tick_params(axis="x", rotation=45)
    saved.append(_save(fig, "monthly_admissions.png"))

    # 6. Time of day
    fig, ax = plt.subplots(figsize=(9, 5))
    order = [
        "Morning (6 AM - 12 PM)",
        "Afternoon (12 PM - 5 PM)",
        "Evening (5 PM - 9 PM)",
        "Night (9 PM - 6 AM)",
    ]
    tod = df["Time_Of_Day"].value_counts().reindex(order).fillna(0)
    ax.bar([label.split(" (")[0] for label in tod.index], tod.values, color=TEAL, edgecolor="white")
    _style(ax, "Admissions by Time of Day", "", "Patients")
    saved.append(_save(fig, "time_of_day.png"))

    print(f"Generated {len(saved)} static executive visuals in: {CHARTS_DIR}")
    return saved


if __name__ == "__main__":
    generate_plots()
