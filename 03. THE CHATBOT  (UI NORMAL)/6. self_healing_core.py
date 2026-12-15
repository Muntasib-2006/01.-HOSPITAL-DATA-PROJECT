# =============================================================================
# PROCESS STEP 06 of 11 - Query self-healing, faithfulness critic & LLM streaming
# =============================================================================
"""
Gen 3 Autonomous Self-Healing & Self-Learning RAG Core
for Hospital Operations & Hybrid Analytics Dashboard.

Orchestrates:
1. Pre-Retrieval Synaptic Memory Recall & Learned Query Reuse
2. Confidence-Gated Query Self-Healing (Domain Synonym Expander + LLM Rewriter + HyDE)
3. Groundedness & Safety Critic with Autonomous Auto-Repair Loop
4. Experience Consolidation & Adaptive RRF Weight Learning
5. Streaming Local Ollama + Optional Google Gemini + Zero-Failure Offline Grounded Fallback
"""

import json
import re
import time
import urllib.error
import urllib.request
from typing import Any, Dict, Generator, List, Optional, Tuple

from memory_store import SelfLearningMemoryStore
from retrieval_engine import (
    OLLAMA_BASE_URL,
    HospitalPrecisionRetrievalEngine,
    is_ollama_online,
    tokenize_text,
)

# Hospital & Data-Analytics Domain Synonyms for deterministic zero-latency query healing
HOSPITAL_SYNONYM_MAP = {
    "wait": ["wait_time_minutes", "sla", "backlog", "30m", "45m", "minutes"],
    "waiting": ["wait_time_minutes", "sla", "backlog", "30m", "45m"],
    "delay": ["wait_time_minutes", "backlog", "45m", "sla"],
    "slow": ["wait_time_minutes", "backlog", "45m"],
    "sla": ["30m", "attended", "compliance", "wait_time_minutes", "target"],
    "backlog": ["45m", "wait_time_minutes", "critical", "long"],
    "admit": ["admitted", "is_admitted_flag", "admission_rate", "admission_status"],
    "admitted": ["is_admitted_flag", "admission_rate", "inflow", "outpatient"],
    "admission": ["fact_admissions", "admission_rate", "admitted", "is_admitted_flag"],
    "clinic": ["department", "dim_department", "walk-in", "referral"],
    "dept": ["department", "dim_department", "orthopedics", "cardiology", "neurology"],
    "department": ["dim_department", "general", "orthopedics", "neurology", "physiotherapy", "renal"],
    "happy": ["satisfaction_score", "sentiment", "rated", "unscored", "716"],
    "rating": ["satisfaction_score", "scored", "unscored", "survey", "data health"],
    "satisfaction": ["satisfaction_score", "unscored", "716", "284", "survey"],
    "missing": ["unscored", "blank", "716", "completeness", "data health", "impute"],
    "kids": ["pediatric", "0-17", "age_group"],
    "child": ["pediatric", "0-17", "age_group"],
    "elderly": ["senior", "65+", "age_group"],
    "old": ["senior", "65+", "age_group"],
    "schema": ["star", "fact_admissions", "dim_patient", "dim_department", "dim_date", "dim_time", "kimball"],
    "dax": ["formulas", "measure", "calculate", "divide", "dax_numpy_metrics"],
    "html": ["standalone", "offline", "canvas", "rawpatients", "generate_offline_dashboard"],
    "streamlit": ["app.py", "clean_data.py", "build_star_schema.py", "matplotlib"],
    "walkin": ["no referral", "walk-in", "department"],
    "walk-in": ["no referral", "department"],
}


def _http_post_json(url: str, payload: Dict[str, Any], timeout: int = 60) -> Dict[str, Any]:
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    with opener.open(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", errors="ignore"))


def _http_post_ndjson(
    url: str, payload: Dict[str, Any], timeout: int = 120
) -> Generator[Dict[str, Any], None, None]:
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    with opener.open(req, timeout=timeout) as resp:
        for raw_line in resp:
            line = raw_line.decode("utf-8", errors="ignore").strip()
            if not line:
                continue
            try:
                yield json.loads(line)
            except Exception:
                continue


def call_llm_sync(
    prompt: str,
    system_instruction: str,
    provider: str,
    model_name: str,
    api_key: str = "",
    temperature: float = 0.2,
    max_tokens: int = 800,
) -> Tuple[str, Optional[str]]:
    """Synchronous LLM call for Query Healer and Faithfulness Critic."""
    if provider == "ollama":
        if not is_ollama_online(0.8):
            return "", "Ollama daemon offline."
        try:
            res = _http_post_json(
                f"{OLLAMA_BASE_URL}/api/chat",
                {
                    "model": model_name,
                    "messages": [
                        {"role": "system", "content": system_instruction},
                        {"role": "user", "content": prompt},
                    ],
                    "stream": False,
                    "options": {"temperature": temperature, "num_predict": max_tokens},
                },
                timeout=45,
            )
            txt = res.get("message", {}).get("content", "")
            # Strip <think>...</think> blocks for internal critic/healer JSON parsing
            txt = re.sub(r"<think>.*?</think>", "", txt, flags=re.DOTALL).strip()
            return txt, None
        except Exception as exc:
            return "", str(exc)

    if provider == "gemini":
        if not api_key:
            return "", "Gemini API key missing."
        try:
            url = (
                f"https://generativelanguage.googleapis.com/v1beta/models/"
                f"{model_name}:generateContent?key={api_key}"
            )
            res = _http_post_json(
                url,
                {
                    "systemInstruction": {"parts": [{"text": system_instruction}]},
                    "contents": [{"role": "user", "parts": [{"text": prompt}]}],
                    "generationConfig": {"temperature": temperature, "maxOutputTokens": max_tokens},
                },
                timeout=45,
            )
            parts = res.get("candidates", [{}])[0].get("content", {}).get("parts", [])
            txt = "".join(p.get("text", "") for p in parts).strip()
            return txt, None
        except Exception as exc:
            return "", str(exc)

    return "", "Offline deterministic mode."


def _describe_active_slice(active_slice_summary: str) -> str:
    """Turn the Tab 1 filter payload into one short, readable sentence."""
    raw = (active_slice_summary or "").strip()
    if not raw:
        return ""
    try:
        data = json.loads(raw)
    except Exception:
        return raw

    def _label(value: str, prefix: str) -> str:
        if not value or value == "ALL":
            return ""
        return f"{prefix}: {value}"

    pieces = [
        _label(str(data.get("department", "ALL")), "department"),
        _label(str(data.get("age_group", "ALL")), "age group"),
        _label(str(data.get("gender", "ALL")), "gender"),
        _label(str(data.get("admission_status", "ALL")), "status"),
    ]
    pieces = [p for p in pieces if p]
    patients = data.get("total_patients")
    head = f"**Current dashboard slice:** {patients:,} patients" if isinstance(patients, int) else "**Current dashboard slice:**"
    if pieces:
        head += " • " + " • ".join(pieces)
    return head


def generate_offline_grounded_fallback(
    query: str, top_results: List[Dict[str, Any]], active_slice_summary: str = ""
) -> str:
    """
    Zero-failure deterministic grounded synthesizer when no LLM model is pulled/online yet.
    Extracts structured facts and citations directly from the retrieved parent blocks.
    """
    if not top_results:
        return (
            "⚠️ **No matching records or documents found in the index.** "
            "Try clicking **Re-Index Folder** or uploading a document."
        )

    lines = [
        "### 📊 Answer *(offline mode — built from this project's own files)*",
        "> *No local model was used for this reply, so it was assembled from the highest-ranked files in the knowledge base.*",
        "",
    ]
    slice_text = _describe_active_slice(active_slice_summary)
    if slice_text:
        lines.append(slice_text + "\n")

    lines.append(f"**Query:** `{query}`\n")
    lines.append("#### Sources")
    for idx, r in enumerate(top_results[:4], start=1):
        item = r["item"]
        excerpt = item["parent_text"].strip()
        if len(excerpt) > 650:
            excerpt = excerpt[:650].rsplit("\n", 1)[0] + "\n..."
        lines.append(
            f"**{idx}. `[Source: {item['source']}, Page: {item['page']}]` "
            f"(Match: {r['score']}%)**"
        )
        lines.append(f"```text\n{excerpt}\n```")

    return "\n".join(lines)


def stream_llm_generator(
    full_prompt: str,
    system_instruction: str,
    provider: str,
    model_name: str,
    api_key: str,
    top_results: List[Dict[str, Any]],
    query: str,
    active_slice_summary: str = "",
) -> Generator[str, None, None]:
    """Stream tokens from Ollama or Gemini, with zero-crash fallback if unavailable."""
    if provider == "ollama":
        if not is_ollama_online(0.8):
            yield generate_offline_grounded_fallback(query, top_results, active_slice_summary)
            return
        try:
            emitted = False
            for chunk in _http_post_ndjson(
                f"{OLLAMA_BASE_URL}/api/chat",
                {
                    "model": model_name,
                    "messages": [
                        {"role": "system", "content": system_instruction},
                        {"role": "user", "content": full_prompt},
                    ],
                    "stream": True,
                    "options": {"temperature": 0.35, "num_predict": 700},
                },
                timeout=120,
            ):
                if chunk.get("error"):
                    raise RuntimeError(chunk["error"])
                content = chunk.get("message", {}).get("content", "")
                if content:
                    emitted = True
                    yield content
            if not emitted:
                yield generate_offline_grounded_fallback(query, top_results, active_slice_summary)
            return
        except Exception as exc:
            yield (
                f"\n\n> ⚠️ *Ollama model `{model_name}` could not stream ({exc}). "
                f"Falling back to deterministic grounded synthesis:*\n\n"
                + generate_offline_grounded_fallback(query, top_results, active_slice_summary)
            )
            return

    if provider == "gemini":
        if not api_key:
            yield (
                "⚠️ **Gemini API Key missing.** Enter your key in the Control Tower sidebar "
                "or switch to **Local Ollama**.\n\n"
                + generate_offline_grounded_fallback(query, top_results, active_slice_summary)
            )
            return
        txt, err = call_llm_sync(
            prompt=full_prompt,
            system_instruction=system_instruction,
            provider="gemini",
            model_name=model_name,
            api_key=api_key,
            temperature=0.35,
            max_tokens=2048,
        )
        if err or not txt:
            yield f"⚠️ **Gemini Error:** {err}\n\n" + generate_offline_grounded_fallback(
                query, top_results, active_slice_summary
            )
        else:
            yield txt
        return

    yield generate_offline_grounded_fallback(query, top_results, active_slice_summary)


# ---------------------------------------------------------
# LOOP #1: QUERY SELF-HEALING & HYDE EXPANSION
# ---------------------------------------------------------
def _deterministic_query_expansion(query: str, user_hint: str = "") -> List[str]:
    tokens = tokenize_text(query)
    expanded_terms: List[str] = []
    for tok in tokens:
        if tok in HOSPITAL_SYNONYM_MAP:
            expanded_terms.extend(HOSPITAL_SYNONYM_MAP[tok])

    codes = re.findall(r"\b[A-Za-z0-9]+-[A-Za-z0-9-]+\b|\b[A-Za-z]*\d+[A-Za-z]*\b", query)
    variations: List[str] = []

    if expanded_terms:
        variations.append(f"{query} {' '.join(dict.fromkeys(expanded_terms))}")
    if codes:
        variations.append(f"{' '.join(codes)} patient admission department wait_time_minutes satisfaction_score")
    if user_hint.strip():
        variations.append(f"{query} {user_hint.strip()}")

    parts = [p.strip() for p in re.split(r"\band\b|\bvs\b|\?", query, flags=re.IGNORECASE) if len(p.strip()) > 6]
    variations.extend(parts[:2])

    seen = {query.strip().lower()}
    clean_vars: List[str] = []
    for v in variations:
        v_s = v.strip()
        if v_s and v_s.lower() not in seen:
            seen.add(v_s.lower())
            clean_vars.append(v_s)
    return clean_vars[:3]


def generate_healing_queries(
    query: str,
    user_hint: str,
    provider: str,
    model_name: str,
    api_key: str,
    use_llm_healer: bool = True,
) -> Tuple[List[str], str]:
    """Generate 3 healed search variations + HyDE snippet using LLM + deterministic domain expansion."""
    heuristics = _deterministic_query_expansion(query, user_hint=user_hint)
    if not use_llm_healer or provider == "offline":
        return heuristics, "Deterministic Hospital Synonym & Entity Expander"

    llm_prompt = f"""You are a Query Healing Optimizer for a Hospital Operations & Analytics Hybrid RAG system.
The initial retrieval scored low confidence.
Rewrite the user query into 3 distinct high-recall search strings (fix typos, expand hospital/KPI terms like SLA <=30m, backlog >45m, Star Schema, Satisfaction_Score, or Department, and include 1 brief hypothetical factual snippet).
{"User correction/hint: " + user_hint if user_hint else ""}

Original Query: "{query}"

Return STRICTLY a JSON array of 3 strings (no markdown):
["query 1", "query 2", "hypothetical answer snippet"]"""

    raw_resp, err = call_llm_sync(
        prompt=llm_prompt,
        system_instruction="Output ONLY a valid JSON array of 3 search strings.",
        provider=provider,
        model_name=model_name,
        api_key=api_key,
        temperature=0.1,
        max_tokens=220,
    )
    if not err and raw_resp:
        try:
            m = re.search(r"\[.*\]", raw_resp, re.DOTALL)
            if m:
                parsed = json.loads(m.group(0))
                if isinstance(parsed, list):
                    llm_queries = [str(x).strip() for x in parsed if str(x).strip()]
                    merged: List[str] = []
                    seen = {query.strip().lower()}
                    for qv in llm_queries + heuristics:
                        if qv.lower() not in seen:
                            seen.add(qv.lower())
                            merged.append(qv)
                    return merged[:4], "LLM Query Rewriter + HyDE"
        except Exception:
            pass

    return heuristics, "Deterministic Hospital Synonym & Entity Expander"


# ---------------------------------------------------------
# LOOP #2: GROUNDEDNESS & SAFETY CRITIC
# ---------------------------------------------------------
def compute_heuristic_groundedness(
    answer_text: str,
    retrieved_results: List[Dict[str, Any]],
    query: str = "",
) -> Tuple[float, List[str]]:
    """Audit citations, numeric alignment, critical data-health caveats, and lexical grounding."""
    clean_ans = re.sub(r"<think>.*?</think>", "", answer_text or "", flags=re.DOTALL).strip()
    if not clean_ans or clean_ans.startswith("❌"):
        return 0.0, ["Generation failed or returned empty answer."]

    if not retrieved_results:
        return 60.0, ["No document chunks retrieved."]

    findings: List[str] = []
    score = 100.0
    ans_low = clean_ans.lower()
    combined_ctx = "\n".join(r["item"]["parent_text"] for r in retrieved_results)
    ctx_low = combined_ctx.lower()

    # 1. Explicit [Source: ...] citation check
    if not re.search(r"\[source:", ans_low):
        score -= 18.0
        findings.append("Missing explicit `[Source: filename, Page: X]` inline citation tag.")

    # 2. Numeric / ID alignment check
    ctx_numbers = set(re.findall(r"\b\d+(?:\.\d+)?%?\b", ctx_low))
    ans_codes = set(re.findall(r"\b(?:\d{3}-\d{2}-\d{4}|\d{2,}(?:\.\d+)?%?)\b", ans_low))
    unsupported = []
    for code in ans_codes:
        if code not in ctx_low and code not in {"100%", "100", "30", "45", "50"}:
            num_only = re.sub(r"[^0-9.]", "", code)
            if num_only and num_only not in ctx_numbers:
                unsupported.append(code)
    if len(unsupported) > 4:
        score -= 18.0
        findings.append(f"Potentially unverified numeric values not in top retrieved context: {', '.join(unsupported[:4])}")

    # 3. Critical data-health & SLA warning preservation
    q_words = {w for w in tokenize_text(query) if len(w) > 3}
    relevant_ctx = "\n".join(
        r["item"]["parent_text"].lower()
        for idx, r in enumerate(retrieved_results)
        if idx == 0 or r.get("score", 0.0) >= 60.0 or (q_words and len(q_words & set(tokenize_text(r["item"]["parent_text"]))) >= 2)
    )
    if "satisfaction" in query.lower() and "716" in relevant_ctx and "716" not in ans_low and "unscored" not in ans_low:
        score -= 12.0
        findings.append("Retrieved context highlights 716 unscored/blank Satisfaction records; omitted from answer.")

    # 4. Lexical overlap ratio
    ans_words = {w for w in tokenize_text(clean_ans) if len(w) > 4}
    ctx_words = {w for w in tokenize_text(combined_ctx) if len(w) > 4}
    overlap = (len(ans_words & ctx_words) / len(ans_words)) if ans_words else 0.0
    if overlap < 0.14:
        score -= 18.0
        findings.append(f"Low lexical overlap with retrieved context ({round(overlap * 100, 1)}%).")

    if not findings:
        findings.append("All citations, numeric KPIs, and operational caveats verified against retrieved parent blocks.")

    return round(max(10.0, min(99.5, score)), 1), findings


def run_llm_faithfulness_critic(
    query: str,
    answer_text: str,
    retrieved_results: List[Dict[str, Any]],
    provider: str,
    model_name: str,
    api_key: str,
) -> Optional[Dict[str, Any]]:
    """Ask active LLM to audit faithfulness against retrieved evidence."""
    clean_ans = re.sub(r"<think>.*?</think>", "", answer_text or "", flags=re.DOTALL).strip()
    if not retrieved_results or not clean_ans or provider == "offline":
        return None

    evidence_text = "\n\n".join(
        f"[{r['item']['source']} Page {r['item']['page']}]: {r['item']['parent_text']}"
        for r in retrieved_results
    )
    critic_prompt = f"""Audit this Draft Answer strictly against the Grounded Evidence.
Check: (1) any fabricated numbers/IDs not in evidence, (2) any omitted data-health caveat (e.g., 716 unscored satisfaction rows) or SLA threshold.

Question: {query}
Grounded Evidence:
{evidence_text[:3400]}

Draft Answer:
{clean_ans[:2200]}

Return STRICT JSON only:
{{"groundedness": 0_to_100, "needs_repair": true_or_false, "issue": "brief critique or Verified"}}"""

    raw, err = call_llm_sync(
        prompt=critic_prompt,
        system_instruction="You are a strict AI Fact-Checking Critic. Output STRICT JSON only.",
        provider=provider,
        model_name=model_name,
        api_key=api_key,
        temperature=0.0,
        max_tokens=180,
    )
    if err or not raw:
        return None
    try:
        m = re.search(r"\{.*\}", raw, re.DOTALL)
        if m:
            parsed = json.loads(m.group(0))
            return {
                "llm_groundedness": float(parsed.get("groundedness", 85.0)),
                "needs_repair": bool(parsed.get("needs_repair", False)),
                "issue": str(parsed.get("issue", "Verified.")),
            }
    except Exception:
        pass
    return None


# ---------------------------------------------------------
# MASTER GEN 3 PIPELINE ORCHESTRATOR
# ---------------------------------------------------------
def run_self_healing_retrieval_pipeline(
    query: str,
    retrieval_engine: HospitalPrecisionRetrievalEngine,
    memory_store: SelfLearningMemoryStore,
    top_k: int,
    heal_threshold: float,
    provider: str,
    model_name: str,
    api_key: str = "",
    user_hint: str = "",
    force_heal: bool = False,
) -> Dict[str, Any]:
    """
    Execute Pre-Retrieval Synaptic Recall -> Hybrid + Stage-2 Re-Ranking ->
    Confidence-Gated Query Self-Healing -> Auto-Learn Rewrites.
    """
    t0 = time.time()
    dense_w, bm25_w, _ = memory_store.get_adaptive_weights()

    recalled_memories = memory_store.recall_relevant_memories(query, min_similarity=0.45, limit=2)
    learned_rewrite = memory_store.find_learned_rewrite(query, min_similarity=0.55)

    pre_variations: List[str] = []
    if learned_rewrite and learned_rewrite.get("healed_queries"):
        pre_variations.extend(learned_rewrite["healed_queries"][:2])
    if user_hint.strip():
        pre_variations.append(f"{query} {user_hint.strip()}")

    top_results, all_candidates, telemetry = retrieval_engine.retrieve(
        original_query=query,
        top_k=top_k,
        query_variations=pre_variations,
        dense_weight=dense_w,
        bm25_weight=bm25_w,
    )

    initial_top_score = telemetry["top_score"]
    initial_avg_score = telemetry["final_avg_score"]
    healing_triggered = False
    healing_reason = ""
    healed_queries: List[str] = []
    healer_source = ""

    if retrieval_engine.total_chunks() > 0 and (
        force_heal
        or initial_top_score < heal_threshold
        or initial_avg_score < max(30.0, heal_threshold - 10.0)
    ):
        healing_triggered = True
        healing_reason = (
            "Manual Heal / User Teaching Triggered"
            if force_heal
            else f"Initial Top Score ({initial_top_score}%) < Confidence Threshold ({heal_threshold}%)"
        )
        # Only Gemini gets an extra LLM rewrite pass. Local Ollama on CPU is slow
        # enough that a second generation would stall the answer for minutes, so
        # it uses the deterministic hospital synonym expander instead.
        healed_queries, healer_source = generate_healing_queries(
            query=query,
            user_hint=user_hint,
            provider=provider,
            model_name=model_name,
            api_key=api_key,
            use_llm_healer=(provider == "gemini"),
        )
        combined_vars = list(dict.fromkeys(pre_variations + healed_queries))
        healed_top, healed_all, healed_tele = retrieval_engine.retrieve(
            original_query=query,
            top_k=top_k,
            query_variations=combined_vars,
            dense_weight=dense_w,
            bm25_weight=bm25_w,
        )
        if healed_tele["final_avg_score"] >= initial_avg_score or healed_tele["top_score"] >= initial_top_score:
            top_results = healed_top
            all_candidates = healed_all
            telemetry = healed_tele

            uplift = round(telemetry["final_avg_score"] - initial_avg_score, 1)
            if uplift >= 4.0 and not force_heal:
                memory_store.save_learned_rewrite(
                    original_query=query,
                    healed_queries=healed_queries,
                    domain_hint=healer_source,
                    score_before=initial_avg_score,
                    score_after=telemetry["final_avg_score"],
                )

    latency_ms = round((time.time() - t0) * 1000.0, 1)
    return {
        "top_results": top_results,
        "all_candidates": all_candidates,
        "telemetry": telemetry,
        "initial_top_score": initial_top_score,
        "initial_avg_score": initial_avg_score,
        "healing_triggered": healing_triggered,
        "healing_reason": healing_reason,
        "healed_queries": healed_queries,
        "healer_source": healer_source,
        "healing_uplift_delta": round(telemetry["final_avg_score"] - initial_avg_score, 1),
        "recalled_memories": recalled_memories,
        "learned_rewrite_used": learned_rewrite,
        "dense_weight": dense_w,
        "bm25_weight": bm25_w,
        "latency_ms": latency_ms,
    }


def build_self_healing_context_and_prompt(
    query: str,
    pipeline_out: Dict[str, Any],
    user_correction_hint: str = "",
    active_slice_summary: str = "",
) -> Tuple[str, str, List[str], List[str]]:
    top_results = pipeline_out["top_results"]
    enh_factor = pipeline_out["telemetry"]["enhancement_factor"]

    retrieved_chunks: List[str] = []
    citations: List[str] = []
    source_refs: List[str] = []

    for r in top_results:
        item = r["item"]
        sc = r["score"]
        dlt = r["chunk_delta"]
        sign = "+" if dlt >= 0 else ""
        retrieved_chunks.append(
            f"[Source: {item['source']}, Page: {item['page']} | Match: {sc}% ({sign}{dlt}% vs naive)]\n{item['parent_text']}"
        )
        citations.append(f"`{item['source']}` (Page {item['page']} | {sc}% | {enh_factor}x)")
        source_refs.append(f"{item['source']} (p.{item['page']})")

    context_block = "\n\n---\n\n".join(retrieved_chunks) if retrieved_chunks else (
        "No indexed sources matched."
    )

    memory_section = ""
    if pipeline_out["recalled_memories"]:
        mem_lines = []
        for m in pipeline_out["recalled_memories"]:
            note_part = f" | User Note: {m['learned_note']}" if m.get("learned_note") else ""
            mem_lines.append(
                f"- Past Verified Inquiry ({m['recall_similarity']}% match, Groundedness {m['groundedness_score']}%): "
                f"\"{m['query_text']}\"{note_part}\n  Summary: {m['answer_summary'][:400]}"
            )
        memory_section = "\nSYNAPTIC MEMORY RECALL (VERIFIED PAST LEARNING):\n" + "\n".join(mem_lines) + "\n"

    slice_section = ""
    if active_slice_summary.strip():
        slice_section = f"\nACTIVE DASHBOARD COHORT FILTER STATE (FROM TAB 1):\n{active_slice_summary.strip()}\n"

    hint_section = ""
    if user_correction_hint.strip():
        hint_section = f"\nEXPLICIT USER TEACHING / CORRECTION TO HONOR:\n{user_correction_hint.strip()}\n"

    system_instruction = (
        "You are Hospital Intelligence Studio — an authoritative clinical operations "
        "and data-engineering analyst. Answer strictly using the retrieved Grounded Context and Active Dashboard Cohort.\n"
        "Rules:\n"
        "1. Always cite sources inline using exact tags: `[Source: <filename>, Page: <page_number>]`.\n"
        "2. Never invent numbers, patient IDs, or percentages not present in the context.\n"
        "3. Preserve critical operational & data-health caveats (e.g., Satisfaction_Score is blank/unscored for 716 of 1,000 rows and never imputed; SLA target is <=30 min; severe backlog is >45 min).\n"
        "4. Format cleanly with Markdown headings, tables, and bullet points.\n"
        "5. Stay concise: answer directly, do not repeat the context, and stay under ~250 words unless the user asks for a full report."
    )

    full_prompt = f"""GROUNDED CONTEXT FROM HYBRID RETRIEVAL PIPELINE (Enhancement Factor: {enh_factor}x):
{context_block}
{slice_section}
{memory_section}
{hint_section}
USER QUESTION:
{query}

Provide a clear, precise, thoroughly cited answer:"""

    return system_instruction, full_prompt, citations, source_refs
