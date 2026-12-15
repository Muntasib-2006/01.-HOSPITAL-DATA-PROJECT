# =============================================================================
# PROCESS STEP 05 of 11 - Auto-indexing + hybrid retrieval + Stage-2 re-ranking
# =============================================================================
"""
Auto-Indexing Parent-Child + Adaptive Hybrid RRF + Stage-2 Re-Ranking Engine
for THE ULTIMATE CHATBOT DASHBOARD (Gen 3 Self-Healing Edition).

Automatically scans and ingests all valid data, analytical models, scripts,
blueprints, and PDFs inside `01. HOSPITAL DATA PROJECT`, AND computes exact
domain-level analytical summaries from the CSVs so both quantitative KPI
queries and individual Patient_ID lookups are answered with precision.
"""

import csv
import hashlib
import json
import math
import os
import re
import statistics
import threading
import urllib.request
from typing import Any, Dict, List, Optional, Tuple

from memory_store import SelfLearningMemoryStore

try:
    from pypdf import PdfReader
    PYPDF_AVAILABLE = True
except ImportError:
    PYPDF_AVAILABLE = False

EMBED_DIM = 1024
OLLAMA_BASE_URL = "http://127.0.0.1:11434"

# Files/folders to skip during auto-indexing
SKIP_DIR_NAMES = {".git", "__pycache__", "RAG_Chatbot_Dashboard", "charts", ".ipynb_checkpoints"}
VALID_EXTENSIONS = {".csv", ".md", ".txt", ".json", ".py", ".pdf", ".html"}


def is_ollama_online(timeout: float = 0.8) -> bool:
    """Non-blocking proxy-bypassed ping to check local Ollama daemon."""
    try:
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        with opener.open(f"{OLLAMA_BASE_URL}/api/version", timeout=timeout) as resp:
            return resp.status == 200
    except Exception:
        return False


def detect_local_ollama_models(timeout: float = 1.2) -> List[Dict[str, Any]]:
    """Return installed Ollama models with size metadata."""
    try:
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        with opener.open(f"{OLLAMA_BASE_URL}/api/tags", timeout=timeout) as resp:
            if resp.status != 200:
                return []
            data = json.loads(resp.read().decode("utf-8", errors="ignore"))
            models = []
            for m in data.get("models", []):
                name = m.get("name", "")
                low = name.lower()
                if name and not any(bad in low for bad in ["embed", "bge-", "rerank"]):
                    size_gb = round(float(m.get("size", 0)) / (1024 ** 3), 2)
                    models.append({"name": name, "size_gb": size_gb})
            return models
    except Exception:
        return []


def tokenize_text(text: str) -> List[str]:
    """Tokenize into lowercase alphanumeric/hyphenated identifiers for BM25."""
    return re.findall(r"[a-z0-9]+(?:-[a-z0-9]+)*", (text or "").lower())


def compute_local_hash_embedding(text: str, dim: int = EMBED_DIM) -> List[float]:
    """
    Deterministic 1024-d dense vector using signed word + bigram + char-trigram hashing.
    Zero external dependency and instant offline cosine similarity.
    """
    vec = [0.0] * dim
    low = (text or "").lower().strip()
    if not low:
        vec[0] = 1.0
        return vec

    words = tokenize_text(low)
    features: List[Tuple[str, float]] = []
    for w in words:
        features.append(("w:" + w, 2.0))
    for i in range(len(words) - 1):
        features.append(("b:" + words[i] + "_" + words[i + 1], 1.5))
    cleaned = re.sub(r"\s+", " ", low)
    for i in range(max(0, len(cleaned) - 2)):
        features.append(("c:" + cleaned[i : i + 3], 0.6))

    for feat, weight in features:
        digest = hashlib.blake2b(feat.encode("utf-8"), digest_size=8).digest()
        h_int = int.from_bytes(digest, "little")
        idx = h_int % dim
        sign = 1.0 if ((h_int >> 16) & 1) == 0 else -1.0
        vec[idx] += sign * weight

    norm = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [round(v / norm, 5) for v in vec]


def cosine_similarity(v1: List[float], v2: List[float]) -> float:
    return sum(a * b for a, b in zip(v1, v2))


class PureOkapiBM25:
    """Self-contained Okapi BM25 lexical search engine."""

    def __init__(self, corpus: List[List[str]], k1: float = 1.5, b: float = 0.75):
        self.k1 = k1
        self.b = b
        self.corpus_size = len(corpus)
        self.doc_lengths = [len(doc) for doc in corpus]
        self.avg_doc_length = sum(self.doc_lengths) / (self.corpus_size or 1)
        self.doc_freqs: List[Dict[str, int]] = []
        self.idf: Dict[str, float] = {}
        self._initialize(corpus)

    def _initialize(self, corpus: List[List[str]]) -> None:
        df: Dict[str, int] = {}
        for doc in corpus:
            freq: Dict[str, int] = {}
            for word in doc:
                freq[word] = freq.get(word, 0) + 1
            self.doc_freqs.append(freq)
            for word in freq:
                df[word] = df.get(word, 0) + 1
        for word, freq in df.items():
            self.idf[word] = math.log((self.corpus_size - freq + 0.5) / (freq + 0.5) + 1.0)

    def get_scores(self, query: List[str]) -> List[float]:
        scores = [0.0] * self.corpus_size
        for q in query:
            if q not in self.idf:
                continue
            q_idf = self.idf[q]
            for idx, f_dict in enumerate(self.doc_freqs):
                f = f_dict.get(q, 0)
                if f > 0:
                    denom = f + self.k1 * (
                        1 - self.b + self.b * (self.doc_lengths[idx] / (self.avg_doc_length or 1.0))
                    )
                    scores[idx] += q_idf * ((f * (self.k1 + 1)) / denom)
        return scores


# ---------------------------------------------------------
# HOSPITAL ANALYTICAL FACT-SHEET BUILDER + MULTI-FORMAT EXTRACTOR
# ---------------------------------------------------------
def _safe_float(val: Any) -> Optional[float]:
    if val is None or str(val).strip() == "":
        return None
    try:
        return float(val)
    except Exception:
        return None


def _build_csv_analytical_pages(csv_path: str, display_name: str) -> List[Tuple[int, str, Optional[List[str]]]]:
    """
    Convert any CSV into structured analytical summary pages + clean Parent-Child
    row groups so both KPI aggregations and individual ID/name lookups work accurately.
    Returns list of (page_num, parent_text, optional_child_clues).
    """
    with open(csv_path, "r", encoding="utf-8-sig", errors="ignore", newline="") as f:
        reader = csv.DictReader(f)
        headers = reader.fieldnames or []
        rows = list(reader)

    total = len(rows)
    if total == 0:
        return [(1, f"Dataset `{display_name}` is empty. Columns: {', '.join(headers)}", None)]

    pages: List[Tuple[int, str, Optional[List[str]]]] = []
    page_counter = 1

    # Page 1: Dataset Schema & Overview
    schema_lines = [
        f"DATASET OVERVIEW: {display_name}",
        f"Total Rows: {total:,} | Total Columns: {len(headers)}",
        f"Columns: {', '.join(headers)}",
    ]

    # Rich analytics if this is the master hospital admissions dataset
    is_patient_master = {"Patient_ID", "Department", "Wait_Time_Minutes", "Admission_Status"}.issubset(set(headers))
    if is_patient_master:
        admitted = sum(1 for r in rows if str(r.get("Is_Admitted_Flag", "")) == "1" or str(r.get("Admission_Status", "")).lower() == "admitted")
        not_admitted = total - admitted
        admit_rate = round((admitted / total) * 100, 2)

        waits = [_safe_float(r.get("Wait_Time_Minutes")) for r in rows]
        waits_clean = [w for w in waits if w is not None]
        avg_wait = round(sum(waits_clean) / len(waits_clean), 2) if waits_clean else 0.0
        med_wait = round(statistics.median(waits_clean), 2) if waits_clean else 0.0
        min_wait = min(waits_clean) if waits_clean else 0.0
        max_wait = max(waits_clean) if waits_clean else 0.0
        sla_ok = sum(1 for w in waits_clean if w <= 30)
        sla_pct = round((sla_ok / total) * 100, 2)
        backlog = sum(1 for w in waits_clean if w > 45)
        backlog_pct = round((backlog / total) * 100, 2)

        sats = [_safe_float(r.get("Satisfaction_Score")) for r in rows]
        sats_clean = [s for s in sats if s is not None]
        scored_cnt = len(sats_clean)
        unscored_cnt = total - scored_cnt
        avg_sat = round(sum(sats_clean) / scored_cnt, 2) if scored_cnt else 0.0
        sat_high = sum(1 for s in sats_clean if s >= 8)
        sat_med = sum(1 for s in sats_clean if 5 <= s < 8)
        sat_low = sum(1 for s in sats_clean if s <= 4)

        dates = sorted(str(r.get("Admission_Date", "")) for r in rows if r.get("Admission_Date"))
        date_start = dates[0] if dates else "N/A"
        date_end = dates[-1] if dates else "N/A"

        schema_lines.extend(
            [
                f"Date Range: {date_start} to {date_end}",
                f"Admission Outcomes: {admitted} Admitted ({admit_rate}%) vs {not_admitted} Outpatient / Not Admitted ({round(100 - admit_rate, 2)}%)",
                f"Wait Time Metrics: Average = {avg_wait} min | Median = {med_wait} min | Range = {min_wait} to {max_wait} min",
                f"SLA Compliance (Wait <= 30 min): {sla_ok} patients ({sla_pct}%) — Target >= 50%",
                f"Severe Backlog (Wait > 45 min): {backlog} patients ({backlog_pct}%)",
                f"CRITICAL DATA HEALTH NOTE — Patient Satisfaction Completeness: {scored_cnt} scored ({round(scored_cnt/total*100, 1)}%), {unscored_cnt} blank/unscored ({round(unscored_cnt/total*100, 1)}%). Dashboards never impute missing satisfaction scores.",
                f"Rated Satisfaction Breakdown: Average = {avg_sat}/10.0 | High (8-10): {sat_high} | Medium (5-7): {sat_med} | Low (0-4): {sat_low}",
            ]
        )
        if "01. THE STREAMLIT WAY" in csv_path or "THE STREAMLIT WAY" in csv_path:
            schema_lines.append("Note: Full cohort breakdowns & 1,000-row patient records are indexed from THE HTML WAY/1. Cleaned_Hospital_Data.csv (identical cleaned dataset).")
            pages.append((1, "\n".join(schema_lines), None))
            return pages
        pages.append((page_counter, "\n".join(schema_lines), None))
        page_counter += 1

        # Group Breakdowns (Department, Age_Group, Gender, Time_Of_Day, Race, Quarter, Month_Year)
        def summarize_group(col_name: str, title: str) -> str:
            buckets: Dict[str, List[Dict[str, Any]]] = {}
            for r in rows:
                k = str(r.get(col_name, "Unknown") or "Unknown")
                buckets.setdefault(k, []).append(r)
            lines = [f"ANALYTICAL BREAKDOWN BY {title} ({display_name}):"]
            for k, grp in sorted(buckets.items(), key=lambda x: len(x[1]), reverse=True):
                n = len(grp)
                adm = sum(1 for r in grp if str(r.get("Is_Admitted_Flag", "")) == "1")
                adm_p = round(adm / n * 100, 1)
                w_list = [w for w in (_safe_float(r.get("Wait_Time_Minutes")) for r in grp) if w is not None]
                w_avg = round(sum(w_list) / len(w_list), 1) if w_list else 0.0
                sla_n = sum(1 for w in w_list if w <= 30)
                sla_p = round(sla_n / n * 100, 1)
                bk_n = sum(1 for w in w_list if w > 45)
                bk_p = round(bk_n / n * 100, 1)
                s_list = [s for s in (_safe_float(r.get("Satisfaction_Score")) for r in grp) if s is not None]
                s_avg = f"{round(sum(s_list)/len(s_list), 2)} ({len(s_list)} scored)" if s_list else "N/A (0 scored)"
                lines.append(
                    f"- {k}: {n} patients ({round(n/total*100,1)}% share) | Admitted: {adm} ({adm_p}%) | "
                    f"Avg Wait: {w_avg}m | SLA<=30m: {sla_p}% | Backlog>45m: {bk_n} ({bk_p}%) | Avg Satisfaction: {s_avg}"
                )
            return "\n".join(lines)

        for col, label in [
            ("Department", "MEDICAL DEPARTMENT / CLINIC"),
            ("Age_Group", "AGE COHORT"),
            ("Gender", "GENDER"),
            ("Time_Of_Day", "TIME OF DAY"),
            ("Quarter", "FISCAL QUARTER & RACE"),
            ("Month_Year", "MONTHLY OPERATIONAL ROLLUP"),
        ]:
            if col in headers:
                txt = summarize_group(col, label)
                if col == "Quarter" and "Race" in headers:
                    txt += "\n\n" + summarize_group("Race", "PATIENT RACE DEMOGRAPHICS")
                pages.append((page_counter, txt, None))
                page_counter += 1

        # Top extremes summary (longest wait times, highest/lowest satisfaction)
        sorted_by_wait = sorted(rows, key=lambda r: _safe_float(r.get("Wait_Time_Minutes")) or 0.0, reverse=True)
        top_wait_lines = [f"EXTREME WAIT TIME & BACKLOG PATIENTS ({display_name}):"]
        for r in sorted_by_wait[:12]:
            top_wait_lines.append(
                f"- Patient {r.get('Patient_ID')} ({r.get('Patient_Name')}) | Dept: {r.get('Department')} | "
                f"Wait: {r.get('Wait_Time_Minutes')}m | Age: {r.get('Age')} ({r.get('Age_Group')}) | "
                f"Date: {r.get('Admission_DateTime')} | Status: {r.get('Admission_Status')} | Sat: {r.get('Satisfaction_Score') or 'Unscored'}"
            )
        pages.append((page_counter, "\n".join(top_wait_lines), None))
        page_counter += 1

        # Only index row-level patient lookup chunks from the canonical Cleaned CSV to avoid 4x bloat
        if "02. THE HTML WAY" in csv_path or "THE HTML WAY" in csv_path or "3. Cleaned_Hospital_Data.csv" in csv_path:
            if "01. THE STREAMLIT WAY" in csv_path or "THE STREAMLIT WAY" in csv_path:
                return pages  # Avoid duplicate 1,000-row chunks; keep canonical HTML/Streamlit stats
            batch_size = 10
            for start in range(0, total, batch_size):
                batch = rows[start : start + batch_size]
                parent_lines = [f"PATIENT RECORDS BATCH ({start+1}-{start+len(batch)} of {total}) — {display_name}:"]
                child_clues = []
                for r in batch:
                    sat_val = r.get("Satisfaction_Score") if str(r.get("Satisfaction_Score", "")).strip() != "" else "Unscored"
                    rec_str = (
                        f"Admission_ID={r.get('Admission_ID')} | Patient_ID={r.get('Patient_ID')} | Name={r.get('Patient_Name')} | "
                        f"Gender={r.get('Gender')} | Age={r.get('Age')} ({r.get('Age_Group')}) | Race={r.get('Race')} | "
                        f"Department={r.get('Department')} | Date={r.get('Admission_DateTime')} ({r.get('Time_Of_Day')}, {r.get('Quarter')}) | "
                        f"Wait={r.get('Wait_Time_Minutes')}m | Status={r.get('Admission_Status')} | Satisfaction={sat_val}"
                    )
                    parent_lines.append(rec_str)
                    child_clues.append(rec_str)
                pages.append((page_counter, "\n".join(parent_lines), child_clues))
                page_counter += 1
        return pages

    # Generic / Star-Schema Dimension & Fact CSVs
    schema_lines.append("Sample Records (first 15 rows):")
    for r in rows[:15]:
        schema_lines.append(" | ".join(f"{k}={r.get(k, '')}" for k in headers[:12]))
    pages.append((1, "\n".join(schema_lines), None))
    return pages


def extract_file_pages(file_path: str, display_name: str) -> List[Tuple[int, str, Optional[List[str]]]]:
    """Extract clean logical pages from CSV, MD, TXT, JSON, PY, HTML, or PDF."""
    low = file_path.lower()

    if low.endswith(".csv"):
        return _build_csv_analytical_pages(file_path, display_name)

    if low.endswith(".pdf"):
        if not PYPDF_AVAILABLE:
            return [(1, f"PDF Document: {display_name} (pypdf not installed for binary text extraction).", None)]
        pages: List[Tuple[int, str, Optional[List[str]]]] = []
        try:
            reader = PdfReader(file_path)
            for idx, page in enumerate(reader.pages):
                txt = (page.extract_text() or "").strip()
                if len(txt) > 20:
                    pages.append((idx + 1, txt, None))
        except Exception as exc:
            pages.append((1, f"PDF Document {display_name} (read warning: {exc})", None))
        return pages

    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        content = f.read()

    if low.endswith(".html"):
        # Strip massive inline JSON patient array so HTML structural & chart architecture is cleanly indexed
        cleaned_html = re.sub(
            r"const\s+rawPatients\s*=\s*\[.*?\];",
            "const rawPatients = [/* 1,000 Hospital Patient Records Inlined */];",
            content,
            flags=re.DOTALL,
        )
        # Keep meaningful headings, labels, JS functions, and CSS architecture summary
        titles = re.findall(r"<title>(.*?)</title>", cleaned_html, re.IGNORECASE | re.DOTALL)
        funcs = re.findall(r"function\s+([a-zA-Z0-9_]+\s*\([^)]*\))", cleaned_html)
        charts = re.findall(r'chart-title-text">(.*?)<', cleaned_html)
        summary = (
            f"HTML DASHBOARD ARCHITECTURE ({display_name}):\n"
            f"Title: {titles[0].strip() if titles else display_name}\n"
            f"Charts: {', '.join(charts)}\n"
            f"Client-side JS Functions: {', '.join(funcs)}\n"
            f"Architecture: Zero-dependency standalone HTML5/CSS3/Canvas dashboard with client-side Department Matrix, "
            f"Quick Slicer Pills, 6 KPI Cards, 5 Retina Canvas Charts, Monthly Operational Rollup, and Paginated Patient Ledger."
        )
        return [(1, summary, None)]

    if low.endswith(".json"):
        try:
            parsed = json.loads(content)
            pretty = json.dumps(parsed, indent=2)
            return [(1, f"JSON DATA ({display_name}):\n{pretty}", None)]
        except Exception:
            pass

    # Markdown / Text / Python scripts
    sections = [s.strip() for s in re.split(r"={10,}|\n\s*\n\s*\n", content) if s.strip()]
    if not sections and content.strip():
        sections = [content.strip()]

    pages = []
    buf, page_num = "", 1
    for sec in sections:
        if len(buf) + len(sec) > 2000 and buf:
            pages.append((page_num, buf.strip(), None))
            page_num += 1
            buf = sec
        else:
            buf = (buf + "\n\n" + sec).strip()
    if buf:
        pages.append((page_num, buf.strip(), None))
    return pages


def create_parent_child_chunks(
    text: str,
    source_name: str,
    page_num: int,
    custom_children: Optional[List[str]] = None,
) -> List[Dict[str, Any]]:
    """Slice text into parent blocks paired with pinpoint child clues and embeddings."""
    if custom_children:
        parent_id = f"{source_name}_p{page_num}_parent_0_0"
        pairs = []
        for c_idx, child_text in enumerate(custom_children):
            pairs.append(
                {
                    "child_id": f"{parent_id}_child_{c_idx}",
                    "child_text": child_text,
                    "parent_id": parent_id,
                    "parent_text": text,
                    "source": source_name,
                    "page": page_num,
                    "embedding": compute_local_hash_embedding(child_text),
                }
            )
        return pairs

    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    if not paragraphs:
        paragraphs = [text.strip()]

    pairs: List[Dict[str, Any]] = []
    for p_idx, para in enumerate(paragraphs):
        para_slices = [para[i : i + 1100] for i in range(0, len(para), 900)] if len(para) > 1300 else [para]
        for s_idx, parent_text in enumerate(para_slices):
            parent_id = f"{source_name}_p{page_num}_parent_{p_idx}_{s_idx}"
            lines_or_sents = re.split(r"(?<=[.!?])\s+|\n", parent_text)
            child_chunks: List[str] = []
            current = ""
            for s in lines_or_sents:
                s = s.strip()
                if not s:
                    continue
                if len(current) + len(s) < 230:
                    current = (current + " " + s).strip()
                else:
                    if current:
                        child_chunks.append(current)
                    current = s
            if current:
                child_chunks.append(current)
            if not child_chunks:
                child_chunks = [parent_text[i : i + 200] for i in range(0, len(parent_text), 160)]

            for c_idx, child_text in enumerate(child_chunks):
                pairs.append(
                    {
                        "child_id": f"{parent_id}_child_{c_idx}",
                        "child_text": child_text,
                        "parent_id": parent_id,
                        "parent_text": parent_text,
                        "source": source_name,
                        "page": page_num,
                        "embedding": compute_local_hash_embedding(child_text),
                    }
                )
    return pairs


def _compute_joint_heuristic_relevance(query: str, parent_text: str, rrf_norm: float) -> float:
    """Stage-2 joint query-document relevance scorer (coverage + bigrams + codes + RRF prior)."""
    q_toks = [t for t in tokenize_text(query) if len(t) > 1]
    d_toks = tokenize_text(parent_text)
    d_set = set(d_toks)
    if not q_toks or not d_toks:
        return round(rrf_norm, 1)

    stopwords = {
        "what", "when", "where", "which", "who", "how", "is", "are", "the", "and",
        "for", "with", "that", "this", "from", "can", "you", "say", "about", "in",
        "on", "of", "to", "a", "an", "tell", "me", "give", "show",
    }
    core_q = [t for t in q_toks if t not in stopwords] or q_toks
    hits = sum(1 for t in core_q if t in d_set)
    coverage = hits / len(core_q)

    q_bigrams = {f"{q_toks[i]} {q_toks[i+1]}" for i in range(len(q_toks) - 1)}
    d_low = parent_text.lower()
    bigram_hits = sum(1 for bg in q_bigrams if bg in d_low)
    bigram_ratio = (bigram_hits / len(q_bigrams)) if q_bigrams else 0.0

    # Exact identifier / ID / number match bonus (e.g., 145-39-5406, Q1, 30m, 45m)
    codes = re.findall(r"\b(?:[a-z0-9]+-[a-z0-9-]+|\d{2,})\b", query.lower())
    code_bonus = 0.22 if (codes and any(c in d_low for c in codes)) else 0.0

    # Analytical summary boost for aggregate & topic-specific questions
    agg_words = {"highest", "lowest", "average", "avg", "total", "rate", "breakdown", "compare", "summary", "overall", "most", "worst", "best", "all", "missing", "unscored"}
    is_agg_q = bool(set(core_q) & agg_words)
    is_summary_doc = ("ANALYTICAL BREAKDOWN" in parent_text or "DATASET OVERVIEW" in parent_text or "EXTREME WAIT TIME" in parent_text)
    agg_bonus = 0.14 if (is_agg_q and is_summary_doc) else 0.0

    topic_bonus = 0.0
    q_low = query.lower()
    if any(k in q_low for k in ("department", "clinic", "dept")) and "ANALYTICAL BREAKDOWN BY MEDICAL DEPARTMENT" in parent_text:
        topic_bonus = 0.22
    elif any(k in q_low for k in ("age", "pediatric", "senior")) and "ANALYTICAL BREAKDOWN BY AGE COHORT" in parent_text:
        topic_bonus = 0.20
    elif any(k in q_low for k in ("month", "monthly", "trend")) and "ANALYTICAL BREAKDOWN BY MONTHLY" in parent_text:
        topic_bonus = 0.20
    elif any(k in q_low for k in ("gender", "male", "female")) and "ANALYTICAL BREAKDOWN BY GENDER" in parent_text:
        topic_bonus = 0.20
    elif any(k in q_low for k in ("time of day", "morning", "afternoon", "evening", "night")) and "ANALYTICAL BREAKDOWN BY TIME OF DAY" in parent_text:
        topic_bonus = 0.20
    elif any(k in q_low for k in ("satisfaction", "unscored", "completeness", "716")) and "CRITICAL DATA HEALTH NOTE" in parent_text:
        topic_bonus = 0.22

    raw = (0.45 * coverage) + (0.18 * bigram_ratio) + (0.27 * (rrf_norm / 100.0)) + code_bonus + agg_bonus + topic_bonus
    return round(min(99.2, max(5.0, raw * 100.0)), 1)


class HospitalPrecisionRetrievalEngine:
    """
    In-memory + SQLite-backed Parent-Child + Adaptive Hybrid RRF + Stage-2 Re-Ranking Engine.
    Automatically indexes all valid files in the Hospital project root.
    """

    def __init__(self, project_root: str, memory_store: SelfLearningMemoryStore, uploads_dir: str):
        self.project_root = os.path.abspath(project_root)
        self.memory_store = memory_store
        self.uploads_dir = os.path.abspath(uploads_dir)
        os.makedirs(self.uploads_dir, exist_ok=True)

        # Never index this application's own folder (server code, build scripts,
        # dashboard HTML and DB). The old folder was named "RAG_Chatbot_Dashboard",
        # which SKIP_DIR_NAMES still covers, but it was renamed to
        # "THE ULTIMATE CHATBOT DASHBOARD" - so resolve and exclude it by path too.
        self._exclude_dirs: set[str] = set()
        server_dir = os.path.dirname(self.uploads_dir)
        if server_dir and server_dir != self.project_root and server_dir.lower().startswith(
            self.project_root.rstrip(os.sep).lower() + os.sep
        ):
            self._exclude_dirs.add(server_dir)
        # Also exclude sibling chatbot UI folders so app source/HTML never pollutes RAG index.
        for sibling in (
            "03. THE CHATBOT  (UI NORMAL)",
            "04. THE CHATBOT  (UI ADVANCED)",
            "THE ULTIMATE CHATBOT DASHBOARD",
        ):
            sib_path = os.path.abspath(os.path.join(self.project_root, sibling))
            if os.path.isdir(sib_path):
                self._exclude_dirs.add(sib_path)

        self._lock = threading.RLock()
        self._chunks: List[Dict[str, Any]] = []
        self._parents: Dict[str, Dict[str, Any]] = {}
        self._parent_list: List[Dict[str, Any]] = []
        self._bm25: Optional[PureOkapiBM25] = None

        self.auto_index_project(force=False)

    def _discover_valid_files(self) -> List[Tuple[str, str, str]]:
        """Discover all valid data, docs, code, and uploaded files in project_root."""
        discovered: List[Tuple[str, str, str]] = []

        for root, dirs, files in os.walk(self.project_root):
            dirs[:] = [
                d
                for d in sorted(dirs)
                if d not in SKIP_DIR_NAMES
                and os.path.abspath(os.path.join(root, d)) not in self._exclude_dirs
            ]
            for fname in sorted(files):
                ext = os.path.splitext(fname)[1].lower()
                if ext not in VALID_EXTENSIONS:
                    continue
                full_path = os.path.join(root, fname)
                rel = os.path.relpath(full_path, self.project_root).replace("\\", "/")
                if rel.startswith("02. THE HTML WAY/") or rel.startswith("THE HTML WAY/"):
                    cat = "HTML Way"
                elif rel.startswith("01. THE STREAMLIT WAY/") or rel.startswith("THE STREAMLIT WAY/"):
                    cat = "Streamlit Way"
                else:
                    cat = "Project Root"
                discovered.append((full_path, rel, cat))

        if os.path.isdir(self.uploads_dir):
            for fname in sorted(os.listdir(self.uploads_dir)):
                ext = os.path.splitext(fname)[1].lower()
                if ext in VALID_EXTENSIONS:
                    full_path = os.path.join(self.uploads_dir, fname)
                    if os.path.isfile(full_path):
                        discovered.append((full_path, f"Uploaded/{fname}", "Uploaded Docs"))
        return discovered

    def auto_index_project(self, force: bool = False) -> Dict[str, Any]:
        """Scan project_root and index any new/modified files into SQLite + memory."""
        with self._lock:
            manifest = self.memory_store.get_indexed_file_manifest()
            files = self._discover_valid_files()
            valid_paths = {p for p, _, _ in files}
            self.memory_store.remove_missing_files(valid_paths)

            reindexed_count = 0
            for full_path, rel_name, category in files:
                st = os.stat(full_path)
                prev = manifest.get(full_path)
                if (
                    not force
                    and prev is not None
                    and abs(prev["file_mtime"] - st.st_mtime) < 1e-3
                    and prev["file_size"] == st.st_size
                ):
                    continue

                pages = extract_file_pages(full_path, rel_name)
                chunks: List[Dict[str, Any]] = []
                for page_num, ptxt, custom_children in pages:
                    chunks.extend(
                        create_parent_child_chunks(
                            ptxt, rel_name, page_num, custom_children=custom_children
                        )
                    )
                self.memory_store.replace_file_chunks(
                    source_path=full_path,
                    display_name=rel_name,
                    category=category,
                    file_mtime=st.st_mtime,
                    file_size=st.st_size,
                    chunks=chunks,
                )
                reindexed_count += 1

            self._reload_in_memory_index()
            return {
                "total_files": len(files),
                "reindexed_files": reindexed_count,
                "total_chunks": len(self._chunks),
                "total_parents": len(self._parent_list),
            }

    def index_uploaded_bytes(self, filename: str, raw_bytes: bytes) -> Dict[str, Any]:
        """Save an uploaded document to uploads_dir and immediately index it."""
        safe_name = os.path.basename(filename).strip()
        target = os.path.join(self.uploads_dir, safe_name)
        with open(target, "wb") as f:
            f.write(raw_bytes)
        stats = self.auto_index_project(force=False)
        return {"filename": safe_name, **stats}

    def _reload_in_memory_index(self) -> None:
        self._chunks = self.memory_store.load_all_chunks()
        parents: Dict[str, Dict[str, Any]] = {}
        for c in self._chunks:
            pid = c["parent_id"]
            if pid not in parents:
                parents[pid] = {
                    "parent_id": pid,
                    "parent_text": c["parent_text"],
                    "source": c["source"],
                    "category": c["category"],
                    "page": c["page"],
                    "child_clues": [c["child_text"]],
                }
            else:
                parents[pid]["child_clues"].append(c["child_text"])

        self._parents = parents
        self._parent_list = list(parents.values())
        tokenized_corpus = [tokenize_text(p["parent_text"]) for p in self._parent_list]
        self._bm25 = PureOkapiBM25(tokenized_corpus) if tokenized_corpus else None

    def total_chunks(self) -> int:
        return len(self._chunks)

    def get_sources_summary(self) -> List[Dict[str, Any]]:
        manifest = self.memory_store.get_indexed_file_manifest()
        return list(manifest.values())

    def retrieve(
        self,
        original_query: str,
        top_k: int = 5,
        query_variations: Optional[List[str]] = None,
        dense_weight: float = 1.0,
        bm25_weight: float = 1.0,
    ) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], Dict[str, Any]]:
        """
        Execute Parent-Child + Weighted RRF + Stage-2 Joint Relevance Re-Ranking.
        Returns (top_results, all_candidates, telemetry).
        """
        with self._lock:
            if not self._parent_list:
                return [], [], {
                    "baseline_avg_score": 0.0,
                    "final_avg_score": 0.0,
                    "top_score": 0.0,
                    "dense_top_avg": 0.0,
                    "bm25_top_avg": 0.0,
                    "enhancement_delta": 0.0,
                    "enhancement_factor": 1.0,
                    "reranker_used": "None",
                    "queries_executed": [],
                }

            queries = [original_query] + [
                q for q in (query_variations or []) if q and q.strip() != original_query.strip()
            ]

            # 1. Dense Cosine Search across child clues
            dense_scores_map: Dict[str, float] = {}
            baseline_dense_top_scores: List[float] = []
            dense_rank_lists: List[List[str]] = []
            child_clue_matched: Dict[str, Tuple[str, float]] = {}

            for q_idx, q_str in enumerate(queries):
                q_emb = compute_local_hash_embedding(q_str)
                scored_children: List[Tuple[Dict[str, Any], float]] = []
                for ch in self._chunks:
                    sim = max(0.0, cosine_similarity(q_emb, ch["embedding"])) * 100.0
                    scored_children.append((ch, round(sim, 1)))
                scored_children.sort(key=lambda x: x[1], reverse=True)

                q_ranking: List[str] = []
                for ch, pct in scored_children[:40]:
                    pid = ch["parent_id"]
                    if q_idx == 0 and len(baseline_dense_top_scores) < top_k and pid not in q_ranking:
                        baseline_dense_top_scores.append(pct)
                    if pid not in q_ranking:
                        q_ranking.append(pid)
                    if pct > dense_scores_map.get(pid, -1.0):
                        dense_scores_map[pid] = pct
                        child_clue_matched[pid] = (ch["child_text"], pct)
                if q_ranking:
                    dense_rank_lists.append(q_ranking[:25])

            baseline_avg = round(
                sum(baseline_dense_top_scores) / max(len(baseline_dense_top_scores), 1), 1
            )

            # 2. Okapi BM25 Lexical Search across parent blocks
            bm25_scores_map: Dict[str, float] = {}
            bm25_rank_lists: List[List[str]] = []

            if self._bm25 is not None:
                for q_str in queries:
                    q_tokens = tokenize_text(q_str)
                    raw_scores = self._bm25.get_scores(q_tokens)
                    max_raw = max(raw_scores) if raw_scores and max(raw_scores) > 0 else 1.0
                    scored_pairs = sorted(
                        zip(self._parent_list, raw_scores), key=lambda x: x[1], reverse=True
                    )
                    bm25_rank: List[str] = []
                    for p_obj, sc in scored_pairs[:25]:
                        norm_bm25 = round((float(sc) / float(max_raw)) * 100.0, 1) if max_raw > 0 else 0.0
                        pid = p_obj["parent_id"]
                        if norm_bm25 > bm25_scores_map.get(pid, -1.0):
                            bm25_scores_map[pid] = norm_bm25
                        if sc > 0.05:
                            bm25_rank.append(pid)
                    if bm25_rank:
                        bm25_rank_lists.append(bm25_rank)

            # 3. Adaptive Weighted Reciprocal Rank Fusion (RRF)
            rrf_k = 60
            rrf_scores: Dict[str, float] = {}
            for d_list in dense_rank_lists:
                for rank, pid in enumerate(d_list):
                    rrf_scores[pid] = rrf_scores.get(pid, 0.0) + (dense_weight / (rrf_k + rank + 1))
            for b_list in bm25_rank_lists:
                for rank, pid in enumerate(b_list):
                    rrf_scores[pid] = rrf_scores.get(pid, 0.0) + (bm25_weight / (rrf_k + rank + 1))

            fused_ids = sorted(rrf_scores.keys(), key=lambda pid: rrf_scores[pid], reverse=True)[:18]
            if not fused_ids:
                fused_ids = [p["parent_id"] for p in self._parent_list[:15]]

            candidate_items = [self._parents[pid] for pid in fused_ids if pid in self._parents]
            max_rrf = max(rrf_scores.values()) if rrf_scores else 1.0

            # 4. Stage-2 Joint Attention Heuristic Re-Ranking
            scored_final: List[Dict[str, Any]] = []
            reranker_used = "Joint Attention Heuristic + Adaptive RRF"
            for c in candidate_items:
                pid = c["parent_id"]
                d_sc = dense_scores_map.get(pid, 0.0)
                b_sc = bm25_scores_map.get(pid, 0.0)
                r_sc = round((rrf_scores.get(pid, 0.0) / (max_rrf or 1.0)) * 100.0, 1)
                joint_best = max(
                    _compute_joint_heuristic_relevance(qv, c["parent_text"], r_sc) for qv in queries
                )
                scored_final.append(
                    {
                        "item": c,
                        "score": joint_best,
                        "dense_score": d_sc,
                        "bm25_score": b_sc,
                        "rrf_score": r_sc,
                        "rerank_score": joint_best,
                        "chunk_delta": round(joint_best - d_sc, 1),
                        "method": reranker_used,
                        "child_clue": child_clue_matched.get(pid, (c["child_clues"][0], d_sc)),
                    }
                )

            scored_final.sort(key=lambda x: x["score"], reverse=True)
            top_results = scored_final[:top_k]

            if top_results:
                final_avg = round(sum(r["score"] for r in top_results) / len(top_results), 1)
                dense_top_avg = round(sum(r["dense_score"] for r in top_results) / len(top_results), 1)
                bm25_top_avg = round(sum(r["bm25_score"] for r in top_results) / len(top_results), 1)
                top_score = top_results[0]["score"]
            else:
                final_avg = dense_top_avg = bm25_top_avg = top_score = 0.0

            enh_delta = round(final_avg - baseline_avg, 1)
            enh_factor = round(max(final_avg, 1.0) / max(baseline_avg, 1.0), 2)

            telemetry = {
                "baseline_avg_score": baseline_avg,
                "final_avg_score": final_avg,
                "top_score": top_score,
                "dense_top_avg": dense_top_avg,
                "bm25_top_avg": bm25_top_avg,
                "enhancement_delta": enh_delta,
                "enhancement_factor": enh_factor,
                "reranker_used": reranker_used,
                "queries_executed": queries,
            }
            return top_results, scored_final, telemetry
