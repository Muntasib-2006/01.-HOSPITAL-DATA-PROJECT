# =============================================================================
# PROCESS STEP 02 of 11 - Build the full 2-tab Hospital_RAG_Dashboard.html shell
# =============================================================================
"""
Builds `Hospital_RAG_Dashboard.html` by combining the Hospital Operations
Executive Analytics Dashboard (Tab 1) with the Gen 3 Self-Learning &
Self-Healing RAG Chatbot Studio (Tab 2).

Reads the canonical `1. Cleaned_Hospital_Data.csv` (or `THE HTML WAY/2. Hospital_Dashboard.html`)
so Tab 1 always embeds the exact 1,000 hospital patient records.
"""

import csv
import json
import os
import re

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(BASE_DIR, ".."))
CLEANED_CSV = os.path.join(PROJECT_ROOT, "THE HTML WAY", "1. Cleaned_Hospital_Data.csv")
SOURCE_HTML = os.path.join(PROJECT_ROOT, "THE HTML WAY", "2. Hospital_Dashboard.html")
OUT_HTML = os.path.join(BASE_DIR, "Hospital_RAG_Dashboard.html")


def load_raw_patients_js() -> str:
    if os.path.exists(SOURCE_HTML):
        with open(SOURCE_HTML, "r", encoding="utf-8") as f:
            txt = f.read()
        m = re.search(r"const rawPatients\s*=\s*(\[.*?\]);", txt, re.DOTALL)
        if m:
            return f"const rawPatients = {m.group(1)};"

    with open(CLEANED_CSV, "r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    parsed = []
    for r in rows:
        item = {}
        for k, v in r.items():
            if k in {"Admission_ID", "Age", "Date_Key", "Time_Key", "Hour", "Year", "Month_Num", "Wait_Time_Minutes", "Has_Satisfaction_Score", "Is_Admitted_Flag"}:
                item[k] = int(float(v)) if v not in ("", None) else 0
            elif k == "Satisfaction_Score":
                item[k] = float(v) if v not in ("", None) else ""
            elif k == "Is_Admitted_Bool":
                item[k] = str(v).lower() == "true"
            else:
                item[k] = v
        parsed.append(item)
    return "const rawPatients = " + json.dumps(parsed, ensure_ascii=False) + ";"


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Hospital Operations Executive Dossier &amp; Gen 3 Self-Healing RAG Studio</title>
    <style>
        *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

        :root {
            --bg-body: #060a14;
            --bg-dossier: #0b1224;
            --bg-card: rgba(16, 26, 51, 0.88);
            --bg-card-hover: rgba(23, 38, 74, 0.96);
            --border-card: rgba(56, 189, 248, 0.18);
            --border-highlight: rgba(56, 189, 248, 0.52);
            --text-main: #f8fafc;
            --text-secondary: #94a3b8;
            --text-muted: #64748b;
            --cyan: #38bdf8;
            --cyan-glow: rgba(56, 189, 248, 0.35);
            --emerald: #10b981;
            --emerald-glow: rgba(16, 185, 129, 0.3);
            --amber: #f59e0b;
            --rose: #f43f5e;
            --purple: #a855f7;
            --purple-glow: rgba(168, 85, 247, 0.32);
            --font-stack: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
        }

        body {
            font-family: var(--font-stack);
            background-color: var(--bg-body);
            background-image:
                radial-gradient(circle at 12% 8%, rgba(14, 165, 233, 0.08), transparent 38%),
                radial-gradient(circle at 88% 15%, rgba(168, 85, 247, 0.07), transparent 40%);
            color: var(--text-main);
            min-height: 100vh;
            line-height: 1.48;
            -webkit-font-smoothing: antialiased;
            display: flex;
            flex-direction: column;
            align-items: center;
        }

        .dossier-wrapper {
            width: 100%;
            max-width: 1560px;
            padding: 1rem 1.5rem 2.5rem 1.5rem;
            display: flex;
            flex-direction: column;
            gap: 1.15rem;
        }

        /* Top Classification Strip */
        .dossier-top-strip {
            display: flex;
            align-items: center;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 0.6rem;
            background: linear-gradient(90deg, rgba(2, 132, 199, 0.25), rgba(15, 23, 42, 0.85), rgba(168, 85, 247, 0.18));
            border: 1px solid rgba(56, 189, 248, 0.3);
            border-radius: 10px;
            padding: 0.45rem 1rem;
            font-size: 0.7rem;
            font-weight: 700;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            color: var(--cyan);
        }
        .strip-right {
            display: flex;
            align-items: center;
            gap: 0.65rem;
            flex-wrap: wrap;
        }
        .strip-badge {
            display: inline-flex;
            align-items: center;
            gap: 0.4rem;
            background: rgba(16, 185, 129, 0.15);
            color: var(--emerald);
            padding: 0.2rem 0.65rem;
            border-radius: 9999px;
            border: 1px solid rgba(16, 185, 129, 0.3);
            font-size: 0.68rem;
        }
        .strip-badge.warn {
            background: rgba(245, 158, 11, 0.15);
            color: var(--amber);
            border-color: rgba(245, 158, 11, 0.35);
        }
        .pulse-dot {
            width: 6px;
            height: 6px;
            border-radius: 50%;
            background: currentColor;
            box-shadow: 0 0 8px currentColor;
            animation: pulse 1.6s infinite;
        }
        @keyframes pulse {
            0%, 100% { opacity: 1; transform: scale(1); }
            50% { opacity: 0.35; transform: scale(0.85); }
        }

        /* Header + Tab Bar */
        header.dossier-header {
            background: linear-gradient(135deg, rgba(15, 23, 42, 0.96), rgba(11, 18, 36, 0.96));
            border: 1px solid var(--border-card);
            border-radius: 16px;
            padding: 1.15rem 1.5rem;
            box-shadow: 0 12px 35px -8px rgba(0, 0, 0, 0.6);
            display: flex;
            align-items: center;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 1rem;
        }
        .header-title-group {
            display: flex;
            align-items: center;
            gap: 1rem;
        }
        .header-icon-box {
            width: 48px;
            height: 48px;
            border-radius: 14px;
            background: linear-gradient(135deg, #0284c7, #7c3aed);
            display: flex;
            align-items: center;
            justify-content: center;
            box-shadow: 0 6px 20px rgba(14, 165, 233, 0.38);
            flex-shrink: 0;
        }
        .header-title-group h1 {
            font-size: 1.3rem;
            font-weight: 800;
            background: linear-gradient(90deg, #ffffff, #e2e8f0, #38bdf8);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            letter-spacing: -0.02em;
        }
        .header-title-group p {
            font-size: 0.76rem;
            color: var(--text-secondary);
        }

        /* Top-Level Mode Switcher Tabs */
        .mode-tabs-bar {
            display: inline-flex;
            align-items: center;
            gap: 0.4rem;
            background: rgba(6, 10, 20, 0.85);
            padding: 0.35rem;
            border-radius: 12px;
            border: 1px solid rgba(56, 189, 248, 0.22);
        }
        .mode-tab-btn {
            display: inline-flex;
            align-items: center;
            gap: 0.5rem;
            padding: 0.52rem 1.05rem;
            border-radius: 9px;
            border: 1px solid transparent;
            background: transparent;
            color: var(--text-secondary);
            font-size: 0.8rem;
            font-weight: 700;
            cursor: pointer;
            transition: all 0.18s ease;
        }
        .mode-tab-btn:hover {
            color: #ffffff;
            background: rgba(30, 41, 59, 0.65);
        }
        .mode-tab-btn.active {
            background: linear-gradient(135deg, #0284c7, #2563eb);
            color: #ffffff;
            border-color: rgba(56, 189, 248, 0.55);
            box-shadow: 0 0 18px rgba(56, 189, 248, 0.32);
        }
        .mode-tab-btn.rag-tab.active {
            background: linear-gradient(135deg, #7c3aed, #0284c7);
            border-color: rgba(168, 85, 247, 0.6);
            box-shadow: 0 0 18px rgba(168, 85, 247, 0.35);
        }
        .tab-pill-count {
            font-size: 0.65rem;
            padding: 0.1rem 0.45rem;
            border-radius: 9999px;
            background: rgba(0, 0, 0, 0.32);
            color: #e2e8f0;
        }

        .header-actions {
            display: flex;
            align-items: center;
            gap: 0.55rem;
            flex-wrap: wrap;
        }

        /* Buttons */
        .btn {
            display: inline-flex;
            align-items: center;
            gap: 0.45rem;
            padding: 0.45rem 0.9rem;
            font-size: 0.74rem;
            font-weight: 700;
            border-radius: 8px;
            cursor: pointer;
            transition: all 0.16s ease;
            border: 1px solid transparent;
            user-select: none;
            color: #ffffff;
        }
        .btn:active { transform: scale(0.97); }
        .btn:disabled { opacity: 0.5; cursor: not-allowed; }
        .btn-pdf { background: linear-gradient(135deg, #dc2626, #991b1b); box-shadow: 0 4px 12px rgba(220, 38, 38, 0.32); }
        .btn-pdf:hover { background: linear-gradient(135deg, #ef4444, #b91c1c); }
        .btn-cyan { background: linear-gradient(135deg, #0284c7, #0369a1); box-shadow: 0 4px 12px rgba(14, 165, 233, 0.32); }
        .btn-cyan:hover { background: linear-gradient(135deg, #0ea5e9, #0284c7); }
        .btn-purple { background: linear-gradient(135deg, #7c3aed, #5b21b6); box-shadow: 0 4px 14px rgba(124, 58, 237, 0.36); }
        .btn-purple:hover { background: linear-gradient(135deg, #8b5cf6, #6d28d9); }
        .btn-emerald { background: linear-gradient(135deg, #059669, #047857); }
        .btn-emerald:hover { background: linear-gradient(135deg, #10b981, #059669); }
        .btn-ghost {
            background: rgba(30, 41, 59, 0.85);
            color: var(--text-main);
            border-color: rgba(71, 85, 105, 0.6);
        }
        .btn-ghost:hover {
            background: rgba(51, 65, 85, 0.95);
            border-color: var(--cyan);
        }
        .btn-sm { padding: 0.3rem 0.62rem; font-size: 0.69rem; border-radius: 6px; }

        /* Tab Panels */
        .tab-panel { display: none; flex-direction: column; gap: 1.15rem; }
        .tab-panel.active { display: flex; }

        /* Glass Card */
        .glass-card {
            background: var(--bg-card);
            border: 1px solid var(--border-card);
            border-radius: 16px;
            padding: 1.2rem;
            box-shadow: 0 10px 30px -6px rgba(0, 0, 0, 0.5);
            backdrop-filter: blur(12px);
            transition: border-color 0.2s;
        }
        .glass-card:hover { border-color: var(--border-highlight); }

        /* ==========================================================================
           TAB 1: EXECUTIVE ANALYTICS DOSSIER STYLES
           ========================================================================== */
        .dept-matrix-title {
            font-size: 0.72rem;
            font-weight: 800;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: var(--text-muted);
            margin-bottom: 0.5rem;
            display: flex;
            align-items: center;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 0.5rem;
        }
        .dept-button-row { display: flex; gap: 0.5rem; flex-wrap: wrap; }
        .dept-btn {
            padding: 0.35rem 0.75rem;
            font-size: 0.72rem;
            font-weight: 700;
            border-radius: 8px;
            background: rgba(20, 32, 60, 0.7);
            border: 1px solid rgba(56, 189, 248, 0.18);
            color: var(--text-secondary);
            cursor: pointer;
            transition: all 0.15s ease;
            display: inline-flex;
            align-items: center;
            gap: 0.45rem;
            user-select: none;
        }
        .dept-btn:hover { color: #ffffff; border-color: var(--cyan); background: rgba(30, 50, 90, 0.85); }
        .dept-btn.active {
            background: linear-gradient(135deg, #0284c7, #2563eb);
            color: #ffffff;
            border-color: var(--cyan);
            box-shadow: 0 0 14px var(--cyan-glow);
        }
        .dept-badge-count {
            font-size: 0.65rem;
            padding: 0.1rem 0.4rem;
            border-radius: 9999px;
            background: rgba(0, 0, 0, 0.35);
            font-weight: 800;
        }
        .slicer-deck {
            margin-top: 0.85rem;
            padding-top: 0.85rem;
            border-top: 1px solid rgba(255, 255, 255, 0.06);
            display: grid;
            grid-template-columns: 2fr 1fr 1fr 1fr 1fr 1fr;
            gap: 0.85rem;
            align-items: flex-end;
        }
        @media (max-width: 1100px) { .slicer-deck { grid-template-columns: repeat(3, 1fr); } }
        @media (max-width: 700px) { .slicer-deck { grid-template-columns: 1fr; } }

        .slicer-item { display: flex; flex-direction: column; gap: 0.3rem; }
        .slicer-label {
            font-size: 0.68rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: var(--text-muted);
        }
        .slicer-input, .slicer-select {
            width: 100%;
            background: rgba(11, 19, 38, 0.92);
            border: 1px solid rgba(56, 189, 248, 0.25);
            border-radius: 8px;
            padding: 0.45rem 0.65rem;
            font-size: 0.75rem;
            color: var(--text-main);
            outline: none;
        }
        .slicer-input:focus, .slicer-select:focus {
            border-color: var(--cyan);
            box-shadow: 0 0 0 2px rgba(56, 189, 248, 0.22);
        }
        .search-wrapper { position: relative; }
        .search-icon-pos {
            position: absolute;
            left: 0.65rem;
            top: 50%;
            transform: translateY(-50%);
            color: var(--text-muted);
            pointer-events: none;
        }
        .search-input-pad { padding-left: 2rem; }

        .preset-pills-row {
            display: flex;
            gap: 0.45rem;
            flex-wrap: wrap;
            margin-top: 0.85rem;
            padding-top: 0.85rem;
            border-top: 1px solid rgba(255, 255, 255, 0.06);
            align-items: center;
        }
        .preset-pill {
            padding: 0.3rem 0.7rem;
            font-size: 0.7rem;
            font-weight: 700;
            border-radius: 9999px;
            background: rgba(15, 23, 42, 0.65);
            border: 1px solid rgba(71, 85, 105, 0.4);
            color: var(--text-secondary);
            cursor: pointer;
            transition: all 0.15s ease;
            user-select: none;
        }
        .preset-pill:hover { color: #ffffff; border-color: var(--cyan); }
        .preset-pill.active {
            background: var(--cyan);
            color: #070d19;
            border-color: var(--cyan);
            box-shadow: 0 0 12px var(--cyan-glow);
        }

        .kpi-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(225px, 1fr));
            gap: 1.05rem;
        }
        .kpi-card {
            position: relative;
            overflow: hidden;
            border-radius: 14px;
            padding: 1.1rem;
            background: linear-gradient(135deg, rgba(20, 32, 60, 0.85), rgba(12, 20, 40, 0.95));
            border: 1px solid var(--border-card);
        }
        .kpi-card::before {
            content: "";
            position: absolute;
            top: 0; left: 0; right: 0; height: 3.5px;
            background: var(--accent-color, var(--cyan));
        }
        .kpi-top-row { display: flex; align-items: center; justify-content: space-between; }
        .kpi-name { font-size: 0.71rem; font-weight: 800; text-transform: uppercase; letter-spacing: 0.06em; color: var(--text-secondary); }
        .kpi-icon-badge {
            width: 30px; height: 30px; border-radius: 8px;
            display: flex; align-items: center; justify-content: center;
            background: rgba(255, 255, 255, 0.05);
            color: var(--accent-color, var(--cyan));
        }
        .kpi-metric-row { margin-top: 0.6rem; display: flex; align-items: baseline; gap: 0.45rem; }
        .kpi-metric { font-size: 1.9rem; font-weight: 800; color: #ffffff; letter-spacing: -0.02em; }
        .kpi-metric-sub { font-size: 0.74rem; font-weight: 600; color: var(--text-secondary); }
        .kpi-footer-sub { margin-top: 0.35rem; font-size: 0.71rem; color: var(--text-secondary); display: flex; align-items: center; gap: 0.35rem; }
        .kpi-meter-bg { margin-top: 0.5rem; width: 100%; height: 5px; background: rgba(255, 255, 255, 0.08); border-radius: 3px; overflow: hidden; }
        .kpi-meter-fill { height: 100%; background: var(--accent-color, var(--cyan)); transition: width 0.4s ease; }

        .charts-row-top { display: grid; grid-template-columns: 1.6fr 1.4fr; gap: 1.15rem; }
        .charts-row-bottom { display: grid; grid-template-columns: repeat(3, 1fr); gap: 1.15rem; }
        @media (max-width: 1080px) { .charts-row-top { grid-template-columns: 1fr; } .charts-row-bottom { grid-template-columns: 1fr 1fr; } }
        @media (max-width: 720px) { .charts-row-bottom { grid-template-columns: 1fr; } }

        .chart-box-header {
            display: flex; align-items: center; justify-content: space-between;
            margin-bottom: 0.85rem; padding-bottom: 0.5rem;
            border-bottom: 1px solid rgba(255, 255, 255, 0.05);
            gap: 0.6rem; flex-wrap: wrap;
        }
        .chart-heading { display: flex; align-items: center; gap: 0.5rem; }
        .chart-title-text { font-size: 0.85rem; font-weight: 700; color: #ffffff; }
        .chart-subtitle-text { font-size: 0.7rem; color: var(--text-muted); }
        .canvas-holder { position: relative; width: 100%; height: 245px; }
        .canvas-holder-sm { height: 205px; }
        canvas { width: 100% !important; height: 100% !important; display: block; }

        .table-wrap { width: 100%; overflow-x: auto; }
        table.dossier-table { width: 100%; border-collapse: collapse; font-size: 0.75rem; text-align: left; }
        table.dossier-table th {
            background: rgba(20, 32, 60, 0.75);
            color: var(--text-secondary);
            font-weight: 700;
            text-transform: uppercase;
            font-size: 0.68rem;
            letter-spacing: 0.05em;
            padding: 0.65rem 0.75rem;
            border-bottom: 1px solid rgba(56, 189, 248, 0.15);
            cursor: pointer;
            user-select: none;
            white-space: nowrap;
        }
        table.dossier-table th:hover { color: var(--cyan); }
        table.dossier-table td { padding: 0.58rem 0.75rem; border-bottom: 1px solid rgba(255, 255, 255, 0.04); color: var(--text-secondary); white-space: nowrap; }
        table.dossier-table tbody tr:hover { background: rgba(30, 48, 88, 0.45); color: #ffffff; }
        .sort-caret { display: inline-block; margin-left: 0.25rem; font-size: 0.65rem; color: var(--cyan); }

        .badge { display: inline-flex; align-items: center; gap: 0.25rem; padding: 0.15rem 0.5rem; border-radius: 4px; font-size: 0.68rem; font-weight: 700; }
        .badge-admit { background: rgba(16, 185, 129, 0.15); color: var(--emerald); border: 1px solid rgba(16, 185, 129, 0.35); }
        .badge-out { background: rgba(148, 163, 184, 0.15); color: #cbd5e1; border: 1px solid rgba(148, 163, 184, 0.25); }
        .badge-sla-good { background: rgba(16, 185, 129, 0.15); color: var(--emerald); }
        .badge-sla-bad { background: rgba(244, 63, 94, 0.15); color: var(--rose); }
        .badge-star { background: rgba(168, 85, 247, 0.15); color: #c084fc; border: 1px solid rgba(168, 85, 247, 0.3); }

        .pagination-bar { display: flex; align-items: center; justify-content: space-between; margin-top: 0.85rem; flex-wrap: wrap; gap: 0.6rem; font-size: 0.72rem; color: var(--text-secondary); }
        .page-ctrl-btns { display: flex; align-items: center; gap: 0.35rem; }
        .page-btn { padding: 0.3rem 0.65rem; border-radius: 6px; background: rgba(20, 32, 60, 0.8); border: 1px solid rgba(56, 189, 248, 0.2); color: var(--text-main); cursor: pointer; font-size: 0.72rem; font-weight: 700; }
        .page-btn:disabled { opacity: 0.35; cursor: not-allowed; }
        .page-btn:not(:disabled):hover { background: rgba(56, 189, 248, 0.25); border-color: var(--cyan); }

        /* ==========================================================================
           TAB 2: GEN 3 SELF-HEALING RAG STUDIO STYLES
           ========================================================================== */
        .rag-shell {
            display: grid;
            grid-template-columns: 350px 1fr;
            gap: 1.15rem;
            align-items: start;
        }
        @media (max-width: 1080px) {
            .rag-shell { grid-template-columns: 1fr; }
        }

        .rag-sidebar {
            display: flex;
            flex-direction: column;
            gap: 0.95rem;
            position: sticky;
            top: 0.85rem;
            max-height: calc(100vh - 1.5rem);
            overflow-y: auto;
            padding-right: 0.15rem;
        }
        @media (max-width: 1080px) {
            .rag-sidebar { position: static; max-height: none; }
        }

        .side-card {
            background: rgba(13, 21, 42, 0.92);
            border: 1px solid rgba(56, 189, 248, 0.18);
            border-radius: 14px;
            padding: 0.95rem;
            display: flex;
            flex-direction: column;
            gap: 0.65rem;
        }
        .side-title {
            font-size: 0.72rem;
            font-weight: 800;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: var(--cyan);
            display: flex;
            align-items: center;
            justify-content: space-between;
        }

        .evo-grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 0.5rem;
        }
        .evo-tile {
            background: rgba(6, 10, 20, 0.75);
            border: 1px solid rgba(56, 189, 248, 0.14);
            border-radius: 10px;
            padding: 0.55rem 0.65rem;
        }
        .evo-val {
            font-size: 1.15rem;
            font-weight: 800;
            color: #ffffff;
        }
        .evo-lbl {
            font-size: 0.63rem;
            font-weight: 700;
            text-transform: uppercase;
            color: var(--text-muted);
        }
        .rrf-bar {
            font-size: 0.69rem;
            color: var(--text-secondary);
            background: rgba(6, 10, 20, 0.65);
            padding: 0.4rem 0.6rem;
            border-radius: 8px;
            border: 1px solid rgba(255, 255, 255, 0.06);
        }

        .engine-pills {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 0.35rem;
        }
        .engine-pill {
            padding: 0.4rem 0.35rem;
            border-radius: 8px;
            font-size: 0.68rem;
            font-weight: 700;
            text-align: center;
            cursor: pointer;
            background: rgba(6, 10, 20, 0.7);
            border: 1px solid rgba(71, 85, 105, 0.45);
            color: var(--text-secondary);
            transition: all 0.15s;
        }
        .engine-pill.active {
            background: linear-gradient(135deg, #0284c7, #7c3aed);
            color: #ffffff;
            border-color: var(--cyan);
        }

        .model-status-list {
            display: flex;
            flex-wrap: wrap;
            gap: 0.32rem;
        }
        .model-chip {
            font-size: 0.64rem;
            font-weight: 700;
            padding: 0.2rem 0.48rem;
            border-radius: 6px;
            border: 1px solid rgba(71, 85, 105, 0.4);
            background: rgba(6, 10, 20, 0.7);
            color: var(--text-muted);
            cursor: pointer;
        }
        .model-chip.ready {
            color: var(--emerald);
            border-color: rgba(16, 185, 129, 0.38);
            background: rgba(16, 185, 129, 0.1);
        }
        .model-chip.selected {
            box-shadow: 0 0 0 1.5px var(--cyan);
            color: #ffffff;
        }

        .slider-row {
            display: flex;
            flex-direction: column;
            gap: 0.25rem;
            font-size: 0.72rem;
            color: var(--text-secondary);
        }
        .slider-row input[type="range"] { width: 100%; accent-color: var(--cyan); }
        .toggle-row {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 0.5rem;
            font-size: 0.72rem;
            color: var(--text-secondary);
            cursor: pointer;
        }

        .vault-list {
            max-height: 215px;
            overflow-y: auto;
            display: flex;
            flex-direction: column;
            gap: 0.35rem;
            padding-right: 0.2rem;
        }
        .vault-item {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 0.4rem;
            padding: 0.35rem 0.5rem;
            border-radius: 7px;
            background: rgba(6, 10, 20, 0.72);
            border: 1px solid rgba(255, 255, 255, 0.05);
            font-size: 0.68rem;
        }
        .vault-name {
            color: #e2e8f0;
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
            max-width: 205px;
        }
        .vault-badge {
            font-size: 0.62rem;
            font-weight: 700;
            padding: 0.1rem 0.4rem;
            border-radius: 5px;
            background: rgba(56, 189, 248, 0.14);
            color: var(--cyan);
            flex-shrink: 0;
        }

        /* Main Chat Workspace */
        .rag-workspace {
            background: rgba(11, 18, 36, 0.92);
            border: 1px solid var(--border-card);
            border-radius: 16px;
            display: flex;
            flex-direction: column;
            min-height: 760px;
            max-height: calc(100vh - 10rem);
            overflow: hidden;
            box-shadow: 0 12px 35px -8px rgba(0, 0, 0, 0.6);
        }
        .rag-topbar {
            padding: 0.85rem 1.15rem;
            border-bottom: 1px solid rgba(56, 189, 248, 0.14);
            display: flex;
            align-items: center;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 0.65rem;
            background: rgba(15, 23, 42, 0.85);
        }
        .rag-status-pill {
            display: inline-flex;
            align-items: center;
            gap: 0.45rem;
            padding: 0.28rem 0.72rem;
            border-radius: 9999px;
            font-size: 0.71rem;
            font-weight: 700;
            background: rgba(56, 189, 248, 0.12);
            color: var(--cyan);
            border: 1px solid rgba(56, 189, 248, 0.28);
        }
        .rag-messages {
            flex: 1;
            overflow-y: auto;
            padding: 1.15rem;
            display: flex;
            flex-direction: column;
            gap: 1rem;
        }

        /* Welcome Prompts */
        .welcome-studio {
            background: linear-gradient(135deg, rgba(14, 165, 233, 0.08), rgba(168, 85, 247, 0.08));
            border: 1px solid rgba(56, 189, 248, 0.22);
            border-radius: 14px;
            padding: 1.25rem;
            display: flex;
            flex-direction: column;
            gap: 0.85rem;
        }
        .welcome-studio h2 {
            font-size: 1.08rem;
            font-weight: 800;
            color: #ffffff;
        }
        .welcome-studio p {
            font-size: 0.8rem;
            color: var(--text-secondary);
        }
        .prompt-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 0.6rem;
        }
        .smart-prompt-btn {
            text-align: left;
            padding: 0.65rem 0.8rem;
            border-radius: 10px;
            background: rgba(15, 23, 42, 0.82);
            border: 1px solid rgba(56, 189, 248, 0.2);
            color: #e2e8f0;
            font-size: 0.75rem;
            cursor: pointer;
            transition: all 0.15s;
            line-height: 1.38;
        }
        .smart-prompt-btn:hover {
            border-color: var(--cyan);
            background: rgba(23, 38, 74, 0.95);
            transform: translateY(-1px);
        }
        .smart-prompt-tag {
            display: block;
            font-size: 0.64rem;
            font-weight: 800;
            text-transform: uppercase;
            color: var(--cyan);
            margin-bottom: 0.2rem;
        }

        /* Chat Bubbles */
        .msg-row { display: flex; flex-direction: column; gap: 0.45rem; }
        .msg-row.user { align-items: flex-end; }
        .msg-bubble-user {
            max-width: 78%;
            background: linear-gradient(135deg, #0284c7, #2563eb);
            color: #ffffff;
            padding: 0.72rem 1rem;
            border-radius: 14px 14px 4px 14px;
            font-size: 0.84rem;
            box-shadow: 0 6px 16px rgba(2, 132, 199, 0.28);
            white-space: pre-wrap;
        }
        .msg-card-assistant {
            width: 100%;
            background: rgba(16, 26, 51, 0.88);
            border: 1px solid rgba(56, 189, 248, 0.2);
            border-radius: 14px;
            padding: 1rem 1.15rem;
            display: flex;
            flex-direction: column;
            gap: 0.65rem;
        }
        .msg-badges-row { display: flex; flex-wrap: wrap; gap: 0.35rem; }
        .gen3-badge {
            font-size: 0.66rem;
            font-weight: 800;
            padding: 0.16rem 0.52rem;
            border-radius: 6px;
            border: 1px solid transparent;
        }
        .b-cyan { background: rgba(56, 189, 248, 0.14); color: #38bdf8; border-color: rgba(56, 189, 248, 0.3); }
        .b-amber { background: rgba(245, 158, 11, 0.15); color: #fbbf24; border-color: rgba(245, 158, 11, 0.3); }
        .b-purple { background: rgba(168, 85, 247, 0.16); color: #d8b4fe; border-color: rgba(168, 85, 247, 0.35); }
        .b-emerald { background: rgba(16, 185, 129, 0.16); color: #34d399; border-color: rgba(16, 185, 129, 0.35); }

        .turn-telemetry-strip {
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 0.5rem;
        }
        @media (max-width: 720px) { .turn-telemetry-strip { grid-template-columns: repeat(2, 1fr); } }
        .turn-tile {
            background: rgba(6, 10, 20, 0.75);
            border: 1px solid rgba(255, 255, 255, 0.07);
            border-radius: 8px;
            padding: 0.42rem 0.6rem;
            text-align: center;
        }
        .turn-tile-val { font-size: 0.92rem; font-weight: 800; color: var(--cyan); }
        .turn-tile-lbl { font-size: 0.6rem; font-weight: 700; text-transform: uppercase; color: var(--text-muted); }

        /* Think Drawer */
        details.think-box {
            background: rgba(124, 58, 237, 0.08);
            border: 1px solid rgba(168, 85, 247, 0.25);
            border-radius: 8px;
            padding: 0.45rem 0.7rem;
            font-size: 0.74rem;
            color: #cbd5e1;
        }
        details.think-box summary {
            cursor: pointer;
            font-weight: 700;
            color: #d8b4fe;
            user-select: none;
        }
        .think-content {
            margin-top: 0.45rem;
            white-space: pre-wrap;
            font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
            font-size: 0.71rem;
            color: #94a3b8;
            max-height: 220px;
            overflow-y: auto;
        }

        /* Rendered Markdown Answer */
        .md-body {
            font-size: 0.86rem;
            color: #f1f5f9;
            line-height: 1.6;
        }
        .md-body h1, .md-body h2, .md-body h3, .md-body h4 {
            color: #ffffff;
            margin: 0.65rem 0 0.35rem 0;
            font-weight: 800;
        }
        .md-body h3 { font-size: 0.98rem; color: var(--cyan); }
        .md-body h4 { font-size: 0.88rem; color: #c084fc; }
        .md-body p { margin: 0.4rem 0; }
        .md-body ul, .md-body ol { margin: 0.4rem 0 0.4rem 1.25rem; }
        .md-body li { margin: 0.2rem 0; }
        .md-body blockquote {
            border-left: 3px solid var(--cyan);
            background: rgba(56, 189, 248, 0.08);
            padding: 0.45rem 0.75rem;
            border-radius: 0 8px 8px 0;
            margin: 0.45rem 0;
            color: #cbd5e1;
        }
        .md-body pre {
            background: #050811;
            border: 1px solid rgba(56, 189, 248, 0.18);
            border-radius: 8px;
            padding: 0.65rem 0.8rem;
            overflow-x: auto;
            font-size: 0.76rem;
            margin: 0.45rem 0;
        }
        .md-body code {
            background: rgba(15, 23, 42, 0.9);
            padding: 0.1rem 0.35rem;
            border-radius: 4px;
            font-size: 0.79rem;
            color: #7dd3fc;
        }
        .md-body pre code { background: transparent; padding: 0; color: #e2e8f0; }
        .md-body table {
            width: 100%;
            border-collapse: collapse;
            margin: 0.55rem 0;
            font-size: 0.76rem;
        }
        .md-body th, .md-body td {
            border: 1px solid rgba(56, 189, 248, 0.2);
            padding: 0.4rem 0.6rem;
            text-align: left;
        }
        .md-body th { background: rgba(20, 32, 60, 0.9); color: var(--cyan); }
        .cite-pill {
            display: inline-block;
            background: rgba(56, 189, 248, 0.14);
            color: #7dd3fc;
            border: 1px solid rgba(56, 189, 248, 0.3);
            padding: 0.05rem 0.4rem;
            border-radius: 5px;
            font-size: 0.72rem;
            font-weight: 700;
        }

        /* Inspector Drawer */
        details.inspector-details {
            background: rgba(6, 10, 20, 0.72);
            border: 1px solid rgba(56, 189, 248, 0.16);
            border-radius: 10px;
            padding: 0.55rem 0.8rem;
            font-size: 0.74rem;
        }
        details.inspector-details summary {
            cursor: pointer;
            font-weight: 700;
            color: var(--cyan);
            user-select: none;
        }
        .inspector-body {
            margin-top: 0.65rem;
            display: flex;
            flex-direction: column;
            gap: 0.6rem;
        }
        .chunk-card {
            background: rgba(15, 23, 42, 0.85);
            border: 1px solid rgba(255, 255, 255, 0.08);
            border-radius: 8px;
            padding: 0.55rem 0.7rem;
        }
        .chunk-meta {
            display: flex;
            flex-wrap: wrap;
            gap: 0.45rem;
            font-size: 0.68rem;
            font-weight: 700;
            color: var(--cyan);
            margin-bottom: 0.35rem;
        }
        .chunk-pre {
            white-space: pre-wrap;
            font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
            font-size: 0.69rem;
            color: #cbd5e1;
            max-height: 150px;
            overflow-y: auto;
        }

        .action-toolbar {
            display: flex;
            flex-wrap: wrap;
            gap: 0.45rem;
            align-items: center;
            padding-top: 0.35rem;
            border-top: 1px solid rgba(255, 255, 255, 0.06);
        }
        .teach-inline-box {
            display: none;
            gap: 0.45rem;
            align-items: center;
            margin-top: 0.4rem;
        }
        .teach-inline-box.open { display: flex; }

        /* Composer */
        .rag-composer {
            padding: 0.85rem 1.15rem;
            border-top: 1px solid rgba(56, 189, 248, 0.16);
            background: rgba(15, 23, 42, 0.92);
            display: flex;
            flex-direction: column;
            gap: 0.5rem;
        }
        .composer-row {
            display: flex;
            gap: 0.6rem;
            align-items: flex-end;
        }
        .composer-input {
            flex: 1;
            resize: none;
            min-height: 46px;
            max-height: 140px;
            background: rgba(6, 10, 20, 0.9);
            border: 1px solid rgba(56, 189, 248, 0.3);
            border-radius: 10px;
            padding: 0.65rem 0.85rem;
            color: #ffffff;
            font-family: inherit;
            font-size: 0.84rem;
            outline: none;
        }
        .composer-input:focus {
            border-color: var(--cyan);
            box-shadow: 0 0 0 2px rgba(56, 189, 248, 0.2);
        }

        /* Native Dialog for Synaptic Memory Vault */
        dialog.memory-dialog {
            margin: auto;
            width: min(780px, 94vw);
            max-height: 82vh;
            background: #0b1224;
            color: #f8fafc;
            border: 1px solid rgba(56, 189, 248, 0.35);
            border-radius: 16px;
            padding: 1.25rem;
            box-shadow: 0 25px 60px rgba(0, 0, 0, 0.75);
        }
        dialog.memory-dialog::backdrop {
            background: rgba(2, 6, 23, 0.78);
            backdrop-filter: blur(4px);
        }

        footer.dossier-footer {
            border-top: 1px solid rgba(255, 255, 255, 0.08);
            padding: 1.1rem 0 0.4rem 0;
            text-align: center;
            font-size: 0.72rem;
            color: var(--text-muted);
        }

        @media print {
            body { background: #ffffff !important; color: #0f172a !important; }
            .dossier-top-strip, .header-actions, .mode-tabs-bar, .slicer-deck, .preset-pills-row, .pagination-bar, .dept-matrix-title, .dept-button-row, #panelRag { display: none !important; }
            #panelAnalytics { display: flex !important; }
            .glass-card, .kpi-card { background: #ffffff !important; border: 1px solid #cbd5e1 !important; color: #0f172a !important; }
            .kpi-metric { color: #0284c7 !important; }
        }
    </style>
</head>
<body>

<div class="dossier-wrapper">
    <!-- Top Classification Strip -->
    <div class="dossier-top-strip">
        <div style="display:flex; align-items:center; gap:0.6rem;">
            <span style="color:#ffffff;">HOSPITAL INTELLIGENCE // HYBRID RAG EDITION</span>
            <span style="color:var(--text-muted);">&bull;</span>
            <span>REPORT ID: HOSP-OPS-RAG-GEN3</span>
        </div>
        <div class="strip-right">
            <div class="strip-badge" id="backendStatusBadge">
                <span class="pulse-dot"></span>
                <span id="backendStatusText">Connecting RAG Engine...</span>
            </div>
            <div class="strip-badge" id="ollamaStatusBadge">
                <span class="pulse-dot"></span>
                <span id="ollamaStatusText">Checking Ollama...</span>
            </div>
        </div>
    </div>

    <!-- Master Header with Tab Switcher -->
    <header class="dossier-header">
        <div class="header-title-group">
            <div class="header-icon-box">
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#ffffff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">
                    <polyline points="22 12 18 12 15 21 9 3 6 12 2 12"></polyline>
                </svg>
            </div>
            <div>
                <h1>Hospital Emergency Operations &amp; Self-Healing RAG Studio</h1>
                <p>Dual-Tab Hybrid Architecture: Interactive Analytics Dossier + Gen 3 Self-Learning &amp; Self-Healing AI</p>
            </div>
        </div>

        <nav class="mode-tabs-bar" aria-label="Dashboard Workspace Tabs">
            <button class="mode-tab-btn active" id="tabBtnAnalytics" onclick="switchTab('analytics')">
                <span>📊 Executive Analytics</span>
                <span class="tab-pill-count" id="tabCohortBadge">1,000 pts</span>
            </button>
            <button class="mode-tab-btn rag-tab" id="tabBtnRag" onclick="switchTab('rag')">
                <span>🧬 Self-Healing RAG Chatbot</span>
                <span class="tab-pill-count" id="tabChunksBadge">Indexing...</span>
            </button>
        </nav>

        <div class="header-actions" id="analyticsHeaderActions">
            <button class="btn btn-purple" onclick="askAiAboutCurrentSlice()" title="Jump to Self-Healing RAG with current active filters">
                🧬 Ask RAG About Slice
            </button>
            <button class="btn btn-pdf" onclick="window.print()">Print / PDF</button>
            <button class="btn btn-cyan" onclick="exportFilteredCSV()">Export CSV</button>
            <button class="btn btn-ghost" onclick="resetAllSlicers()">Reset</button>
        </div>
    </header>

    <!-- ======================================================================
         TAB 1: EXECUTIVE ANALYTICS DASHBOARD
         ====================================================================== -->
    <div id="panelAnalytics" class="tab-panel active">
        <section class="glass-card">
            <div class="dept-matrix-title">
                <span>Select Department Clinic (Click to slice):</span>
                <span id="activeDeptLabel" style="color:var(--cyan); font-weight:700;">Showing All Departments</span>
            </div>
            <div class="dept-button-row" id="deptBtnContainer"></div>

            <div class="slicer-deck">
                <div class="slicer-item">
                    <label class="slicer-label">Search Patient / Clinical Note</label>
                    <div class="search-wrapper">
                        <svg class="search-icon-pos" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                            <circle cx="11" cy="11" r="8"></circle><line x1="21" y1="21" x2="16.65" y2="16.65"></line>
                        </svg>
                        <input type="text" id="filterSearch" class="slicer-input search-input-pad" placeholder="Search ID, Name, Race, or Clinic..." oninput="applyFilters()">
                    </div>
                </div>
                <div class="slicer-item">
                    <label class="slicer-label">Age Cohort</label>
                    <select id="filterAge" class="slicer-select" onchange="applyFilters()">
                        <option value="ALL">All Age Groups (5)</option>
                        <option value="0-17 (Pediatric)">0-17 (Pediatric)</option>
                        <option value="18-35 (Young Adult)">18-35 (Young Adult)</option>
                        <option value="36-50 (Adult)">36-50 (Adult)</option>
                        <option value="51-65 (Middle Age)">51-65 (Middle Age)</option>
                        <option value="65+ (Senior)">65+ (Senior)</option>
                    </select>
                </div>
                <div class="slicer-item">
                    <label class="slicer-label">Gender</label>
                    <select id="filterGender" class="slicer-select" onchange="applyFilters()">
                        <option value="ALL">All Genders</option>
                        <option value="Male">Male</option>
                        <option value="Female">Female</option>
                    </select>
                </div>
                <div class="slicer-item">
                    <label class="slicer-label">Admission Status</label>
                    <select id="filterAdmission" class="slicer-select" onchange="applyFilters()">
                        <option value="ALL">All Outcomes</option>
                        <option value="Admitted">Admitted</option>
                        <option value="Not Admitted">Outpatient</option>
                    </select>
                </div>
                <div class="slicer-item">
                    <label class="slicer-label">Time of Day</label>
                    <select id="filterTimeOfDay" class="slicer-select" onchange="applyFilters()">
                        <option value="ALL">All Times of Day</option>
                        <option value="Morning (6 AM - 12 PM)">Morning (6 AM - 12 PM)</option>
                        <option value="Afternoon (12 PM - 5 PM)">Afternoon (12 PM - 5 PM)</option>
                        <option value="Evening (5 PM - 9 PM)">Evening (5 PM - 9 PM)</option>
                        <option value="Night (9 PM - 6 AM)">Night (9 PM - 6 AM)</option>
                    </select>
                </div>
                <div class="slicer-item">
                    <label class="slicer-label">Fiscal Quarter</label>
                    <select id="filterQuarter" class="slicer-select" onchange="applyFilters()">
                        <option value="ALL">All Quarters</option>
                        <option value="Q1">Q1 (Jan - Mar)</option>
                        <option value="Q2">Q2 (Apr - Jun)</option>
                        <option value="Q3">Q3 (Jul - Sep)</option>
                        <option value="Q4">Q4 (Oct - Dec)</option>
                    </select>
                </div>
            </div>

            <div class="preset-pills-row">
                <span style="font-size:0.68rem; font-weight:800; text-transform:uppercase; color:var(--text-muted); margin-right:0.35rem;">Quick Slicers:</span>
                <span class="preset-pill active" id="pillAll" onclick="setQuickPreset('ALL')">🌟 All Records (1,000)</span>
                <span class="preset-pill" id="pillCritWait" onclick="setQuickPreset('CRIT_WAIT')">🚨 Critical Wait (&gt;30m)</span>
                <span class="preset-pill" id="pillSlaOk" onclick="setQuickPreset('SLA_OK')">✅ SLA Target Met (&le;30m)</span>
                <span class="preset-pill" id="pillAdmitted" onclick="setQuickPreset('ADMITTED')">🏥 Admitted Patients</span>
                <span class="preset-pill" id="pillWalkin" onclick="setQuickPreset('WALKIN')">🚶 Walk-in</span>
                <span class="preset-pill" id="pillBacklog" onclick="setQuickPreset('BACKLOG')">⚡ Severe Backlog (&gt;45m)</span>
                <span class="preset-pill" id="pillSatHigh" onclick="setQuickPreset('SAT_HIGH')">💖 High Sat (8-10)</span>
                <span class="preset-pill" id="pillSatLow" onclick="setQuickPreset('SAT_LOW')">💔 Low Sat (0-4)</span>
                <span class="preset-pill" id="pillPediatric" onclick="setQuickPreset('PEDIATRIC')">👶 Pediatric (0-17)</span>
                <span class="preset-pill" id="pillSenior" onclick="setQuickPreset('SENIOR')">👴 Senior (65+)</span>
            </div>
        </section>

        <!-- 6 KPI Cards -->
        <section class="kpi-grid">
            <div class="kpi-card" style="--accent-color: #38bdf8;">
                <div class="kpi-top-row"><span class="kpi-name">Total Patients</span><div class="kpi-icon-badge">👥</div></div>
                <div class="kpi-metric-row"><span id="kpiTotalPatients" class="kpi-metric">0</span><span class="kpi-metric-sub">pts</span></div>
                <div class="kpi-footer-sub" id="kpiCohortPct">100% of dataset</div>
                <div class="kpi-meter-bg"><div id="barTotal" class="kpi-meter-fill" style="width:100%;"></div></div>
            </div>
            <div class="kpi-card" style="--accent-color: #10b981;">
                <div class="kpi-top-row"><span class="kpi-name">Admitted Patients</span><div class="kpi-icon-badge">🏥</div></div>
                <div class="kpi-metric-row"><span id="kpiAdmittedCount" class="kpi-metric">0</span><span class="kpi-metric-sub" id="kpiAdmitRate">0% rate</span></div>
                <div class="kpi-footer-sub" id="kpiAdmitSub">DAX: Flag=1 Inflow</div>
                <div class="kpi-meter-bg"><div id="barAdmit" class="kpi-meter-fill" style="width:0%;"></div></div>
            </div>
            <div class="kpi-card" style="--accent-color: #f59e0b;">
                <div class="kpi-top-row"><span class="kpi-name">Avg Wait Time</span><div class="kpi-icon-badge">⏱️</div></div>
                <div class="kpi-metric-row"><span id="kpiAvgWait" class="kpi-metric">0</span><span class="kpi-metric-sub">Minutes</span></div>
                <div class="kpi-footer-sub" id="kpiMedianWait">Median: 0m</div>
                <div class="kpi-meter-bg"><div id="barWait" class="kpi-meter-fill" style="width:50%;"></div></div>
            </div>
            <div class="kpi-card" style="--accent-color: #06b6d4;">
                <div class="kpi-top-row"><span class="kpi-name">Attended &le; 30m (SLA)</span><div class="kpi-icon-badge">🛡️</div></div>
                <div class="kpi-metric-row"><span id="kpiSlaPct" class="kpi-metric">0%</span><span class="kpi-metric-sub" id="kpiSlaCount">(0 pts)</span></div>
                <div class="kpi-footer-sub" id="kpiSlaTarget">Target: &ge; 50%</div>
                <div class="kpi-meter-bg"><div id="barSla" class="kpi-meter-fill" style="width:0%;"></div></div>
            </div>
            <div class="kpi-card" style="--accent-color: #f43f5e;">
                <div class="kpi-top-row"><span class="kpi-name">Backlog (&gt;45 Mins)</span><div class="kpi-icon-badge">⚠️</div></div>
                <div class="kpi-metric-row"><span id="kpiBacklogCount" class="kpi-metric">0</span><span class="kpi-metric-sub" id="kpiBacklogPct">0%</span></div>
                <div class="kpi-footer-sub">Critical Operational Risk</div>
                <div class="kpi-meter-bg"><div id="barBacklog" class="kpi-meter-fill" style="width:0%;"></div></div>
            </div>
            <div class="kpi-card" style="--accent-color: #a855f7;">
                <div class="kpi-top-row"><span class="kpi-name">Patient Satisfaction</span><div class="kpi-icon-badge">⭐</div></div>
                <div class="kpi-metric-row"><span id="kpiAvgSat" class="kpi-metric">0.0</span><span class="kpi-metric-sub">/ 10.0</span></div>
                <div class="kpi-footer-sub" id="kpiSurveyResponse">0 surveys (0%)</div>
                <div class="kpi-meter-bg"><div id="barSat" class="kpi-meter-fill" style="width:0%;"></div></div>
            </div>
        </section>

        <!-- Charts Row 1 -->
        <section class="charts-row-top">
            <div class="glass-card">
                <div class="chart-box-header">
                    <div class="chart-heading"><div><div class="chart-title-text">Patient Inflow by Age Bracket</div><div class="chart-subtitle-text">Volume distribution across pediatric, young adult, adult &amp; senior cohorts</div></div></div>
                </div>
                <div class="canvas-holder"><canvas id="canvasAge"></canvas></div>
            </div>
            <div class="glass-card">
                <div class="chart-box-header">
                    <div class="chart-heading"><div><div class="chart-title-text">Clinic Inflow &amp; Admission Breakdown</div><div class="chart-subtitle-text">Total patient visits vs. admitted cohort per medical department</div></div></div>
                </div>
                <div class="canvas-holder"><canvas id="canvasDept"></canvas></div>
            </div>
        </section>

        <!-- Charts Row 2 -->
        <section class="charts-row-bottom">
            <div class="glass-card">
                <div class="chart-box-header"><div class="chart-heading"><div><div class="chart-title-text">Emergency Wait Time SLA Tiers</div><div class="chart-subtitle-text">SLA benchmark (&le;30m target compliance)</div></div></div></div>
                <div class="canvas-holder canvas-holder-sm"><canvas id="canvasWait"></canvas></div>
            </div>
            <div class="glass-card">
                <div class="chart-box-header"><div class="chart-heading"><div><div class="chart-title-text">Demographic Gender Split</div><div class="chart-subtitle-text">Patient cohort demographic proportion</div></div></div></div>
                <div class="canvas-holder canvas-holder-sm"><canvas id="canvasGender"></canvas></div>
            </div>
            <div class="glass-card">
                <div class="chart-box-header"><div class="chart-heading"><div><div class="chart-title-text">Patient Survey Sentiment</div><div class="chart-subtitle-text">Satisfaction tiers (High 8-10, Med 5-7, Low 0-4)</div></div></div></div>
                <div class="canvas-holder canvas-holder-sm"><canvas id="canvasSat"></canvas></div>
            </div>
        </section>

        <!-- Monthly Rollup Table -->
        <section class="glass-card">
            <div class="chart-box-header">
                <div class="chart-heading"><div><div class="chart-title-text">Monthly Operational Rollup &amp; Trend Summary</div><div class="chart-subtitle-text">Month-by-month admissions volume, SLA compliance, and satisfaction</div></div></div>
                <button class="btn btn-ghost btn-sm" onclick="exportMonthlyCSV()">Export Monthly CSV</button>
            </div>
            <div class="table-wrap">
                <table class="dossier-table">
                    <thead>
                        <tr>
                            <th>Month</th><th style="text-align:right;">Total</th><th style="text-align:right;">Admitted</th>
                            <th style="text-align:right;">Admit %</th><th style="text-align:right;">Avg Wait</th>
                            <th style="text-align:right;">SLA &le;30m %</th><th style="text-align:right;">Avg Sat</th>
                            <th style="text-align:right;">Surveys</th>
                        </tr>
                    </thead>
                    <tbody id="monthlyTableBody"></tbody>
                </table>
            </div>
        </section>

        <!-- Patient Ledger -->
        <section class="glass-card">
            <div class="chart-box-header">
                <div class="chart-heading"><div><div class="chart-title-text">Live Filterable Patient Admissions Ledger</div><div class="chart-subtitle-text" id="ledgerCountSub">Showing matched admission records</div></div></div>
                <div style="display:flex; align-items:center; gap:0.5rem;">
                    <span style="font-size:0.7rem; color:var(--text-muted); font-weight:700;">Rows:</span>
                    <select id="pageSizeSelect" class="slicer-select" style="width:72px; padding:0.25rem 0.4rem;" onchange="changePageSize()">
                        <option value="15">15</option><option value="25">25</option><option value="50">50</option><option value="100">100</option>
                    </select>
                </div>
            </div>
            <div class="table-wrap">
                <table class="dossier-table">
                    <thead>
                        <tr>
                            <th onclick="sortTable('Patient_ID')">Patient ID <span id="sort_Patient_ID" class="sort-caret"></span></th>
                            <th onclick="sortTable('Patient_Name')">Patient Name <span id="sort_Patient_Name" class="sort-caret"></span></th>
                            <th onclick="sortTable('Admission_DateTime')">Date/Time <span id="sort_Admission_DateTime" class="sort-caret"></span></th>
                            <th onclick="sortTable('Gender')">Gender <span id="sort_Gender" class="sort-caret"></span></th>
                            <th onclick="sortTable('Age')">Age / Group <span id="sort_Age" class="sort-caret"></span></th>
                            <th onclick="sortTable('Department')">Department <span id="sort_Department" class="sort-caret"></span></th>
                            <th onclick="sortTable('Wait_Time_Minutes')" style="text-align:right;">Wait <span id="sort_Wait_Time_Minutes" class="sort-caret"></span></th>
                            <th onclick="sortTable('Admission_Status')" style="text-align:center;">Status <span id="sort_Admission_Status" class="sort-caret"></span></th>
                            <th onclick="sortTable('Satisfaction_Score')" style="text-align:center;">Satisfaction <span id="sort_Satisfaction_Score" class="sort-caret"></span></th>
                        </tr>
                    </thead>
                    <tbody id="patientTableBody"></tbody>
                </table>
            </div>
            <div class="pagination-bar">
                <div id="pageInfoText">Showing 1 to 15</div>
                <div class="page-ctrl-btns">
                    <button class="page-btn" id="btnFirst" onclick="goToPage(1)">&laquo; First</button>
                    <button class="page-btn" id="btnPrev" onclick="prevPage()">&lsaquo; Prev</button>
                    <span id="pageBadge" style="padding:0.25rem 0.6rem; font-weight:800; color:#ffffff;">Page 1</span>
                    <button class="page-btn" id="btnNext" onclick="nextPage()">Next &rsaquo;</button>
                    <button class="page-btn" id="btnLast" onclick="goToLastPage()">Last &raquo;</button>
                </div>
            </div>
        </section>
    </div>

    <!-- ======================================================================
         TAB 2: GEN 3 SELF-LEARNING & SELF-HEALING RAG CHATBOT STUDIO
         ====================================================================== -->
    <div id="panelRag" class="tab-panel">
        <div class="rag-shell">
            <!-- Left Control Tower Sidebar -->
            <aside class="rag-sidebar">
                <!-- Gen 3 Evolution Telemetry -->
                <div class="side-card">
                    <div class="side-title">
                        <span>🧬 Gen 3 Evolution Telemetry</span>
                        <button class="btn btn-ghost btn-sm" onclick="openMemoryVault()">Vault</button>
                    </div>
                    <div class="evo-grid">
                        <div class="evo-tile"><div class="evo-val" id="evoMemories">0</div><div class="evo-lbl">Synaptic Memories</div></div>
                        <div class="evo-tile"><div class="evo-val" id="evoHeals">0</div><div class="evo-lbl">Healing Rescues</div></div>
                        <div class="evo-tile"><div class="evo-val" id="evoUplift">1.00x</div><div class="evo-lbl">Avg Uplift</div></div>
                        <div class="evo-tile"><div class="evo-val" id="evoGround">0%</div><div class="evo-lbl">Avg Grounded</div></div>
                    </div>
                    <div class="rrf-bar" id="rrfWeightsBar">Adaptive RRF: Dense 1.0 | BM25 1.0 (0 updates)</div>
                </div>

                <!-- AI Engine & Ollama Model Selector -->
                <div class="side-card">
                    <div class="side-title">
                        <span>⚡ AI Engine &amp; Models</span>
                        <button class="btn btn-ghost btn-sm" onclick="refreshBackendHealth()">↻ Sync</button>
                    </div>
                    <div class="engine-pills">
                        <div class="engine-pill active" id="engOllama" onclick="setEngineMode('ollama')">💻 Ollama</div>
                        <div class="engine-pill" id="engGemini" onclick="setEngineMode('gemini')">☁️ Gemini</div>
                        <div class="engine-pill" id="engOffline" onclick="setEngineMode('offline')">⚡ Offline</div>
                    </div>

                    <div id="ollamaControls">
                        <label class="slicer-label">Active Local Model</label>
                        <select id="ollamaModelSelect" class="slicer-select" style="margin-top:0.25rem;" onchange="onModelSelectChange()">
                            <option value="qwen2.5:3b">qwen2.5:3b (Fast 3B)</option>
                            <option value="qwen3:4b">qwen3:4b (Thinking 4B)</option>
                            <option value="qwen3:8b">qwen3:8b (Thinking 8B)</option>
                            <option value="deepseek-r1:8b">deepseek-r1:8b (Reasoning)</option>
                            <option value="qwen3-vl:4b">qwen3-vl:4b (Vision 4B)</option>
                            <option value="qwen3-vl:8b">qwen3-vl:8b (Vision 8B)</option>
                        </select>
                        <div style="margin-top:0.45rem;">
                            <div class="slicer-label" style="margin-bottom:0.25rem;">Target Ollama Fleet Status</div>
                            <div class="model-status-list" id="targetModelsList"></div>
                        </div>
                    </div>

                    <div id="geminiControls" style="display:none; flex-direction:column; gap:0.4rem;">
                        <div>
                            <label class="slicer-label">Gemini Model</label>
                            <select id="geminiModelSelect" class="slicer-select" style="margin-top:0.2rem;">
                                <option value="gemini-2.5-flash">gemini-2.5-flash</option>
                                <option value="gemini-2.0-flash">gemini-2.0-flash</option>
                            </select>
                        </div>
                        <div>
                            <label class="slicer-label">Google Gemini API Key</label>
                            <input type="password" id="geminiApiKey" class="slicer-input" style="margin-top:0.2rem;" placeholder="AIza...">
                        </div>
                    </div>
                </div>

                <!-- Self-Healing Parameters -->
                <div class="side-card">
                    <div class="side-title"><span>🩺 Self-Healing Controls</span></div>
                    <div class="slider-row">
                        <div style="display:flex; justify-content:space-between;"><span>Auto-Heal Threshold</span><strong id="healThreshVal" style="color:var(--cyan);">55%</strong></div>
                        <input type="range" id="healThreshold" min="30" max="85" value="55" oninput="document.getElementById('healThreshVal').textContent=this.value+'%'">
                    </div>
                    <div class="slider-row">
                        <div style="display:flex; justify-content:space-between;"><span>Top-K Parent Passages</span><strong id="topKVal" style="color:var(--cyan);">5</strong></div>
                        <input type="range" id="topKSlider" min="2" max="8" value="5" oninput="document.getElementById('topKVal').textContent=this.value">
                    </div>
                    <label class="toggle-row">
                        <span>Sync Active Tab-1 Cohort Slice</span>
                        <input type="checkbox" id="syncCohortToggle" checked>
                    </label>
                    <label class="toggle-row">
                        <span>Critic Groundedness &amp; Auto-Repair</span>
                        <input type="checkbox" id="enableCriticToggle" checked>
                    </label>
                </div>

                <!-- Auto-Indexed Knowledge Vault -->
                <div class="side-card">
                    <div class="side-title">
                        <span>📚 Auto-Indexed Vault</span>
                        <span id="vaultCountPill" class="vault-badge">0 files</span>
                    </div>
                    <div style="display:flex; gap:0.4rem;">
                        <button class="btn btn-cyan btn-sm" style="flex:1; justify-content:center;" onclick="reindexProject(true)" id="btnReindex">🔄 Re-Index Folder</button>
                        <label class="btn btn-ghost btn-sm" style="flex:1; justify-content:center; cursor:pointer;">
                            📤 Upload File
                            <input type="file" id="ragFileUpload" style="display:none;" accept=".csv,.txt,.md,.json,.py,.pdf" onchange="uploadRagFile(this)">
                        </label>
                    </div>
                    <div class="vault-list" id="vaultFilesList">
                        <div style="font-size:0.72rem; color:var(--text-muted);">Loading indexed project files...</div>
                    </div>
                </div>
            </aside>

            <!-- Right Main Chat Workspace -->
            <main class="rag-workspace">
                <div class="rag-topbar">
                    <div class="rag-status-pill" id="ragPipelineStatus">
                        <span class="pulse-dot"></span>
                        <span id="ragPipelineLabel">Gen 3 Self-Healing Pipeline Ready</span>
                    </div>
                    <div style="display:flex; gap:0.45rem; flex-wrap:wrap;">
                        <button class="btn btn-ghost btn-sm" onclick="exportChatMarkdown()">⬇ Export Chat (.md)</button>
                        <button class="btn btn-ghost btn-sm" onclick="clearChatThread()">🗑 Clear Chat</button>
                    </div>
                </div>

                <div class="rag-messages" id="ragMessagesContainer">
                    <div class="welcome-studio" id="ragWelcomeCard">
                        <h2>🧬 Self-Learning &amp; Self-Healing Hospital RAG Studio</h2>
                        <p>
                            Every valid file in <strong>01. HOSPITAL DATA PROJECT</strong> (cleaned &amp; raw CSVs, Kimball Star Schema tables, DAX formulas, HTML/Streamlit scripts, architectural blueprints, and PDF showdown) is automatically indexed into Parent-Child + Okapi BM25 + 1024-d Dense Vector hybrid storage with confidence-gated query healing and faithfulness critic repair.
                        </p>
                        <div class="prompt-grid">
                            <button class="smart-prompt-btn" onclick="useSmartPrompt(this)">
                                <span class="smart-prompt-tag">📊 Department &amp; SLA Risk</span>
                                Which medical department has the highest average wait time and worst &gt;45m backlog? Compare it to the overall SLA compliance rate.
                            </button>
                            <button class="smart-prompt-btn" onclick="useSmartPrompt(this)">
                                <span class="smart-prompt-tag">🩺 Data Health &amp; Satisfaction</span>
                                What is the patient satisfaction average, how many records are unscored/blank, and how does the dashboard handle missing scores?
                            </button>
                            <button class="smart-prompt-btn" onclick="useSmartPrompt(this)">
                                <span class="smart-prompt-tag">🧱 Star Schema &amp; DAX</span>
                                Explain the Kimball Star Schema tables (Fact &amp; Dim) and key DAX formulas used in the Streamlit Way pipeline.
                            </button>
                            <button class="smart-prompt-btn" onclick="useSmartPrompt(this)">
                                <span class="smart-prompt-tag">🔍 Exact Patient Lookup</span>
                                Look up Patient ID 145-39-5406 (H. Glasspool) and Patient ID 316-34-3057 (X. Methuen) with their wait times and outcomes.
                            </button>
                            <button class="smart-prompt-btn" onclick="useSmartPrompt(this)">
                                <span class="smart-prompt-tag">⚡ HTML vs Streamlit Showdown</span>
                                Compare the HTML Way vs Streamlit Way architectures in this project, including their files and execution pipelines.
                            </button>
                            <button class="smart-prompt-btn" onclick="useSmartPrompt(this)">
                                <span class="smart-prompt-tag">🎯 Active Filtered Cohort</span>
                                Analyze my currently active dashboard cohort slice and highlight wait time, admission rate, and SLA status.
                            </button>
                        </div>
                    </div>
                </div>

                <div class="rag-composer">
                    <div style="display:flex; justify-content:space-between; align-items:center; font-size:0.69rem; color:var(--text-muted); flex-wrap:wrap; gap:0.4rem;">
                        <span id="activeCohortChip">Cohort Sync: Active (1,000 / 1,000 pts)</span>
                        <span>Enter to send &bull; Shift+Enter for newline</span>
                    </div>
                    <div class="composer-row">
                        <textarea id="ragPromptInput" class="composer-input" rows="2" placeholder="Ask anything about hospital admissions, wait times, departments, DAX formulas, Star Schema, or specific Patient IDs..." onkeydown="handleComposerKey(event)"></textarea>
                        <button class="btn btn-purple" id="btnSendRag" style="height:46px; padding:0 1.25rem;" onclick="sendRagQuery()">Send ➤</button>
                    </div>
                </div>
            </main>
        </div>
    </div>

    <footer class="dossier-footer">
        Hospital Emergency &amp; Admissions Operations Intelligence &bull; Hybrid Self-Healing Gen 3 RAG Studio &bull; 01. HOSPITAL DATA PROJECT
    </footer>
</div>

<!-- Synaptic Memory Vault Modal -->
<dialog id="memoryVaultDialog" class="memory-dialog">
    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.85rem; padding-bottom:0.6rem; border-bottom:1px solid rgba(56,189,248,0.2);">
        <div>
            <h3 style="font-size:1rem; font-weight:800; color:#ffffff;">🧠 Gen 3 Synaptic Memory Vault</h3>
            <p style="font-size:0.74rem; color:var(--text-secondary);">Persisted verified Q&amp;A experiences and human teachings stored in SQLite</p>
        </div>
        <div style="display:flex; gap:0.45rem;">
            <button class="btn btn-pdf btn-sm" onclick="clearMemoryVault()">Clear Vault</button>
            <button class="btn btn-ghost btn-sm" onclick="document.getElementById('memoryVaultDialog').close()">Close</button>
        </div>
    </div>
    <div id="memoryVaultList" style="display:flex; flex-direction:column; gap:0.65rem; max-height:58vh; overflow-y:auto;"></div>
</dialog>

<script>
    // ==========================================================================
    // 1. EMBEDDED HOSPITAL DATA & EXECUTIVE ANALYTICS ENGINE (TAB 1)
    // ==========================================================================
    __RAW_PATIENTS_PLACEHOLDER__

    let filteredPatients = [...rawPatients];
    let activeDept = 'ALL';
    let activeQuickPreset = 'ALL';
    let currentPage = 1;
    let pageSize = 15;
    let sortColumn = 'Admission_DateTime';
    let sortAsc = false;
    let latestCohortMetrics = {};

    const API_BASE = (window.location.protocol === 'file:') ? 'http://127.0.0.1:8502' : '';

    function switchTab(tab) {
        const isAnalytics = (tab === 'analytics');
        document.getElementById('tabBtnAnalytics').classList.toggle('active', isAnalytics);
        document.getElementById('tabBtnRag').classList.toggle('active', !isAnalytics);
        document.getElementById('panelAnalytics').classList.toggle('active', isAnalytics);
        document.getElementById('panelRag').classList.toggle('active', !isAnalytics);
        document.getElementById('analyticsHeaderActions').style.display = isAnalytics ? 'flex' : 'none';
        if (isAnalytics) {
            requestAnimationFrame(() => drawAllCharts());
        }
    }

    function askAiAboutCurrentSlice() {
        switchTab('rag');
        document.getElementById('syncCohortToggle').checked = true;
        const input = document.getElementById('ragPromptInput');
        input.value = `Analyze the active filtered cohort (${latestCohortMetrics.total || filteredPatients.length} patients, dept=${activeDept}, preset=${activeQuickPreset}): summarize admission rate, average wait time, SLA compliance, and key bottlenecks.`;
        input.focus();
    }

    function initDepartmentMatrix() {
        const depts = [...new Set(rawPatients.map(p => p.Department))].sort();
        const container = document.getElementById('deptBtnContainer');
        container.innerHTML = '';

        const allBtn = document.createElement('div');
        allBtn.className = 'dept-btn active';
        allBtn.id = 'dept_ALL';
        allBtn.innerHTML = `All Clinics <span class="dept-badge-count">${rawPatients.length}</span>`;
        allBtn.onclick = () => selectDepartment('ALL');
        container.appendChild(allBtn);

        depts.forEach(d => {
            const count = rawPatients.filter(p => p.Department === d).length;
            const btn = document.createElement('div');
            btn.className = 'dept-btn';
            btn.id = 'dept_' + d.replace(/[^a-zA-Z0-9]/g, '_');
            btn.innerHTML = `${d} <span class="dept-badge-count">${count}</span>`;
            btn.onclick = () => selectDepartment(d);
            container.appendChild(btn);
        });
    }

    function selectDepartment(dept) {
        activeDept = dept;
        document.querySelectorAll('.dept-btn').forEach(b => b.classList.remove('active'));
        const targetId = dept === 'ALL' ? 'dept_ALL' : 'dept_' + dept.replace(/[^a-zA-Z0-9]/g, '_');
        const el = document.getElementById(targetId);
        if (el) el.classList.add('active');
        document.getElementById('activeDeptLabel').textContent = dept === 'ALL' ? 'Showing All Departments' : 'Filtered: ' + dept;
        applyFilters();
    }

    function setQuickPreset(preset) {
        activeQuickPreset = preset;
        document.querySelectorAll('.preset-pill').forEach(p => p.classList.remove('active'));
        const pillMap = {
            'ALL': 'pillAll', 'CRIT_WAIT': 'pillCritWait', 'SLA_OK': 'pillSlaOk',
            'ADMITTED': 'pillAdmitted', 'WALKIN': 'pillWalkin', 'BACKLOG': 'pillBacklog',
            'SAT_HIGH': 'pillSatHigh', 'SAT_LOW': 'pillSatLow', 'PEDIATRIC': 'pillPediatric', 'SENIOR': 'pillSenior'
        };
        if (pillMap[preset]) document.getElementById(pillMap[preset]).classList.add('active');
        applyFilters();
    }

    function applyFilters() {
        const search = document.getElementById('filterSearch').value.toLowerCase().trim();
        const ageGroup = document.getElementById('filterAge').value;
        const gender = document.getElementById('filterGender').value;
        const admission = document.getElementById('filterAdmission').value;
        const timeOfDay = document.getElementById('filterTimeOfDay').value;
        const quarter = document.getElementById('filterQuarter').value;

        filteredPatients = rawPatients.filter(p => {
            if (activeQuickPreset === 'CRIT_WAIT' && Number(p.Wait_Time_Minutes) <= 30) return false;
            if (activeQuickPreset === 'SLA_OK' && Number(p.Wait_Time_Minutes) > 30) return false;
            if (activeQuickPreset === 'ADMITTED' && p.Is_Admitted_Flag != 1) return false;
            if (activeQuickPreset === 'WALKIN' && p.Department !== 'No Referral (Walk-in)') return false;
            if (activeQuickPreset === 'BACKLOG' && Number(p.Wait_Time_Minutes) <= 45) return false;
            if (activeQuickPreset === 'SAT_HIGH' && (p.Satisfaction_Score === '' || Number(p.Satisfaction_Score) < 8)) return false;
            if (activeQuickPreset === 'SAT_LOW' && (p.Satisfaction_Score === '' || Number(p.Satisfaction_Score) > 4)) return false;
            if (activeQuickPreset === 'PEDIATRIC' && p.Age_Group !== '0-17 (Pediatric)') return false;
            if (activeQuickPreset === 'SENIOR' && p.Age_Group !== '65+ (Senior)') return false;
            if (activeDept !== 'ALL' && p.Department !== activeDept) return false;

            if (search) {
                const hay = `${p.Patient_ID} ${p.Patient_Name} ${p.Race || ''} ${p.Department}`.toLowerCase();
                if (!hay.includes(search)) return false;
            }
            if (ageGroup !== 'ALL' && p.Age_Group !== ageGroup) return false;
            if (gender !== 'ALL' && p.Gender !== gender) return false;
            if (admission !== 'ALL' && p.Admission_Status !== admission) return false;
            if (timeOfDay !== 'ALL' && p.Time_Of_Day !== timeOfDay) return false;
            if (quarter !== 'ALL' && p.Quarter !== quarter) return false;
            return true;
        });

        currentPage = 1;
        applySorting();
        updateDashboard();
    }

    function resetAllSlicers() {
        document.getElementById('filterSearch').value = '';
        document.getElementById('filterAge').value = 'ALL';
        document.getElementById('filterGender').value = 'ALL';
        document.getElementById('filterAdmission').value = 'ALL';
        document.getElementById('filterTimeOfDay').value = 'ALL';
        document.getElementById('filterQuarter').value = 'ALL';
        activeDept = 'ALL';
        activeQuickPreset = 'ALL';
        document.querySelectorAll('.dept-btn').forEach(b => b.classList.remove('active'));
        document.getElementById('dept_ALL')?.classList.add('active');
        document.getElementById('activeDeptLabel').textContent = 'Showing All Departments';
        document.querySelectorAll('.preset-pill').forEach(p => p.classList.remove('active'));
        document.getElementById('pillAll')?.classList.add('active');
        applyFilters();
    }

    function sortTable(column) {
        if (sortColumn === column) sortAsc = !sortAsc;
        else { sortColumn = column; sortAsc = true; }
        applySorting();
        renderPatientTable();
        updateSortIndicators();
    }

    function applySorting() {
        filteredPatients.sort((a, b) => {
            let valA = a[sortColumn], valB = b[sortColumn];
            if (sortColumn === 'Wait_Time_Minutes' || sortColumn === 'Age' || sortColumn === 'Is_Admitted_Flag') {
                valA = Number(valA) || 0; valB = Number(valB) || 0;
            } else if (sortColumn === 'Satisfaction_Score') {
                valA = valA === '' ? -1 : Number(valA);
                valB = valB === '' ? -1 : Number(valB);
            } else {
                valA = String(valA || '').toLowerCase();
                valB = String(valB || '').toLowerCase();
            }
            if (valA < valB) return sortAsc ? -1 : 1;
            if (valA > valB) return sortAsc ? 1 : -1;
            return 0;
        });
    }

    function updateSortIndicators() {
        document.querySelectorAll('.sort-caret').forEach(el => el.textContent = '');
        const target = document.getElementById('sort_' + sortColumn);
        if (target) target.textContent = sortAsc ? ' ▲' : ' ▼';
    }

    function updateDashboard() {
        renderKPIs();
        drawAllCharts();
        renderMonthlyTable();
        renderPatientTable();
        updateSortIndicators();
    }

    function renderKPIs() {
        const total = filteredPatients.length;
        const fullCount = rawPatients.length;
        const cohortPct = fullCount > 0 ? ((total / fullCount) * 100).toFixed(1) : 0;
        const admitted = filteredPatients.filter(p => p.Is_Admitted_Flag == 1).length;
        const admitRate = total > 0 ? ((admitted / total) * 100).toFixed(1) : 0;
        const waitTimes = filteredPatients.map(p => Number(p.Wait_Time_Minutes));
        const avgWait = total > 0 ? (waitTimes.reduce((a, b) => a + b, 0) / total).toFixed(1) : 0;
        const sortedWait = [...waitTimes].sort((a, b) => a - b);
        const medianWait = total > 0 ? sortedWait[Math.floor(total / 2)] : 0;
        const slaOkCount = filteredPatients.filter(p => Number(p.Wait_Time_Minutes) <= 30).length;
        const slaPct = total > 0 ? ((slaOkCount / total) * 100).toFixed(1) : 0;
        const backlogCount = filteredPatients.filter(p => Number(p.Wait_Time_Minutes) > 45).length;
        const backlogPct = total > 0 ? ((backlogCount / total) * 100).toFixed(1) : 0;
        const scored = filteredPatients.filter(p => p.Satisfaction_Score !== '' && p.Satisfaction_Score !== null);
        const avgSat = scored.length > 0 ? (scored.reduce((a, b) => a + Number(b.Satisfaction_Score), 0) / scored.length).toFixed(1) : 'N/A';
        const responseRate = total > 0 ? ((scored.length / total) * 100).toFixed(0) : 0;

        document.getElementById('kpiTotalPatients').textContent = total.toLocaleString();
        document.getElementById('kpiCohortPct').textContent = `${cohortPct}% of full dataset (${total} / ${fullCount})`;
        document.getElementById('barTotal').style.width = `${cohortPct}%`;
        document.getElementById('kpiAdmittedCount').textContent = admitted.toLocaleString();
        document.getElementById('kpiAdmitRate').textContent = `${admitRate}% rate`;
        document.getElementById('kpiAdmitSub').textContent = `${total - admitted} outpatients (${(100 - admitRate).toFixed(1)}%)`;
        document.getElementById('barAdmit').style.width = `${admitRate}%`;
        document.getElementById('kpiAvgWait').textContent = avgWait;
        document.getElementById('kpiMedianWait').textContent = `Median: ${medianWait}m | Range: ${sortedWait[0] || 0}m - ${sortedWait[sortedWait.length - 1] || 0}m`;
        document.getElementById('barWait').style.width = `${Math.min(100, (avgWait / 60) * 100)}%`;
        document.getElementById('kpiSlaPct').textContent = `${slaPct}%`;
        document.getElementById('kpiSlaCount').textContent = `(${slaOkCount} of ${total})`;
        document.getElementById('kpiSlaTarget').innerHTML = Number(slaPct) >= 50
            ? '<span style="color:var(--emerald);">✔ Meets &ge;50% Target</span>'
            : '<span style="color:var(--rose);">✖ Below &ge;50% Target</span>';
        document.getElementById('barSla').style.width = `${slaPct}%`;
        document.getElementById('kpiBacklogCount').textContent = backlogCount.toLocaleString();
        document.getElementById('kpiBacklogPct').textContent = `${backlogPct}% of cohort`;
        document.getElementById('barBacklog').style.width = `${backlogPct}%`;
        document.getElementById('kpiAvgSat').textContent = avgSat;
        document.getElementById('kpiSurveyResponse').textContent = `${scored.length} surveys (${responseRate}% response)`;
        document.getElementById('barSat').style.width = avgSat !== 'N/A' ? `${Number(avgSat) * 10}%` : '0%';

        document.getElementById('tabCohortBadge').textContent = `${total.toLocaleString()} pts`;
        document.getElementById('activeCohortChip').textContent =
            `Cohort Sync: ${total.toLocaleString()} / ${fullCount.toLocaleString()} pts | Dept: ${activeDept} | Preset: ${activeQuickPreset}`;

        latestCohortMetrics = {
            department: activeDept,
            quick_preset: activeQuickPreset,
            age_group: document.getElementById('filterAge').value,
            gender: document.getElementById('filterGender').value,
            admission_status: document.getElementById('filterAdmission').value,
            time_of_day: document.getElementById('filterTimeOfDay').value,
            quarter: document.getElementById('filterQuarter').value,
            total,
            admitted,
            admission_rate_pct: Number(admitRate),
            avg_wait_min: Number(avgWait),
            median_wait_min: medianWait,
            sla_30m_pct: Number(slaPct),
            backlog_45m_count: backlogCount,
            backlog_45m_pct: Number(backlogPct),
            avg_satisfaction: avgSat,
            scored_surveys: scored.length,
        };
    }

    function setupCanvas(canvasId) {
        const canvas = document.getElementById(canvasId);
        const container = canvas.parentElement;
        const dpr = window.devicePixelRatio || 1;
        const rect = container.getBoundingClientRect();
        if (rect.width === 0 || rect.height === 0) return null;
        canvas.width = rect.width * dpr;
        canvas.height = rect.height * dpr;
        const ctx = canvas.getContext('2d');
        ctx.resetTransform();
        ctx.scale(dpr, dpr);
        return { canvas, ctx, width: rect.width, height: rect.height };
    }

    function drawAllCharts() {
        drawAgeChart();
        drawDeptChart();
        drawWaitChart();
        drawGenderChart();
        drawSatChart();
    }

    function drawAgeChart() {
        const s = setupCanvas('canvasAge'); if (!s) return;
        const { ctx, width, height } = s;
        const ageOrder = ['0-17 (Pediatric)', '18-35 (Young Adult)', '36-50 (Adult)', '51-65 (Middle Age)', '65+ (Senior)'];
        const counts = ageOrder.map(g => filteredPatients.filter(p => p.Age_Group === g).length);
        const maxVal = Math.max(...counts, 1);
        const pad = { top: 25, right: 20, bottom: 45, left: 45 };
        const cW = width - pad.left - pad.right, cH = height - pad.top - pad.bottom;

        ctx.strokeStyle = 'rgba(255,255,255,0.06)';
        for (let i = 0; i <= 4; i++) {
            const y = pad.top + (cH / 4) * i;
            ctx.beginPath(); ctx.moveTo(pad.left, y); ctx.lineTo(width - pad.right, y); ctx.stroke();
            ctx.fillStyle = '#64748b'; ctx.font = '10px sans-serif'; ctx.textAlign = 'right';
            ctx.fillText(Math.round(maxVal - (maxVal / 4) * i), pad.left - 8, y + 3);
        }
        const barW = Math.min(52, (cW / ageOrder.length) * 0.6), step = cW / ageOrder.length;
        ageOrder.forEach((lbl, i) => {
            const c = counts[i], bH = (c / maxVal) * cH;
            const x = pad.left + step * i + (step - barW) / 2, y = pad.top + cH - bH;
            const grad = ctx.createLinearGradient(0, y, 0, y + bH);
            grad.addColorStop(0, '#38bdf8'); grad.addColorStop(1, '#0284c7');
            ctx.fillStyle = grad;
            ctx.beginPath(); ctx.roundRect(x, y, barW, bH, [6, 6, 0, 0]); ctx.fill();
            ctx.fillStyle = '#fff'; ctx.font = 'bold 11px sans-serif'; ctx.textAlign = 'center';
            ctx.fillText(c, x + barW / 2, y - 6);
            ctx.fillStyle = '#94a3b8'; ctx.font = '10px sans-serif';
            ctx.fillText(lbl.split(' ')[0], x + barW / 2, pad.top + cH + 16);
        });
    }

    function drawDeptChart() {
        const s = setupCanvas('canvasDept'); if (!s) return;
        const { ctx, width, height } = s;
        const depts = [...new Set(rawPatients.map(p => p.Department))].sort();
        const stats = depts.map(dept => ({
            dept,
            total: filteredPatients.filter(p => p.Department === dept).length,
            admitted: filteredPatients.filter(p => p.Department === dept && p.Is_Admitted_Flag == 1).length
        })).sort((a, b) => b.total - a.total);
        const maxVal = Math.max(...stats.map(d => d.total), 1);
        const pad = { top: 15, right: 65, bottom: 20, left: 130 };
        const cW = width - pad.left - pad.right, cH = height - pad.top - pad.bottom;
        const rowH = cH / stats.length, barH = Math.min(18, rowH * 0.7);

        stats.forEach((it, idx) => {
            const y = pad.top + rowH * idx + (rowH - barH) / 2;
            const totW = (it.total / maxVal) * cW, admW = (it.admitted / maxVal) * cW;
            ctx.fillStyle = '#cbd5e1'; ctx.font = '10px sans-serif'; ctx.textAlign = 'right';
            ctx.fillText(it.dept.length > 18 ? it.dept.slice(0, 16) + '..' : it.dept, pad.left - 10, y + barH / 2 + 3);
            ctx.fillStyle = 'rgba(56, 189, 248, 0.25)';
            ctx.beginPath(); ctx.roundRect(pad.left, y, Math.max(2, totW), barH, 4); ctx.fill();
            if (admW > 0) {
                ctx.fillStyle = '#10b981';
                ctx.beginPath(); ctx.roundRect(pad.left, y, Math.max(2, admW), barH, 4); ctx.fill();
            }
            ctx.fillStyle = '#94a3b8'; ctx.font = 'bold 10px sans-serif'; ctx.textAlign = 'left';
            ctx.fillText(`${it.total} (${it.admitted} adm)`, pad.left + totW + 6, y + barH / 2 + 3);
        });
    }

    function drawWaitChart() {
        const s = setupCanvas('canvasWait'); if (!s) return;
        const { ctx, width, height } = s;
        const buckets = [
            { label: '0-15m', desc: 'Fast Track', count: 0, color: '#10b981' },
            { label: '16-30m', desc: 'Target Met', count: 0, color: '#0ea5e9' },
            { label: '31-45m', desc: 'Warning', count: 0, color: '#f59e0b' },
            { label: '>45m', desc: 'Breached', count: 0, color: '#f43f5e' }
        ];
        filteredPatients.forEach(p => {
            const w = Number(p.Wait_Time_Minutes);
            if (w <= 15) buckets[0].count++;
            else if (w <= 30) buckets[1].count++;
            else if (w <= 45) buckets[2].count++;
            else buckets[3].count++;
        });
        const maxVal = Math.max(...buckets.map(b => b.count), 1);
        const pad = { top: 20, right: 15, bottom: 40, left: 35 };
        const cW = width - pad.left - pad.right, cH = height - pad.top - pad.bottom;
        const step = cW / buckets.length, barW = Math.min(44, step * 0.65);

        buckets.forEach((b, idx) => {
            const bH = (b.count / maxVal) * cH;
            const x = pad.left + step * idx + (step - barW) / 2, y = pad.top + cH - bH;
            ctx.fillStyle = b.color;
            ctx.beginPath(); ctx.roundRect(x, y, barW, bH, [6, 6, 0, 0]); ctx.fill();
            ctx.fillStyle = '#fff'; ctx.font = 'bold 11px sans-serif'; ctx.textAlign = 'center';
            ctx.fillText(b.count, x + barW / 2, y - 5);
            ctx.fillStyle = '#94a3b8'; ctx.font = '10px sans-serif';
            ctx.fillText(b.label, x + barW / 2, pad.top + cH + 15);
            ctx.fillStyle = '#64748b'; ctx.font = '9px sans-serif';
            ctx.fillText(b.desc, x + barW / 2, pad.top + cH + 28);
        });
    }

    function drawGenderChart() {
        const s = setupCanvas('canvasGender'); if (!s) return;
        const male = filteredPatients.filter(p => p.Gender === 'Male').length;
        const female = filteredPatients.filter(p => p.Gender === 'Female').length;
        drawDonut(s.ctx, s.width, s.height, [
            { label: 'Male', count: male, color: '#38bdf8' },
            { label: 'Female', count: female, color: '#ec4899' }
        ], `${male + female}`, 'Patients');
    }

    function drawSatChart() {
        const s = setupCanvas('canvasSat'); if (!s) return;
        const scored = filteredPatients.filter(p => p.Satisfaction_Score !== '' && p.Satisfaction_Score !== null);
        let high = 0, med = 0, low = 0;
        scored.forEach(p => {
            const v = Number(p.Satisfaction_Score);
            if (v >= 8) high++; else if (v >= 5) med++; else low++;
        });
        drawDonut(s.ctx, s.width, s.height, [
            { label: 'High', count: high, color: '#10b981' },
            { label: 'Med', count: med, color: '#f59e0b' },
            { label: 'Low', count: low, color: '#f43f5e' }
        ], `${scored.length}`, 'Surveys');
    }

    function drawDonut(ctx, width, height, slices, centerText, centerSub) {
        const total = slices.reduce((a, s) => a + s.count, 0) || 1;
        const cx = width / 2, cy = height / 2 - 12;
        const r = Math.max(20, Math.min(cx, cy) - 10), ir = r * 0.62;
        let ang = -Math.PI / 2;
        slices.forEach(sl => {
            const sa = (sl.count / total) * Math.PI * 2;
            ctx.beginPath(); ctx.arc(cx, cy, r, ang, ang + sa); ctx.arc(cx, cy, ir, ang + sa, ang, true);
            ctx.closePath(); ctx.fillStyle = sl.color; ctx.fill(); ang += sa;
        });
        ctx.fillStyle = '#fff'; ctx.font = 'bold 15px sans-serif'; ctx.textAlign = 'center';
        ctx.fillText(centerText, cx, cy + 2);
        ctx.fillStyle = '#94a3b8'; ctx.font = '10px sans-serif';
        ctx.fillText(centerSub, cx, cy + 16);

        const legendY = height - 12, step = width / slices.length;
        slices.forEach((sl, i) => {
            const lx = step * i + step / 2, pct = ((sl.count / total) * 100).toFixed(0);
            ctx.fillStyle = sl.color; ctx.beginPath(); ctx.arc(lx - 22, legendY - 3, 4, 0, Math.PI * 2); ctx.fill();
            ctx.fillStyle = '#cbd5e1'; ctx.font = '10px sans-serif'; ctx.textAlign = 'left';
            ctx.fillText(`${sl.label} (${pct}%)`, lx - 15, legendY);
        });
    }

    function renderMonthlyTable() {
        const map = {};
        filteredPatients.forEach(p => {
            const k = p.Month_Year;
            if (!map[k]) map[k] = { monthYear: k, year: Number(p.Year), monthNum: Number(p.Month_Num), total: 0, admitted: 0, waitSum: 0, within: 0, satSum: 0, satCnt: 0 };
            map[k].total++;
            if (p.Is_Admitted_Flag == 1) map[k].admitted++;
            map[k].waitSum += Number(p.Wait_Time_Minutes);
            if (Number(p.Wait_Time_Minutes) <= 30) map[k].within++;
            if (p.Satisfaction_Score !== '' && p.Satisfaction_Score !== null) {
                map[k].satSum += Number(p.Satisfaction_Score); map[k].satCnt++;
            }
        });
        const months = Object.values(map).sort((a, b) => a.year !== b.year ? a.year - b.year : a.monthNum - b.monthNum);
        const tbody = document.getElementById('monthlyTableBody');
        tbody.innerHTML = '';
        if (!months.length) { tbody.innerHTML = '<tr><td colspan="8" style="text-align:center; padding:1rem;">No matching records</td></tr>'; return; }
        months.forEach(m => {
            const admR = ((m.admitted / m.total) * 100).toFixed(1);
            const avgW = (m.waitSum / m.total).toFixed(1);
            const slaP = ((m.within / m.total) * 100).toFixed(1);
            const avgS = m.satCnt > 0 ? (m.satSum / m.satCnt).toFixed(1) : '-';
            const tr = document.createElement('tr');
            tr.innerHTML = `<td style="font-weight:700;color:#fff;">${m.monthYear}</td><td style="text-align:right;color:#38bdf8;font-weight:700;">${m.total}</td><td style="text-align:right;color:#10b981;font-weight:700;">${m.admitted}</td><td style="text-align:right;">${admR}%</td><td style="text-align:right;color:#f59e0b;">${avgW}m</td><td style="text-align:right;"><span class="badge ${Number(slaP)>=50?'badge-sla-good':'badge-sla-bad'}">${slaP}%</span></td><td style="text-align:right;color:#c084fc;font-weight:700;">${avgS}</td><td style="text-align:right;">${m.satCnt}</td>`;
            tbody.appendChild(tr);
        });
    }

    function renderPatientTable() {
        const tbody = document.getElementById('patientTableBody');
        tbody.innerHTML = '';
        const total = filteredPatients.length, totalPages = Math.ceil(total / pageSize) || 1;
        if (currentPage > totalPages) currentPage = totalPages;
        const start = (currentPage - 1) * pageSize, end = Math.min(start + pageSize, total);
        document.getElementById('ledgerCountSub').textContent = `Displaying ${total.toLocaleString()} matched admissions`;
        document.getElementById('pageInfoText').textContent = `Showing ${total === 0 ? 0 : start + 1} to ${end} of ${total.toLocaleString()} patients`;
        document.getElementById('pageBadge').textContent = `Page ${currentPage} of ${totalPages}`;
        document.getElementById('btnFirst').disabled = currentPage <= 1;
        document.getElementById('btnPrev').disabled = currentPage <= 1;
        document.getElementById('btnNext').disabled = currentPage >= totalPages;
        document.getElementById('btnLast').disabled = currentPage >= totalPages;

        const slice = filteredPatients.slice(start, end);
        if (!slice.length) { tbody.innerHTML = '<tr><td colspan="9" style="text-align:center; padding:1rem;">No matching patients</td></tr>'; return; }
        slice.forEach(p => {
            const adm = p.Is_Admitted_Flag == 1;
            const w = Number(p.Wait_Time_Minutes);
            const wCol = w <= 30 ? '#10b981' : (w <= 45 ? '#f59e0b' : '#f43f5e');
            const sat = (p.Satisfaction_Score !== '' && p.Satisfaction_Score !== null) ? `<span class="badge badge-star">★ ${p.Satisfaction_Score}</span>` : '<span style="color:#64748b;">-</span>';
            const tr = document.createElement('tr');
            tr.innerHTML = `<td style="font-family:monospace;color:#38bdf8;font-weight:700;">${p.Patient_ID}</td><td style="font-weight:700;color:#fff;">${p.Patient_Name}</td><td style="font-size:0.7rem;">${p.Admission_DateTime}</td><td>${p.Gender}</td><td>${p.Age} (${p.Age_Group.split(' ')[0]})</td><td>${p.Department}</td><td style="text-align:right;color:${wCol};font-weight:700;">${w}m</td><td style="text-align:center;">${adm?'<span class="badge badge-admit">Admitted</span>':'<span class="badge badge-out">Outpatient</span>'}</td><td style="text-align:center;">${sat}</td>`;
            tbody.appendChild(tr);
        });
    }

    function prevPage() { if (currentPage > 1) { currentPage--; renderPatientTable(); } }
    function nextPage() { const tp = Math.ceil(filteredPatients.length / pageSize) || 1; if (currentPage < tp) { currentPage++; renderPatientTable(); } }
    function goToPage(p) { currentPage = p; renderPatientTable(); }
    function goToLastPage() { currentPage = Math.ceil(filteredPatients.length / pageSize) || 1; renderPatientTable(); }
    function changePageSize() { pageSize = Number(document.getElementById('pageSizeSelect').value); currentPage = 1; renderPatientTable(); }

    function exportFilteredCSV() {
        if (!filteredPatients.length) return;
        const headers = Object.keys(filteredPatients[0]);
        let csv = headers.join(',') + '\n';
        filteredPatients.forEach(r => {
            csv += headers.map(h => {
                let v = r[h] ?? ''; v = String(v);
                return (v.includes(',') || v.includes('"')) ? `"${v.replace(/"/g, '""')}"` : v;
            }).join(',') + '\n';
        });
        downloadBlob(csv, 'Hospital_Filtered_Patients.csv', 'text/csv');
    }

    function exportMonthlyCSV() {
        const rows = Array.from(document.querySelectorAll('#monthlyTableBody tr'));
        let csv = 'Month,Total,Admitted,Admit_Rate,Avg_Wait,SLA_Pct,Avg_Sat,Surveys\n';
        rows.forEach(r => {
            const c = Array.from(r.querySelectorAll('td')).map(td => td.textContent.trim());
            if (c.length >= 8) csv += `"${c[0]}",${c[1]},${c[2]},"${c[3]}","${c[4]}","${c[5]}","${c[6]}",${c[7]}\n`;
        });
        downloadBlob(csv, 'Hospital_Monthly_Rollup.csv', 'text/csv');
    }

    function downloadBlob(content, filename, type) {
        const blob = new Blob([content], { type: type + ';charset=utf-8;' });
        const a = document.createElement('a');
        a.href = URL.createObjectURL(blob); a.download = filename;
        document.body.appendChild(a); a.click(); document.body.removeChild(a);
        URL.revokeObjectURL(a.href);
    }

    // ==========================================================================
    // 2. GEN 3 SELF-HEALING RAG CLIENT ENGINE (TAB 2)
    // ==========================================================================
    let currentEngineMode = 'ollama';
    let chatHistory = [];
    let isStreaming = false;
    let msgIdCounter = 0;

    function setEngineMode(mode) {
        currentEngineMode = mode;
        document.getElementById('engOllama').classList.toggle('active', mode === 'ollama');
        document.getElementById('engGemini').classList.toggle('active', mode === 'gemini');
        document.getElementById('engOffline').classList.toggle('active', mode === 'offline');
        document.getElementById('ollamaControls').style.display = mode === 'ollama' ? 'block' : 'none';
        document.getElementById('geminiControls').style.display = mode === 'gemini' ? 'flex' : 'none';
    }

    function onModelSelectChange() {
        const sel = document.getElementById('ollamaModelSelect').value;
        document.querySelectorAll('.model-chip').forEach(ch => {
            ch.classList.toggle('selected', ch.dataset.model === sel);
        });
    }

    async function refreshBackendHealth() {
        const bBadge = document.getElementById('backendStatusBadge');
        const bText = document.getElementById('backendStatusText');
        const oBadge = document.getElementById('ollamaStatusBadge');
        const oText = document.getElementById('ollamaStatusText');

        try {
            const resp = await fetch(`${API_BASE}/api/health`);
            if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
            const data = await resp.json();

            bBadge.classList.remove('warn');
            bText.textContent = `RAG Server Online (${data.total_chunks.toLocaleString()} chunks)`;
            document.getElementById('tabChunksBadge').textContent = `${data.total_chunks.toLocaleString()} chunks`;

            if (data.ollama_online) {
                const readyCnt = (data.installed_models || []).length;
                oBadge.classList.remove('warn');
                oText.textContent = `Ollama Ready (${readyCnt} models)`;
            } else {
                oBadge.classList.add('warn');
                oText.textContent = 'Ollama Offline (Offline Fallback Ready)';
            }

            updateMemoryStatsUI(data.memory_stats);
            renderModelSelector(data.target_models || [], data.installed_models || []);
            await loadVaultSources();
        } catch (err) {
            bBadge.classList.add('warn');
            bText.textContent = 'RAG Server Offline (Start rag_server.py)';
            oBadge.classList.add('warn');
            oText.textContent = 'Waiting for Server';
            document.getElementById('tabChunksBadge').textContent = 'Server Offline';
        }
    }

    function updateMemoryStatsUI(stats) {
        if (!stats) return;
        document.getElementById('evoMemories').textContent = stats.total_memories ?? 0;
        document.getElementById('evoHeals').textContent = stats.total_heals ?? 0;
        document.getElementById('evoUplift').textContent = `${stats.avg_enhancement_factor ?? 1.0}x`;
        document.getElementById('evoGround').textContent = `${stats.avg_groundedness ?? 0}%`;
        document.getElementById('rrfWeightsBar').textContent =
            `Adaptive RRF: Dense ${stats.dense_weight ?? 1.0} | BM25 ${stats.bm25_weight ?? 1.0} (${stats.weight_updates ?? 0} updates)`;
    }

    function renderModelSelector(targets, installed) {
        const select = document.getElementById('ollamaModelSelect');
        const prev = select.value;
        const listEl = document.getElementById('targetModelsList');
        listEl.innerHTML = '';

        const knownNames = new Set(targets.map(t => t.name));
        const options = [...targets];
        installed.forEach(m => {
            if (!knownNames.has(m.name) && ![...knownNames].some(k => m.name.startsWith(k))) {
                options.push({ name: m.name, installed: true });
            }
        });

        select.innerHTML = '';
        let firstInstalled = '';
        options.forEach(opt => {
            const o = document.createElement('option');
            o.value = opt.name;
            o.textContent = `${opt.name} ${opt.installed ? '● Ready' : '○ Pending Pull'}`;
            select.appendChild(o);
            if (opt.installed && !firstInstalled) firstInstalled = opt.name;

            const chip = document.createElement('span');
            chip.className = `model-chip ${opt.installed ? 'ready' : ''}`;
            chip.dataset.model = opt.name;
            chip.textContent = opt.installed ? `✓ ${opt.name}` : `⏳ ${opt.name}`;
            chip.onclick = () => {
                select.value = opt.name;
                onModelSelectChange();
            };
            listEl.appendChild(chip);
        });

        if (prev && [...select.options].some(o => o.value === prev)) {
            select.value = prev;
        } else if (firstInstalled) {
            select.value = firstInstalled;
        }
        onModelSelectChange();
    }

    async function loadVaultSources() {
        try {
            const resp = await fetch(`${API_BASE}/api/sources`);
            const data = await resp.json();
            const list = document.getElementById('vaultFilesList');
            document.getElementById('vaultCountPill').textContent = `${data.total_files} files`;
            list.innerHTML = '';
            (data.sources || []).forEach(s => {
                const div = document.createElement('div');
                div.className = 'vault-item';
                div.title = `${s.display_name} (${s.category}) — ${s.chunk_count} child chunks, ${s.parent_count} parent blocks`;
                div.innerHTML = `<span class="vault-name">${escapeHtml(s.display_name)}</span><span class="vault-badge">${s.chunk_count}</span>`;
                list.appendChild(div);
            });
        } catch (e) {}
    }

    async function reindexProject(force) {
        const btn = document.getElementById('btnReindex');
        btn.disabled = true; btn.textContent = '⏳ Indexing...';
        try {
            const resp = await fetch(`${API_BASE}/api/reindex`, {
                method: 'POST', headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ force })
            });
            const data = await resp.json();
            document.getElementById('tabChunksBadge').textContent = `${data.total_chunks.toLocaleString()} chunks`;
            await refreshBackendHealth();
        } finally {
            btn.disabled = false; btn.textContent = '🔄 Re-Index Folder';
        }
    }

    async function uploadRagFile(inputEl) {
        const file = inputEl.files[0];
        if (!file) return;
        const fd = new FormData();
        fd.append('file', file);
        setPipelineStatus('Indexing uploaded document: ' + file.name);
        try {
            const resp = await fetch(`${API_BASE}/api/upload`, { method: 'POST', body: fd });
            const data = await resp.json();
            if (data.ok) {
                setPipelineStatus(`Indexed ${file.name} (${data.total_chunks.toLocaleString()} total chunks)`);
                await refreshBackendHealth();
            }
        } catch (e) {
            setPipelineStatus('Upload failed — verify rag_server.py is running');
        }
        inputEl.value = '';
    }

    function setPipelineStatus(text) {
        document.getElementById('ragPipelineLabel').textContent = text;
    }

    function useSmartPrompt(btn) {
        const clone = btn.cloneNode(true);
        const tag = clone.querySelector('.smart-prompt-tag');
        if (tag) tag.remove();
        document.getElementById('ragPromptInput').value = clone.textContent.trim();
        sendRagQuery();
    }

    function handleComposerKey(e) {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendRagQuery();
        }
    }

    function escapeHtml(str) {
        return String(str || '')
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;')
            .replace(/'/g, '&#39;');
    }

    function splitThinkAndAnswer(rawText) {
        let thinkParts = [];
        let clean = String(rawText || '').replace(/<think>([\s\S]*?)<\/think>/gi, (_, inner) => {
            if (inner.trim()) thinkParts.push(inner.trim());
            return '';
        });
        // Handle streaming unclosed <think>
        const openIdx = clean.indexOf('<think>');
        if (openIdx !== -1) {
            thinkParts.push(clean.slice(openIdx + 7).trim());
            clean = clean.slice(0, openIdx);
        }
        return { thinkText: thinkParts.join('\n---\n'), answerText: clean.trim() };
    }

    function renderMarkdownSafe(mdText) {
        let html = escapeHtml(mdText);

        // Code blocks
        html = html.replace(/```([a-zA-Z0-9_-]*)\n([\s\S]*?)```/g, (_, lang, code) => {
            return `<pre><code>${code}</code></pre>`;
        });

        // Inline code
        html = html.replace(/`([^`\n]+)`/g, '<code>$1</code>');

        // Highlight [Source: ...] inline citations
        html = html.replace(/\[Source:\s*([^\]]+)\]/gi, '<span class="cite-pill">📄 Source: $1</span>');

        // Process line-by-line for headings, tables, blockquotes, lists
        const lines = html.split('\n');
        let out = [];
        let inUl = false, inOl = false, inTable = false;

        function closeLists() {
            if (inUl) { out.push('</ul>'); inUl = false; }
            if (inOl) { out.push('</ol>'); inOl = false; }
        }
        function closeTable() {
            if (inTable) { out.push('</tbody></table>'); inTable = false; }
        }

        for (let i = 0; i < lines.length; i++) {
            let line = lines[i];
            if (line.includes('<pre>')) {
                closeLists(); closeTable();
                out.push(line);
                while (i + 1 < lines.length && !line.includes('</pre>')) {
                    i++; line = lines[i]; out.push(line);
                }
                continue;
            }

            // Markdown table detection
            if (line.trim().startsWith('|') && line.trim().endsWith('|')) {
                closeLists();
                const cells = line.trim().slice(1, -1).split('|').map(c => c.trim());
                if (cells.every(c => /^[-:]+$/.test(c))) continue; // separator row
                if (!inTable) {
                    inTable = true;
                    out.push('<table><thead><tr>' + cells.map(c => `<th>${formatInline(c)}</th>`).join('') + '</tr></thead><tbody>');
                } else {
                    out.push('<tr>' + cells.map(c => `<td>${formatInline(c)}</td>`).join('') + '</tr>');
                }
                continue;
            } else {
                closeTable();
            }

            const hMatch = line.match(/^(#{1,4})\s+(.*)$/);
            if (hMatch) {
                closeLists();
                const lvl = hMatch[1].length;
                out.push(`<h${lvl}>${formatInline(hMatch[2])}</h${lvl}>`);
                continue;
            }

            if (line.startsWith('&gt; ')) {
                closeLists();
                out.push(`<blockquote>${formatInline(line.slice(5))}</blockquote>`);
                continue;
            }

            const ulMatch = line.match(/^[-*]\s+(.*)$/);
            if (ulMatch) {
                if (inOl) { out.push('</ol>'); inOl = false; }
                if (!inUl) { out.push('<ul>'); inUl = true; }
                out.push(`<li>${formatInline(ulMatch[1])}</li>`);
                continue;
            }

            const olMatch = line.match(/^\d+\.\s+(.*)$/);
            if (olMatch) {
                if (inUl) { out.push('</ul>'); inUl = false; }
                if (!inOl) { out.push('<ol>'); inOl = true; }
                out.push(`<li>${formatInline(olMatch[1])}</li>`);
                continue;
            }

            closeLists();
            if (line.trim() === '---') {
                out.push('<hr style="border:none;border-top:1px solid rgba(255,255,255,0.1);margin:0.5rem 0;">');
            } else if (line.trim()) {
                out.push(`<p>${formatInline(line)}</p>`);
            }
        }
        closeLists(); closeTable();
        return out.join('\n');
    }

    function formatInline(s) {
        return s
            .replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>')
            .replace(/\*([^*\n]+)\*/g, '<em>$1</em>');
    }

    async function sendRagQuery(overrideQuery = null, userHint = '', forceHeal = false) {
        if (isStreaming) return;
        const inputEl = document.getElementById('ragPromptInput');
        const query = (overrideQuery !== null ? overrideQuery : inputEl.value).trim();
        if (!query) return;

        if (overrideQuery === null) inputEl.value = '';
        const welcome = document.getElementById('ragWelcomeCard');
        if (welcome) welcome.style.display = 'none';

        const container = document.getElementById('ragMessagesContainer');
        const turnId = ++msgIdCounter;

        // Render user message
        const userWrap = document.createElement('div');
        userWrap.className = 'msg-row user';
        userWrap.innerHTML = `<div class="msg-bubble-user">${escapeHtml(query)}${userHint ? `<div style="font-size:0.7rem;opacity:0.85;margin-top:0.25rem;">🩹 Teaching Hint: ${escapeHtml(userHint)}</div>` : ''}</div>`;
        container.appendChild(userWrap);

        // Render assistant card shell
        const cardWrap = document.createElement('div');
        cardWrap.className = 'msg-row';
        cardWrap.innerHTML = `
            <div class="msg-card-assistant" id="msgCard_${turnId}">
                <div class="msg-badges-row" id="badges_${turnId}">
                    <span class="gen3-badge b-cyan">⏳ Initializing Gen 3 Pipeline...</span>
                </div>
                <div class="turn-telemetry-strip" id="tele_${turnId}" style="display:none;"></div>
                <details class="think-box" id="thinkBox_${turnId}" style="display:none;">
                    <summary>🧠 Model Reasoning Trace (&lt;think&gt;)</summary>
                    <div class="think-content" id="thinkBody_${turnId}"></div>
                </details>
                <div class="md-body" id="answerBody_${turnId}"><span style="color:var(--text-muted);">Retrieving grounded evidence...</span></div>
                <details class="inspector-details" id="inspector_${turnId}" style="display:none;">
                    <summary>🔍 Gen 3 Self-Healing &amp; Precision Inspector</summary>
                    <div class="inspector-body" id="inspectorBody_${turnId}"></div>
                </details>
                <div class="action-toolbar" id="actions_${turnId}" style="display:none;">
                    <button class="btn btn-emerald btn-sm" onclick="verifyTurn(${turnId})">👍 Verify &amp; Learn</button>
                    <button class="btn btn-purple btn-sm" onclick="toggleTeachBox(${turnId})">🩹 Heal / Teach</button>
                    <button class="btn btn-ghost btn-sm" onclick="copyTurn(${turnId}, this)">📋 Copy</button>
                    <button class="btn btn-ghost btn-sm" onclick="editReask(${turnId})">✏️ Edit &amp; Re-ask</button>
                </div>
                <div class="teach-inline-box" id="teachBox_${turnId}">
                    <input type="text" id="teachInput_${turnId}" class="slicer-input" placeholder="Enter corrective hint (e.g. 'Focus on Walk-in >45m backlog')...">
                    <button class="btn btn-purple btn-sm" onclick="submitTeachHeal(${turnId})">Apply &amp; Heal</button>
                </div>
            </div>
        `;
        container.appendChild(cardWrap);
        container.scrollTop = container.scrollHeight;

        const turnState = {
            id: turnId,
            query,
            rawText: '',
            retrieval: null,
            critic: null,
        };
        chatHistory.push(turnState);

        isStreaming = true;
        document.getElementById('btnSendRag').disabled = true;

        const modelName = currentEngineMode === 'ollama'
            ? document.getElementById('ollamaModelSelect').value
            : (currentEngineMode === 'gemini' ? document.getElementById('geminiModelSelect').value : 'offline');

        const payload = {
            query,
            engine_mode: currentEngineMode,
            model_name: modelName,
            api_key: document.getElementById('geminiApiKey').value,
            top_k: Number(document.getElementById('topKSlider').value),
            heal_threshold: Number(document.getElementById('healThreshold').value),
            user_hint: userHint,
            force_heal: forceHeal,
            enable_critic: document.getElementById('enableCriticToggle').checked,
            cohort_context: {
                enabled: document.getElementById('syncCohortToggle').checked,
                ...latestCohortMetrics
            }
        };

        try {
            const resp = await fetch(`${API_BASE}/api/chat`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });
            if (!resp.ok) throw new Error(`HTTP ${resp.status}`);

            const reader = resp.body.getReader();
            const decoder = new TextDecoder();
            let buffer = '';

            while (true) {
                const { value, done } = await reader.read();
                if (done) break;
                buffer += decoder.decode(value, { stream: true });

                let sepIdx;
                while ((sepIdx = buffer.indexOf('\n\n')) !== -1) {
                    const block = buffer.slice(0, sepIdx).trim();
                    buffer = buffer.slice(sepIdx + 2);
                    if (!block) continue;

                    let evName = 'message', evData = '';
                    for (const line of block.split('\n')) {
                        if (line.startsWith('event:')) evName = line.slice(6).trim();
                        else if (line.startsWith('data:')) evData += line.slice(5).trim();
                    }
                    if (!evData) continue;
                    const parsed = JSON.parse(evData);
                    handleSseEvent(turnState, evName, parsed);
                    container.scrollTop = container.scrollHeight;
                }
            }
        } catch (err) {
            document.getElementById(`answerBody_${turnId}`).innerHTML =
                `<div style="color:#fda4af;">❌ <strong>Connection Error:</strong> Could not reach <code>${API_BASE || window.location.origin}/api/chat</code>. Ensure <code>rag_server.py</code> is running (<code>py rag_server.py</code>).</div>`;
            setPipelineStatus('Server unreachable — run py rag_server.py');
        } finally {
            isStreaming = false;
            document.getElementById('btnSendRag').disabled = false;
        }
    }

    function handleSseEvent(turnState, evName, data) {
        const tid = turnState.id;
        if (evName === 'status') {
            setPipelineStatus(data.label || 'Working...');
        } else if (evName === 'retrieval') {
            turnState.retrieval = data;
            renderRetrievalInspector(tid, data);
            updateBadgesAndTelemetry(tid, data, null);
        } else if (evName === 'token') {
            turnState.rawText += data.text || '';
            renderStreamingBody(tid, turnState.rawText);
        } else if (evName === 'replace') {
            turnState.rawText = data.text || '';
            renderStreamingBody(tid, turnState.rawText);
        } else if (evName === 'critic') {
            turnState.critic = data;
            updateBadgesAndTelemetry(tid, turnState.retrieval, data);
            appendCriticToInspector(tid, data);
            if (data.memory_stats) updateMemoryStatsUI(data.memory_stats);
            document.getElementById(`actions_${tid}`).style.display = 'flex';
            setPipelineStatus(`Completed • Groundedness ${data.groundedness}%`);
        } else if (evName === 'done') {
            document.getElementById(`actions_${tid}`).style.display = 'flex';
        }
    }

    function renderStreamingBody(tid, rawText) {
        const { thinkText, answerText } = splitThinkAndAnswer(rawText);
        const thinkBox = document.getElementById(`thinkBox_${tid}`);
        const thinkBody = document.getElementById(`thinkBody_${tid}`);
        if (thinkText) {
            thinkBox.style.display = 'block';
            thinkBody.textContent = thinkText;
        }
        document.getElementById(`answerBody_${tid}`).innerHTML =
            answerText ? renderMarkdownSafe(answerText) : '<span style="color:var(--text-muted);">Thinking...</span>';
    }

    function updateBadgesAndTelemetry(tid, ret, critic) {
        if (!ret) return;
        const tele = ret.telemetry || {};
        const badgesEl = document.getElementById(`badges_${tid}`);
        let bHtml = `
            <span class="gen3-badge b-cyan">Parent-Child Retrieval</span>
            <span class="gen3-badge b-amber">Hybrid Dense + BM25 RRF</span>
        `;
        if (ret.healing_triggered) {
            bHtml += `<span class="gen3-badge b-purple">🩺 Self-Healed (${ret.healing_uplift_delta >= 0 ? '+' : ''}${ret.healing_uplift_delta}%)</span>`;
        }
        if ((ret.recalled_memories || []).length > 0) {
            bHtml += `<span class="gen3-badge b-purple">🧠 Memory Recalled (${ret.recalled_memories[0].recall_similarity}%)</span>`;
        }
        if (critic) {
            bHtml += critic.repaired
                ? `<span class="gen3-badge b-emerald">🛡️ Critic Auto-Repaired (${critic.groundedness}%)</span>`
                : `<span class="gen3-badge b-emerald">🛡️ Groundedness ${critic.groundedness}%</span>`;
            if (critic.auto_saved) {
                bHtml += `<span class="gen3-badge b-cyan">💾 Consolidated</span>`;
            }
        }
        badgesEl.innerHTML = bHtml;

        const teleEl = document.getElementById(`tele_${tid}`);
        teleEl.style.display = 'grid';
        teleEl.innerHTML = `
            <div class="turn-tile"><div class="turn-tile-val">${tele.baseline_avg_score ?? 0}%</div><div class="turn-tile-lbl">Naive Baseline</div></div>
            <div class="turn-tile"><div class="turn-tile-val">${tele.final_avg_score ?? 0}%</div><div class="turn-tile-lbl">Final Precision</div></div>
            <div class="turn-tile"><div class="turn-tile-val" style="color:var(--emerald);">${tele.enhancement_factor ?? 1}x</div><div class="turn-tile-lbl">Uplift (${tele.enhancement_delta >= 0 ? '+' : ''}${tele.enhancement_delta ?? 0}%)</div></div>
            <div class="turn-tile"><div class="turn-tile-val" style="color:#c084fc;">${critic ? critic.groundedness + '%' : '...'}</div><div class="turn-tile-lbl">Critic Grounded</div></div>
        `;
    }

    function renderRetrievalInspector(tid, ret) {
        const ins = document.getElementById(`inspector_${tid}`);
        const body = document.getElementById(`inspectorBody_${tid}`);
        ins.style.display = 'block';
        const tele = ret.telemetry || {};

        let html = `
            <div class="chunk-card">
                <div class="chunk-meta">Pipeline Telemetry (${ret.latency_ms} ms) &bull; ${escapeHtml(tele.reranker_used || '')}</div>
                <div>Initial Top: <strong>${ret.initial_top_score}%</strong> | Initial Avg: <strong>${ret.initial_avg_score}%</strong> | Final Avg: <strong>${tele.final_avg_score}%</strong> | Weights: Dense ${ret.dense_weight}, BM25 ${ret.bm25_weight}</div>
                ${ret.healing_triggered ? `<div style="margin-top:0.35rem; color:#d8b4fe;"><strong>Healing Reason:</strong> ${escapeHtml(ret.healing_reason)}<br><strong>Rewritten/HyDE Queries:</strong> ${(ret.healed_queries || []).map(q => `<code>${escapeHtml(q)}</code>`).join(' &bull; ')}</div>` : ''}
                ${(ret.recalled_memories || []).length ? `<div style="margin-top:0.35rem; color:#93c5fd;"><strong>Recalled Synaptic Memory:</strong> "${escapeHtml(ret.recalled_memories[0].query_text)}" (${ret.recalled_memories[0].recall_similarity}% match)</div>` : ''}
            </div>
        `;

        (ret.chunks || []).forEach((c, idx) => {
            html += `
                <div class="chunk-card">
                    <div class="chunk-meta">
                        <span>#${idx + 1} ${escapeHtml(c.source)} (Page ${c.page})</span>
                        <span>Final: ${c.score}%</span>
                        <span>Dense: ${c.dense_score}%</span>
                        <span>BM25: ${c.bm25_score}%</span>
                        <span>RRF: ${c.rrf_score}%</span>
                    </div>
                    <div style="font-size:0.68rem; color:#94a3b8; margin-bottom:0.25rem;"><strong>Matched Child Clue:</strong> ${escapeHtml(c.child_clue)}</div>
                    <div class="chunk-pre">${escapeHtml(c.parent_text)}</div>
                </div>
            `;
        });
        body.innerHTML = html;
    }

    function appendCriticToInspector(tid, critic) {
        const body = document.getElementById(`inspectorBody_${tid}`);
        const div = document.createElement('div');
        div.className = 'chunk-card';
        div.innerHTML = `
            <div class="chunk-meta">🛡️ Critic Audit Summary (Groundedness: ${critic.groundedness}% ${critic.repaired ? '• AUTO-REPAIRED' : ''})</div>
            <div>${(critic.findings || []).map(f => `• ${escapeHtml(f)}`).join('<br>')}</div>
            ${critic.llm_issue ? `<div style="margin-top:0.25rem; color:#fbbf24;">LLM Critic Note: ${escapeHtml(critic.llm_issue)}</div>` : ''}
        `;
        body.prepend(div);
    }

    async function verifyTurn(tid) {
        const t = chatHistory.find(x => x.id === tid);
        if (!t) return;
        const { answerText } = splitThinkAndAnswer(t.rawText);
        const tele = t.retrieval?.telemetry || {};
        try {
            const resp = await fetch(`${API_BASE}/api/verify`, {
                method: 'POST', headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    query: t.query,
                    answer: answerText || t.rawText,
                    source_refs: t.critic?.source_refs || [],
                    groundedness: t.critic?.groundedness || 90,
                    retrieval_score: tele.top_score || 80,
                    enhancement_factor: tele.enhancement_factor || 1.0,
                    dense_avg: tele.dense_top_avg || 60,
                    bm25_avg: tele.bm25_top_avg || 60,
                    feedback_status: 'user_verified',
                })
            });
            const data = await resp.json();
            if (data.ok) {
                updateMemoryStatsUI(data.memory_stats);
                const badges = document.getElementById(`badges_${tid}`);
                badges.innerHTML += '<span class="gen3-badge b-emerald">👍 User Verified &amp; Learned</span>';
            }
        } catch (e) {}
    }

    function toggleTeachBox(tid) {
        document.getElementById(`teachBox_${tid}`).classList.toggle('open');
    }

    function submitTeachHeal(tid) {
        const t = chatHistory.find(x => x.id === tid);
        if (!t) return;
        const hint = document.getElementById(`teachInput_${tid}`).value.trim();
        if (!hint) return;
        document.getElementById(`teachBox_${tid}`).classList.remove('open');
        sendRagQuery(t.query, hint, true);
    }

    function copyTurn(tid, btn) {
        const t = chatHistory.find(x => x.id === tid);
        if (!t) return;
        const { answerText } = splitThinkAndAnswer(t.rawText);
        navigator.clipboard.writeText(answerText || t.rawText).then(() => {
            const orig = btn.textContent;
            btn.textContent = '✅ Copied!';
            setTimeout(() => { btn.textContent = orig; }, 1500);
        });
    }

    function editReask(tid) {
        const t = chatHistory.find(x => x.id === tid);
        if (!t) return;
        const inp = document.getElementById('ragPromptInput');
        inp.value = t.query;
        inp.focus();
    }

    async function openMemoryVault() {
        const dlg = document.getElementById('memoryVaultDialog');
        const listEl = document.getElementById('memoryVaultList');
        listEl.innerHTML = '<div style="color:var(--text-muted);">Loading memories...</div>';
        dlg.showModal();
        try {
            const resp = await fetch(`${API_BASE}/api/memories`);
            const data = await resp.json();
            updateMemoryStatsUI(data.memory_stats);
            const mems = data.memories || [];
            if (!mems.length) {
                listEl.innerHTML = '<div style="color:var(--text-muted);">No synaptic memories saved yet. Ask questions or click Verify &amp; Learn!</div>';
                return;
            }
            listEl.innerHTML = mems.map(m => `
                <div class="chunk-card">
                    <div class="chunk-meta">
                        <span>${escapeHtml(m.feedback_status)}</span>
                        <span>Grounded: ${m.groundedness_score}%</span>
                        <span>Hits: ${m.hit_count}</span>
                    </div>
                    <div style="font-weight:700; color:#fff; margin-bottom:0.25rem;">Q: ${escapeHtml(m.query_text)}</div>
                    ${m.learned_note ? `<div style="color:#d8b4fe; font-size:0.72rem; margin-bottom:0.25rem;">Teaching: ${escapeHtml(m.learned_note)}</div>` : ''}
                    <div style="font-size:0.74rem; color:#cbd5e1;">${escapeHtml((m.answer_summary || '').slice(0, 340))}...</div>
                </div>
            `).join('');
        } catch (e) {
            listEl.innerHTML = '<div style="color:#fda4af;">Server offline.</div>';
        }
    }

    async function clearMemoryVault() {
        await fetch(`${API_BASE}/api/memories`, { method: 'DELETE' });
        await openMemoryVault();
    }

    function clearChatThread() {
        chatHistory = [];
        const container = document.getElementById('ragMessagesContainer');
        const welcome = document.getElementById('ragWelcomeCard');
        container.innerHTML = '';
        if (welcome) { welcome.style.display = 'flex'; container.appendChild(welcome); }
    }

    function exportChatMarkdown() {
        if (!chatHistory.length) return;
        const md = chatHistory.map((t, i) => {
            const { answerText } = splitThinkAndAnswer(t.rawText);
            const g = t.critic ? `Groundedness: ${t.critic.groundedness}%` : '';
            return `## Turn ${i + 1}: ${t.query}\n*${g}*\n\n${answerText}\n`;
        }).join('\n---\n\n');
        downloadBlob(md, 'Hospital_Self_Healing_RAG_Report.md', 'text/markdown');
    }

    // Resize & Startup
    let resizeTimer;
    window.addEventListener('resize', () => {
        clearTimeout(resizeTimer);
        resizeTimer = setTimeout(() => {
            if (document.getElementById('panelAnalytics').classList.contains('active')) drawAllCharts();
        }, 150);
    });

    document.addEventListener('DOMContentLoaded', () => {
        initDepartmentMatrix();
        applySorting();
        updateDashboard();
        refreshBackendHealth();
    });
</script>
</body>
</html>
"""


def compile_html() -> str:
    payload = load_raw_patients_js()
    rendered = HTML_TEMPLATE.replace("__RAW_PATIENTS_PLACEHOLDER__", payload)
    with open(OUT_HTML, "w", encoding="utf-8") as f:
        f.write(rendered)
    print(f"Compiled Hybrid Dashboard: {OUT_HTML} ({len(rendered):,} bytes)")
    return OUT_HTML


if __name__ == "__main__":
    compile_html()
