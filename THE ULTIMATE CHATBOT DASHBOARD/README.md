# 🧬 Hospital Operations Studio — Hybrid HTML + Gen 3 Self-Healing RAG

A **Dual-Tab Hybrid Analytics & Autonomous RAG Studio** inside
`01. HOSPITAL DATA PROJECT/THE ULTIMATE CHATBOT DASHBOARD/`, uniting:

- **Tab 1 (`📊 Executive Analytics Dashboard`)** — interactive HTML5/Canvas
  Hospital Emergency & Admissions dashboard: Department Matrix, Multi-Field
  Slicers, 10 Quick Presets, 6 KPI Cards, 5 Retina Canvas Charts, Monthly
  Rollup, Paginated Patient Ledger, CSV/PDF Exports.
- **Tab 2 (`🧬 Self-Healing RAG Chatbot (Gen 3)`)** — the self-learning RAG
  engine (`memory_store.py`, `retrieval_engine.py`, `self_healing_core.py`,
  `rag_server.py`) that auto-indexes every valid data file, analytical
  breakdown, Star Schema CSV, DAX doc, Python script and PDF across
  `01. HOSPITAL DATA PROJECT`.

> **Process order:** see [`00. PROJECT PROCESS ORDER.md`](00.%20PROJECT%20PROCESS%20ORDER.md)
> for every file numbered in the exact order it runs.

## Quickstart

From this folder:

```powershell
start_dashboard.bat
```

The launcher finds Python, installs `requirements.txt` if needed, starts the
server, and opens the browser. Manual route:

```powershell
py rag_server.py
```

Then open `http://127.0.0.1:8502`.

## Project Files in Process Order

### Phase A — Build (only when data or UI changes)

| Step | File | Role |
|:---:|---|---|
| 01 | `requirements.txt` | Flask, flask-cors, pypdf. |
| 02 | `compile_hybrid_dashboard.py` | Builds the full 2-tab HTML shell and writes `Hospital_RAG_Dashboard.html`. |
| 03 | `generate_hybrid_dashboard.py` | Re-bakes the 1,000 patient rows from the cleaned CSV into the generated HTML. |
| 04 | `Hospital_RAG_Dashboard.html` | Generated 2-tab UI served at `/`. |

### Phase B — Run (every launch)

| Step | File | Role |
|:---:|---|---|
| 05 | `memory_store.py` | SQLite store: memories, rewrites, telemetry, weights, chunk index. No internal imports. |
| 06 | `retrieval_engine.py` | Imports `memory_store`. Auto-indexes the project and runs dense + BM25 + RRF + re-ranking. |
| 07 | `self_healing_core.py` | Imports both above. Query healing, critic, and Ollama / Gemini / offline streaming. |
| 08 | `rag_server.py` | Imports all three. Flask routes + SSE API, serves the HTML on port 8502. |
| 09 | `start_dashboard.bat` | One-click launcher for step 08. |
| 10 | `rag_memory.db` | Runtime database, created/updated automatically. |
| 11 | `uploads/`, `uploaded_docs/` | Runtime document intake (empty by default). |

### Answer pipeline

1. **Recall** — `memory_store.py` checks `rag_memory.db` for a verified answer.
2. **Search** — `retrieval_engine.py` searches 1,502 chunks across 23 files
   using BM25 + dense vectors + RRF + Stage-2 re-ranking.
3. **Self-Heal** — if confidence is below the threshold (default 55%),
   `self_healing_core.py` expands the query with hospital synonyms / HyDE and
   searches again.
4. **Answer & Critic** — Ollama (default `qwen2.5:3b`), Gemini, or the offline
   fallback streams the answer; the critic verifies numbers and
   `[Source: ...]` citations before saving to memory.

## Key Gen 3 Self-Healing Capabilities

- **Auto-Indexing Project Vault** — scans `01. HOSPITAL DATA PROJECT` (both
  `THE HTML WAY` and `THE STREAMLIT WAY`), computes exact cohort / department /
  SLA / satisfaction fact sheets + Parent-Child row chunks, and watches for
  changes.
- **Hybrid Parent-Child Retrieval** — 1024-d Dense Cosine Embeddings + pure
  Okapi BM25 + Adaptive Weighted RRF + Stage-2 Joint Relevance Re-Ranking.
- **Loop 1 — Confidence-Gated Query Self-Healing** — rewrites low-confidence
  queries with hospital-domain synonyms + LLM Rewriter / HyDE.
- **Loop 2 — Faithfulness Critic & Auto-Repair** — audits every draft for
  inline `[Source: ..., Page: ...]` citations, numeric fidelity, and
  data-health caveats (e.g. 716 unscored satisfaction records).
- **Loop 3 — Persistent Synaptic Memory (`rag_memory.db`)** — consolidates
  verified Q&As, learns query rewrites, and adapts RRF weights via
  `👍 Verify & Learn` and `🩹 Heal / Teach`.
- **Multi-Model Streaming** — local Ollama (`qwen2.5:3b`, `qwen3:4b`,
  `qwen3:8b`, `deepseek-r1:8b`, `qwen3-vl:4b`, `qwen3-vl:8b`), optional Google
  Gemini Cloud API, and a deterministic Grounded Offline fallback.

## Verification Snapshot

| Check | Result |
|---|---|
| Python compile + ruff (F, E9) | PASS |
| Live server + API endpoints | PASS (HTTP 200) |
| SSE chat stream | PASS (`status → retrieval → token → critic → done`) |
| App source files in the index | 0 (self-indexing fixed) |
| Index size | 23 files / 1,502 chunks / 337 parents |
