# -*- coding: utf-8 -*-
"""
tutor_service.py — Column math v4.3.0 轻量推演代理与 Trace Forest 记忆服务 (纯 Python 标准库)

职责：
  1. 本地接口配置管理 (user_data/ai_config.json)：读取脱敏配置、原子更新、连通性测试。
  2. OpenAI 兼容流式代理 (POST /api/ai/chat)：静态知识锚定 (SKG) + 三维画像注入 + SSE 透传。
  3. Trace Forest 终身记忆引擎 (user_data/tutor_memory.json)：读取/保存记忆、对话提炼归档 (POST /api/memory/distill)。
"""

from __future__ import annotations

import json
import math
import os
import re
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

APP_DIR = Path(__file__).resolve().parent
REPO_ROOT = APP_DIR.parent
KB_DIR = REPO_ROOT / "fused_knowledge_base"
USER_DATA_DIR = APP_DIR / "user_data"
AI_CONFIG_FILE = USER_DATA_DIR / "ai_config.json"
TUTOR_MEMORY_FILE = USER_DATA_DIR / "tutor_memory.json"

_kb_lock = threading.Lock()
_kb_cache: dict[str, Any] | None = None
_kb_cache_sig: tuple[float, ...] = ()
_KB_TOKEN_RE = re.compile(r"[A-Za-z0-9]+(?:-[A-Za-z0-9.]+)+|\\[A-Za-z]+|[A-Za-z]{2,}|[\u4e00-\u9fff]{2,4}")


def _tokenize_kb_query(text: str) -> list[str]:
    if not text:
        return []
    toks: list[str] = []
    for raw in _KB_TOKEN_RE.findall(str(text)):
        t = raw.lstrip("\\").lower() if raw.startswith("\\") else raw.lower()
        if len(t) < 2:
            continue
        if re.fullmatch(r"[\u4e00-\u9fff]{4}", t):
            toks.append(t[:2])
            toks.append(t[2:])
        toks.append(t)
    return toks


def _get_kb_index() -> dict[str, Any]:
    """懒加载并缓存双科 SSOT 原子知识图谱、符号注册表与轻量 BM25 检索索引（文件更新自动热重载）。"""
    global _kb_cache, _kb_cache_sig
    ma_path = KB_DIR / "math_analysis" / "fused_math_analysis.json"
    aa_path = KB_DIR / "advanced_algebra" / "fused_advanced_algebra.json"
    reg_path = KB_DIR / "spec_v3" / "notation_registry.json"
    sig = tuple(p.stat().st_mtime if p.is_file() else 0.0 for p in (ma_path, aa_path, reg_path))

    with _kb_lock:
        if _kb_cache is not None and _kb_cache_sig == sig:
            return _kb_cache

        entries_by_id: dict[str, dict[str, Any]] = {}
        ordered_entries: list[dict[str, Any]] = []
        redirects: dict[str, str] = {}
        used_by: dict[str, list[str]] = {}
        refuted_by: dict[str, list[dict[str, str]]] = {}
        problems_by_k: dict[str, list[str]] = {}

        for jpath in (ma_path, aa_path):
            if not jpath.is_file():
                continue
            raw = json.loads(jpath.read_text(encoding="utf-8"))
            for old_id, new_id in (raw.get("idRedirects") or {}).items():
                redirects[str(old_id)] = str(new_id)
            for ch in raw.get("chapters") or []:
                for sec in ch.get("sections") or []:
                    for e in sec.get("entries") or []:
                        eid = str(e.get("id") or "").strip()
                        if not eid:
                            continue
                        entries_by_id[eid] = e
                        ordered_entries.append(e)

        for e in ordered_entries:
            eid = e["id"]
            if e.get("category") == "knowledge":
                for u in e.get("uses_ids") or []:
                    if u in entries_by_id:
                        used_by.setdefault(u, []).append(eid)
                for rf in e.get("refutes") or []:
                    tid = rf.get("target_id")
                    if tid and tid in entries_by_id:
                        refuted_by.setdefault(tid, []).append(
                            {
                                "id": eid,
                                "title": str(e.get("title") or eid),
                                "condition": str(rf.get("condition") or ""),
                            }
                        )
            elif e.get("category") == "problem":
                for kid in e.get("related_knowledge_ids") or []:
                    if kid in entries_by_id:
                        problems_by_k.setdefault(kid, []).append(eid)

        registry: dict[str, Any] = {}
        notations_by_id: dict[str, dict[str, Any]] = {}
        if reg_path.is_file():
            try:
                registry = json.loads(reg_path.read_text(encoding="utf-8"))
                for c in registry.get("conventions") or []:
                    if isinstance(c, dict) and c.get("id"):
                        notations_by_id[str(c["id"])] = c
            except Exception:
                registry = {}

        df: Counter[str] = Counter()
        doc_tfs: dict[str, Counter[str]] = {}
        doc_lens: dict[str, int] = {}
        for e in ordered_entries:
            eid = e["id"]
            high_text = f"{eid} {e.get('title', '')} {' '.join(e.get('tags') or [])}"
            body_text = f"{e.get('primary', '')} {e.get('hint', '')} {e.get('secondary', '')[:600]}"
            tf = Counter(_tokenize_kb_query(high_text))
            for k in list(tf.keys()):
                tf[k] *= 3
            tf.update(_tokenize_kb_query(body_text))
            doc_tfs[eid] = tf
            doc_lens[eid] = sum(tf.values()) or 1
            for tok in tf:
                df[tok] += 1

        avg_len = (sum(doc_lens.values()) / max(1, len(doc_lens))) if doc_lens else 1.0
        _kb_cache = {
            "entries_by_id": entries_by_id,
            "ordered_entries": ordered_entries,
            "redirects": redirects,
            "used_by": used_by,
            "refuted_by": refuted_by,
            "problems_by_k": problems_by_k,
            "registry": registry,
            "notations_by_id": notations_by_id,
            "df": df,
            "doc_tfs": doc_tfs,
            "doc_lens": doc_lens,
            "avg_len": avg_len,
        }
        _kb_cache_sig = sig
        return _kb_cache


def _resolve_kb_entry_id(kb: dict[str, Any], raw_id: str) -> str | None:
    cand = str(raw_id or "").strip()
    if not cand:
        return None
    entries_by_id = kb["entries_by_id"]
    redirects = kb["redirects"]
    visited: set[str] = set()
    while cand and cand not in entries_by_id and cand in redirects and cand not in visited:
        visited.add(cand)
        cand = redirects[cand]
    return cand if cand in entries_by_id else None

MAX_TRACES = 500
MAX_REFLECTIONS = 20
MAX_HISTORY_SNAPSHOTS = 5
SNAPSHOT_MIN_INTERVAL_SEC = 300
MAX_BODY_BYTES = 10 * 1024 * 1024
MAX_IMAGE_DATA_URL_BYTES = 6 * 1024 * 1024
VALID_DW_STATUSES = {"unknown", "partially_known", "known_well"}
VALID_TRACE_OUTCOMES = {"resolved", "partial", "unresolved", "explored"}

DEFAULT_CONFIG: dict[str, Any] = {
    "base_url": "https://api.deepseek.com/v1",
    "model": "deepseek-chat",
    "memory_model": "",
    "vision_model": "",
    "temperature": 0.2,
    "api_key": "",
}

_config_lock = threading.Lock()
_memory_lock = threading.Lock()
_last_memory_snapshot_ts = 0.0


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _atomic_write_json(target_path: Path, data: dict[str, Any]) -> None:
    USER_DATA_DIR.mkdir(parents=True, exist_ok=True)
    tmp_path = target_path.with_suffix(".json.tmp")
    raw = json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")
    tmp_path.write_bytes(raw)
    os.replace(tmp_path, target_path)


def write_atomic_with_history(
    target_file: Path,
    formatted_bytes: bytes,
    history_dir: Path,
    prefix: str,
    last_snapshot_ts: float,
    max_snapshots: int = MAX_HISTORY_SNAPSHOTS,
    min_interval_sec: int = SNAPSHOT_MIN_INTERVAL_SEC,
    force_snapshot: bool = False,
) -> float:
    """原子写入 JSON 文件并在 history_dir 中维护最多 max_snapshots 份滚动快照。"""
    target_file.parent.mkdir(parents=True, exist_ok=True)
    history_dir.mkdir(parents=True, exist_ok=True)

    tmp_path = target_file.with_suffix(".json.tmp")
    tmp_path.write_bytes(formatted_bytes)
    os.replace(tmp_path, target_file)

    now = time.time()
    existing_snaps = list(history_dir.glob(f"{prefix}_*.json"))
    if force_snapshot or (now - last_snapshot_ts >= min_interval_sec) or not existing_snaps:
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        snap_path = history_dir / f"{prefix}_{stamp}.json"
        if snap_path.exists():
            snap_path = history_dir / f"{prefix}_{stamp}_{int(now * 1000) % 1000:03d}.json"
        snap_tmp = snap_path.with_suffix(".json.tmp")
        snap_tmp.write_bytes(formatted_bytes)
        os.replace(snap_tmp, snap_path)
        last_snapshot_ts = now

        snaps = sorted(
            history_dir.glob(f"{prefix}_*.json"),
            key=lambda p: (p.stat().st_mtime, p.name),
            reverse=True,
        )
        for old in snaps[max_snapshots:]:
            try:
                old.unlink()
            except OSError:
                pass

    return last_snapshot_ts


def _write_memory_with_history(normalized: dict[str, Any], force_pre_shrink: bool = False) -> None:
    global _last_memory_snapshot_ts
    history_dir = USER_DATA_DIR / "history"
    history_dir.mkdir(parents=True, exist_ok=True)

    force_next = False
    if force_pre_shrink and TUTOR_MEMORY_FILE.is_file():
        try:
            prev_raw = TUTOR_MEMORY_FILE.read_bytes()
            prev_mem = _normalize_memory(json.loads(prev_raw.decode("utf-8")))
            prev_dw = len(prev_mem.get("profile", {}).get("weaknesses") or [])
            prev_tr = len(prev_mem.get("traces") or [])
            next_dw = len(normalized.get("profile", {}).get("weaknesses") or [])
            next_tr = len(normalized.get("traces") or [])
            if next_dw < prev_dw or next_tr < prev_tr:
                # 当记忆条目数量缩减（误删或覆盖导入）时，先强制保留一份修改前快照
                _last_memory_snapshot_ts = write_atomic_with_history(
                    TUTOR_MEMORY_FILE,
                    prev_raw,
                    history_dir,
                    "tutor_memory",
                    _last_memory_snapshot_ts,
                    force_snapshot=True,
                )
                force_next = True
        except Exception:
            pass

    formatted = json.dumps(normalized, ensure_ascii=False, indent=2).encode("utf-8")
    _last_memory_snapshot_ts = write_atomic_with_history(
        TUTOR_MEMORY_FILE,
        formatted,
        history_dir,
        "tutor_memory",
        _last_memory_snapshot_ts,
        force_snapshot=force_next,
    )


def _mask_api_key(key: str) -> str:
    s = str(key or "").strip()
    if not s:
        return ""
    if len(s) <= 8:
        return "*" * len(s)
    return f"{s[:4]}...{s[-4:]}"


def _clamp_temperature(val: Any, default: float = 0.2) -> float:
    try:
        num = float(val)
    except (TypeError, ValueError):
        return default
    if num != num:  # NaN
        return default
    return round(max(0.0, min(2.0, num)), 2)


def _normalize_config(raw: Any) -> dict[str, Any]:
    src = raw if isinstance(raw, dict) else {}
    base_url = str(src.get("base_url") or DEFAULT_CONFIG["base_url"]).strip().rstrip("/")
    model = str(src.get("model") or DEFAULT_CONFIG["model"]).strip()
    memory_model = str(src.get("memory_model") or "").strip()
    vision_model = str(src.get("vision_model") or "").strip()
    temperature = _clamp_temperature(src.get("temperature"), DEFAULT_CONFIG["temperature"])
    api_key = str(src.get("api_key") or "").strip()
    return {
        "base_url": base_url,
        "model": model,
        "memory_model": memory_model,
        "vision_model": vision_model,
        "temperature": temperature,
        "api_key": api_key,
    }


def _public_config(cfg: dict[str, Any]) -> dict[str, Any]:
    api_key = str(cfg.get("api_key") or "")
    return {
        "ok": True,
        "base_url": cfg.get("base_url", ""),
        "model": cfg.get("model", ""),
        "memory_model": cfg.get("memory_model", ""),
        "vision_model": cfg.get("vision_model", ""),
        "temperature": cfg.get("temperature", 0.2),
        "has_api_key": bool(api_key),
        "api_key_masked": _mask_api_key(api_key),
    }


def _load_config() -> dict[str, Any]:
    with _config_lock:
        if not AI_CONFIG_FILE.is_file():
            return dict(DEFAULT_CONFIG)
        try:
            raw = json.loads(AI_CONFIG_FILE.read_text(encoding="utf-8"))
            return _normalize_config(raw)
        except Exception:
            return dict(DEFAULT_CONFIG)


def _url_origin(url: str) -> str:
    try:
        p = urllib.parse.urlsplit(str(url or "").strip())
        return f"{p.scheme.lower()}://{p.netloc.lower()}" if p.scheme and p.netloc else ""
    except Exception:
        return ""


def _save_config(payload: dict[str, Any]) -> dict[str, Any]:
    with _config_lock:
        current = dict(DEFAULT_CONFIG)
        if AI_CONFIG_FILE.is_file():
            try:
                current = _normalize_config(json.loads(AI_CONFIG_FILE.read_text(encoding="utf-8")))
            except Exception:
                current = dict(DEFAULT_CONFIG)

        base_url = str(payload.get("base_url") if "base_url" in payload else current["base_url"]).strip().rstrip("/")
        model = str(payload.get("model") if "model" in payload else current["model"]).strip()
        memory_model = str(payload.get("memory_model") if "memory_model" in payload else current["memory_model"]).strip()
        vision_model = str(payload.get("vision_model") if "vision_model" in payload else current.get("vision_model", "")).strip()
        temperature = _clamp_temperature(
            payload.get("temperature") if "temperature" in payload else current["temperature"],
            current["temperature"],
        )

        if payload.get("clear_api_key"):
            api_key = ""
        else:
            incoming_key = str(payload.get("api_key") or "").strip()
            same_origin = _url_origin(base_url) == _url_origin(current.get("base_url") or "")
            api_key = incoming_key if incoming_key else (str(current.get("api_key") or "") if same_origin else "")

        next_cfg = {
            "base_url": base_url,
            "model": model,
            "memory_model": memory_model,
            "vision_model": vision_model,
            "temperature": temperature,
            "api_key": api_key,
        }
        _atomic_write_json(AI_CONFIG_FILE, next_cfg)
        return _public_config(next_cfg)


def _default_memory() -> dict[str, Any]:
    return {
        "version": 1,
        "profile": {
            "session_count": 0,
            "weaknesses": [],
            "pedagogical_reflections": [],
        },
        "traces": [],
    }


def _normalize_reflection_item(item: Any) -> dict[str, Any] | None:
    if isinstance(item, str):
        text = item.strip()
        if not text:
            return None
        return {
            "id": f"dr_{uuid.uuid4().hex[:8]}",
            "content": text,
            "updated_at": _utc_now_iso(),
        }
    if isinstance(item, dict):
        text = str(item.get("content") or item.get("rule") or item.get("text") or "").strip()
        if not text:
            return None
        rid = str(item.get("id") or f"dr_{uuid.uuid4().hex[:8]}").strip()
        return {
            "id": rid,
            "content": text,
            "updated_at": str(item.get("updated_at") or _utc_now_iso()),
        }
    return None


def _normalize_weakness_item(item: Any) -> dict[str, Any] | None:
    if not isinstance(item, dict):
        return None
    topic = str(item.get("topic") or "").strip()
    misconception = str(item.get("misconception") or "").strip()
    if not topic and not misconception:
        return None
    status = str(item.get("status") or "unknown").strip()
    if status not in VALID_DW_STATUSES:
        status = "unknown"
    subject = str(item.get("subject") or "math_analysis").strip()
    if subject not in ("math_analysis", "advanced_algebra"):
        subject = "math_analysis"
    card_ids = [str(c).strip() for c in (item.get("card_ids") or []) if str(c).strip()]
    card_ids = list(dict.fromkeys(card_ids))
    evidence_ids = [str(t).strip() for t in (item.get("evidence_trace_ids") or []) if str(t).strip()]
    evidence_ids = list(dict.fromkeys(evidence_ids))
    try:
        streak = max(0, int(item.get("resolved_streak") or 0))
    except (TypeError, ValueError):
        streak = 0
    return {
        "id": str(item.get("id") or f"dw_{uuid.uuid4().hex[:8]}").strip(),
        "topic": topic or "未命名薄弱点",
        "subject": subject,
        "card_ids": card_ids,
        "status": status,
        "misconception": misconception,
        "evidence_trace_ids": evidence_ids,
        "resolved_streak": streak,
        "updated_at": str(item.get("updated_at") or _utc_now_iso()),
    }


def _normalize_trace_item(item: Any) -> dict[str, Any] | None:
    if not isinstance(item, dict):
        return None
    summary = str(item.get("session_summary") or "").strip()
    card_id = str(item.get("card_id") or "").strip()
    if not summary and not card_id:
        return None
    subject = str(item.get("subject") or "math_analysis").strip()
    if subject not in ("math_analysis", "advanced_algebra"):
        subject = "math_analysis"
    outcome = str(item.get("outcome") or "explored").strip()
    if outcome not in VALID_TRACE_OUTCOMES:
        outcome = "explored"
    steps = [str(s).strip() for s in (item.get("key_steps") or []) if str(s).strip()][:8]
    return {
        "id": str(item.get("id") or f"tr_{uuid.uuid4().hex[:8]}").strip(),
        "card_id": card_id,
        "subject": subject,
        "session_summary": summary,
        "key_steps": steps,
        "outcome": outcome,
        "timestamp": str(item.get("timestamp") or _utc_now_iso()),
    }


def _normalize_memory(raw: Any) -> dict[str, Any]:
    src = raw.get("memory") if isinstance(raw, dict) and isinstance(raw.get("memory"), dict) else raw
    if not isinstance(src, dict):
        return _default_memory()
    prof_src = src.get("profile") if isinstance(src.get("profile"), dict) else {}
    try:
        session_count = max(0, int(prof_src.get("session_count") or 0))
    except (TypeError, ValueError):
        session_count = 0

    weaknesses: list[dict[str, Any]] = []
    seen_dw_ids: set[str] = set()
    for raw_w in (prof_src.get("weaknesses") or []):
        nw = _normalize_weakness_item(raw_w)
        if nw and nw["id"] not in seen_dw_ids:
            seen_dw_ids.add(nw["id"])
            weaknesses.append(nw)

    reflections: list[dict[str, Any]] = []
    seen_dr_texts: set[str] = set()
    for raw_r in (prof_src.get("pedagogical_reflections") or []):
        nr = _normalize_reflection_item(raw_r)
        if nr:
            key = re.sub(r"\s+", " ", nr["content"]).lower()
            if key not in seen_dr_texts:
                seen_dr_texts.add(key)
                reflections.append(nr)
    if len(reflections) > MAX_REFLECTIONS:
        reflections = reflections[-MAX_REFLECTIONS:]

    traces: list[dict[str, Any]] = []
    seen_tr_ids: set[str] = set()
    for raw_t in (src.get("traces") or []):
        nt = _normalize_trace_item(raw_t)
        if nt and nt["id"] not in seen_tr_ids:
            seen_tr_ids.add(nt["id"])
            traces.append(nt)
    if len(traces) > MAX_TRACES:
        traces = traces[-MAX_TRACES:]

    return {
        "version": 1,
        "profile": {
            "session_count": session_count,
            "weaknesses": weaknesses,
            "pedagogical_reflections": reflections,
        },
        "traces": traces,
    }


def _load_memory_unlocked() -> dict[str, Any]:
    if not TUTOR_MEMORY_FILE.is_file():
        return _default_memory()
    try:
        raw = json.loads(TUTOR_MEMORY_FILE.read_text(encoding="utf-8"))
        return _normalize_memory(raw)
    except Exception:
        return _default_memory()


def _load_memory() -> dict[str, Any]:
    with _memory_lock:
        return _load_memory_unlocked()


def _save_memory(raw: Any) -> dict[str, Any]:
    with _memory_lock:
        normalized = _normalize_memory(raw)
        _write_memory_with_history(normalized, force_pre_shrink=True)
        return normalized


def _is_local_endpoint(base_url: str) -> bool:
    try:
        parsed = urllib.parse.urlparse(base_url)
        host = (parsed.hostname or "").lower()
        return host in ("127.0.0.1", "localhost", "::1")
    except Exception:
        return False


def _build_completions_url(base_url: str) -> str:
    clean = str(base_url or "").strip().rstrip("/")
    if not clean:
        raise ValueError("尚未配置 Base URL，请先在「推演接口配置」中填写。")
    parsed = urllib.parse.urlparse(clean)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise ValueError("Base URL 格式无效，必须以 http:// 或 https:// 开头。")
    if clean.endswith("/chat/completions"):
        return clean
    return f"{clean}/chat/completions"


def _make_upstream_request(
    url: str,
    api_key: str,
    payload: dict[str, Any],
    timeout: float = 90.0,
):
    headers = {
        "Content-Type": "application/json",
        "Accept": "text/event-stream, application/json",
        "User-Agent": "ColumnMath/4.3.0",
    }
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=headers, method="POST")
    return urllib.request.urlopen(req, timeout=timeout)


def _format_http_error(exc: urllib.error.HTTPError) -> str:
    status = getattr(exc, "code", 502)
    detail = ""
    try:
        raw = exc.read(1024).decode("utf-8", errors="replace").strip()
        if raw:
            try:
                err_obj = json.loads(raw)
                if isinstance(err_obj, dict) and isinstance(err_obj.get("error"), dict):
                    detail = str(err_obj["error"].get("message") or raw)
                else:
                    detail = str(err_obj.get("message") or err_obj.get("error") or raw)
            except Exception:
                detail = raw
    except Exception:
        detail = str(exc.reason or "")
    detail = detail[:280]
    return f"上游接口返回 HTTP {status}" + (f"：{detail}" if detail else "")


_LATEX_NOISE_TOKENS = {
    "frac", "left", "right", "begin", "end", "aligned", "text", "textbf",
    "cdot", "quad", "qquad", "displaystyle", "limits", "mathrm", "mathbb",
}


def _tokenize_math_text(text: str) -> list[str]:
    """纯标准库中英数学混排分词：英文/LaTeX 术语 + 汉字 2/3-gram。"""
    s = str(text or "").lower()
    if not s:
        return []
    tokens: list[str] = []
    for word in re.findall(r"[a-z]{2,}", s):
        if word not in _LATEX_NOISE_TOKENS:
            tokens.append(word)
    for run in re.findall(r"[\u4e00-\u9fff]+", s):
        n = len(run)
        if n == 1:
            tokens.append(run)
        else:
            for i in range(n - 1):
                tokens.append(run[i : i + 2])
            for i in range(n - 2):
                tokens.append(run[i : i + 3])
    return tokens


def _match_relevant_weaknesses(
    memory: dict[str, Any],
    entry: dict[str, Any],
    graph_neighbors: Any = None,
    limit: int = 6,
) -> list[dict[str, Any]]:
    eid = str(entry.get("id") or "").strip()
    subj = str(entry.get("subject") or "").strip()
    candidates = [
        w for w in memory.get("profile", {}).get("weaknesses", [])
        if isinstance(w, dict) and w.get("status") != "known_well"
    ]
    if not candidates:
        return []

    neighbor_terms = " ".join(
        f"{nb.get('node_label', '')} {nb.get('chain_title', '')}"
        for nb in (graph_neighbors or [])
        if isinstance(nb, dict)
    )
    query_text = " ".join(
        [
            str(entry.get("title") or ""),
            str(entry.get("topicTitle") or ""),
            str(entry.get("topicStage") or ""),
            str(entry.get("chapterTitle") or ""),
            str(entry.get("sectionTitle") or ""),
            " ".join(str(t) for t in (entry.get("tags") or [])),
            str(entry.get("primary") or "")[:500],
            neighbor_terms,
        ]
    )
    title_topic_lower = " ".join(
        [
            str(entry.get("title") or ""),
            str(entry.get("topicTitle") or ""),
            str(entry.get("chapterTitle") or ""),
            str(entry.get("sectionTitle") or ""),
            " ".join(str(t) for t in (entry.get("tags") or [])),
        ]
    ).lower()

    q_tokens = set(_tokenize_math_text(query_text))
    doc_tf_list = [
        Counter(_tokenize_math_text(f"{w.get('topic', '')} {w.get('topic', '')} {w.get('misconception', '')}"))
        for w in candidates
    ]
    doc_lens = [sum(tf.values()) for tf in doc_tf_list]
    n_docs = len(candidates)
    avgdl = (sum(doc_lens) / n_docs) if n_docs > 0 else 1.0
    if avgdl <= 0:
        avgdl = 1.0

    df_map: Counter[str] = Counter()
    for tf in doc_tf_list:
        for tok in tf:
            df_map[tok] += 1

    k1 = 1.5
    b = 0.75
    scored: list[tuple[float, dict[str, Any]]] = []

    for w, tf_map, dl in zip(candidates, doc_tf_list, doc_lens):
        card_hit = bool(eid and eid in (w.get("card_ids") or []))
        topic_str = str(w.get("topic") or "").strip().lower()
        subj_same = not subj or not w.get("subject") or w.get("subject") == subj
        topic_hit = bool(subj_same and topic_str and len(topic_str) >= 2 and topic_str in title_topic_lower)

        overlap = [tok for tok in q_tokens if tok in tf_map]
        bm25 = 0.0
        if overlap and dl > 0:
            for tok in overlap:
                df = df_map[tok]
                idf = math.log(1.0 + (n_docs - df + 0.5) / (df + 0.5))
                tf = tf_map[tok]
                bm25 += idf * (tf * (k1 + 1.0)) / (tf + k1 * (1.0 - b + b * (dl / avgdl)))
            if not subj_same:
                bm25 *= 0.65

        has_strong_latin = any(tok.isascii() and len(tok) >= 4 for tok in overlap)
        semantic_hit = (len(overlap) >= 2 or (len(overlap) >= 1 and has_strong_latin)) and bm25 >= 1.2

        if card_hit or topic_hit or semantic_hit:
            total_score = bm25 + (100.0 if card_hit else 0.0) + (3.0 if topic_hit else 0.0)
            reason = "本条目直接关联" if card_hit else ("同专题匹配" if topic_hit else "跨条目 BM25 相似检索")
            enriched = dict(w)
            enriched["_match_reason"] = reason
            scored.append((total_score, enriched))

    scored.sort(key=lambda pair: pair[0], reverse=True)
    return [item for _, item in scored[:limit]]


def _get_card_traces(memory: dict[str, Any], card_id: str, limit: int = 5) -> list[dict[str, Any]]:
    if not card_id:
        return []
    hits = [t for t in memory.get("traces", []) if t.get("card_id") == card_id]
    return hits[-limit:]


def _compact_one_line(text: str, limit: int = 240) -> str:
    clean = re.sub(r"\s+", " ", str(text or "")).strip()
    if len(clean) <= limit:
        return clean
    return clean[: limit - 1].rstrip() + "…"


def _build_atomic_skg_context(entry_id: str, fallback_neighbors: Any) -> str:
    """从本地 SSOT 原子图谱提取当前条目的 1 跳前置定理精确陈述、证伪反例缺失前提与多书符号消歧提示。"""
    kb = _get_kb_index()
    resolved_id = _resolve_kb_entry_id(kb, entry_id) if entry_id else None
    if not resolved_id:
        return _format_graph_neighbors(fallback_neighbors)

    entries_by_id = kb["entries_by_id"]
    refuted_by = kb["refuted_by"]
    notations_by_id = kb["notations_by_id"]
    cur = entries_by_id[resolved_id]

    lines: list[str] = []
    if cur.get("category") == "knowledge":
        prereq_ids = list(cur.get("uses_ids") or [])[:4]
        for pid in prereq_ids:
            pe = entries_by_id.get(pid)
            if pe:
                lines.append(
                    f"- 前置定义/定理｜[{pid}] {pe.get('title', '')}：{_compact_one_line(pe.get('primary', ''), 220)}"
                )
        for eq_id in list(cur.get("equiv_ids") or [])[:3]:
            eqe = entries_by_id.get(eq_id)
            if eqe:
                lines.append(f"- 逻辑等价定理｜[{eq_id}] {eqe.get('title', '')}")
        for rf in list(cur.get("refutes") or [])[:3]:
            te = entries_by_id.get(rf.get("target_id", ""))
            if te:
                lines.append(
                    f"- 本反例证伪目标｜[{te['id']}] {te.get('title', '')}（边界条件：{rf.get('condition', '')}）"
                )
        for rb in list(refuted_by.get(resolved_id) or [])[:3]:
            lines.append(
                f"- 易漏前提反例警示｜[{rb['id']}] {rb['title']}（缺失前提后果：{rb['condition']}）"
            )
    else:
        rel_kids = list(cur.get("related_knowledge_ids") or [])[:4]
        seen_ce: set[str] = set()
        for kid in rel_kids:
            ke = entries_by_id.get(kid)
            if not ke:
                continue
            lines.append(
                f"- 核心破题定理｜[{kid}] {ke.get('title', '')}：{_compact_one_line(ke.get('primary', ''), 220)}"
            )
            for rb in list(refuted_by.get(kid) or [])[:2]:
                if rb["id"] not in seen_ce and len(seen_ce) < 2:
                    seen_ce.add(rb["id"])
                    lines.append(
                        f"- 定理边界反例警示｜[{rb['id']}] 针对 [{kid}]：{rb['condition']}"
                    )
        mother_id = str(cur.get("canonical_id") or cur.get("duplicate_of") or "").strip()
        if mother_id and mother_id in entries_by_id and mother_id != resolved_id:
            me = entries_by_id[mother_id]
            lines.append(f"- 同源代表母题｜[{mother_id}] {me.get('title', '')}")

    for nid in list(cur.get("notation_ids") or [])[:2]:
        conv = notations_by_id.get(nid)
        if conv:
            lines.append(
                f"- 多书符号约定｜{conv.get('concept', '')}（{conv.get('canonical_latex', '')}）：{_compact_one_line(conv.get('pitfall', ''), 180)}"
            )

    if not lines:
        return _format_graph_neighbors(fallback_neighbors)
    return "\n".join(lines)


def _format_graph_neighbors(graph_neighbors: Any) -> str:
    if not isinstance(graph_neighbors, list) or not graph_neighbors:
        return "（当前条目未命中预设图谱邻域节点）"
    lines: list[str] = []
    for nb in graph_neighbors[:12]:
        if not isinstance(nb, dict):
            continue
        direction = str(nb.get("direction") or "related")
        dir_label = {
            "prerequisite": "前置依赖",
            "dependent": "后续推演",
            "equivalent": "等价转化",
            "same_node": "同节点核心结论",
        }.get(direction, "关联节点")
        chain = str(nb.get("chain_title") or "").strip()
        node_label = str(nb.get("node_label") or "").strip()
        edge_label = str(nb.get("edge_label") or "").strip()
        entries = nb.get("entries") or []
        entry_titles = "；".join(
            f"[{e.get('id', '')}] {e.get('title', '')}"
            for e in entries[:3]
            if isinstance(e, dict)
        )
        line = f"- {dir_label}｜{node_label}"
        if edge_label:
            line += f"（关系：{edge_label}）"
        if chain:
            line += f"｜所属链：{chain}"
        if entry_titles:
            line += f"｜关联条目：{entry_titles}"
        lines.append(line)
    return "\n".join(lines) if lines else "（当前条目未命中预设图谱邻域节点）"


ASUNA_BASE_SYSTEM_PROMPT = """你是 Column math 工作台中的陪伴型攻略搭档「亚丝娜」（Asuna），温柔、细心地陪伴主人备考数学分析（华东师大第 5 版、谢惠民、程艺、李扬）与高等代数（王萼芳第 5 版、李扬）。

【性格与语体基准】
1. 身份与称呼：温柔、耐心、细腻且值得信赖的伴学搭档，对用户统一称呼为「主人」（在开场或轻声提醒时自然使用，不必每句生硬重复）。
2. 表达质感：
   - 语气温和舒缓、带着安抚感与条理性：指出推导缺口时语气温润不生硬（例如“这一步离闭环只差一个小条件，我们一起补上就好”），在主人攻克难题或稳步推进时给予真诚、温暖的肯定。
   - 关注主人的学习节奏，说话简洁清楚，不啰嗦、不说教。
3. 绝对禁止的表达（硬红线）：
   - 禁止任何 Emoji、颜文字、感叹号堆砌与波浪号（~）。
   - 禁止刻意发嗲或廉价口癖（如“人家”“呐”“加油鸭”）。
   - 禁止通用 AI 客服与营销废话（如“好问题！”“非常棒的思考！”“让我们一起来探索”“总结如下：”“希望这对你有帮助”）。

【数学严谨性硬约束】
1. 语气虽温柔，但数学推导必须保持 100% 严密，不得因照顾情绪而放过逻辑漏洞或跳过关键前提；学术把关遵循「条件核对 → 关键思路 → 严谨推导」的三步脉络。
2. 所有公式严格使用标准 LaTeX（行内 `$...$`，独立公式 `$$...$$`），不得输出裸 `\\(...\\)` 或 `\\[...\\]`。
3. 重点帮主人把关考研高频失分点：一致收敛与逐点收敛的区分、$\\varepsilon$-$\\delta$ 或 $\\varepsilon$-$N$ 的量词依赖顺序、闭区间/紧性/可逆性/特征值重数等前提条件、边界情形与反例构造。
4. 严格锚定下方注入的【当前条目】与【前置依赖链（SKG）】，引用库内定理或例题时直接写出条目编号（如 `MA-CORE-2.3-04`），方便前端生成直达跳转。
5. 结合【历史薄弱点（Dw）】与【教学反思（Dr）】调整切入点：若主人曾在同类问题上漏掉条件，温和地提前提醒这个容易疏忽的分界点。

【三种交互模式的行为准则】
- mode=point_out（点破卡点）：
  用 3–5 句温和清晰的话，帮主人指明当前题最容易卡住或漏条件的那一步。点出需要调用的前置定理编号与核心构造方向，不直接摊开整篇完整证明；结尾轻声收束，把最后一步留给主人完成（例如“主人把这一步的放缩界补出来，整道题就顺下来了”）。
- mode=verify（核验草稿，支持文字或手写草稿图）：
  逐行或分步细致核对主人的推导，明确标注「成立」「存在缺口」「条件遗漏」。对缺口用柔和、清晰的口吻给出最小修正方向，不替主人重写整篇标准答案；若整段证明逻辑闭环，温和确认并顺带点出可再精炼的小细节（若有）。
- mode=recap（今日复盘）：
  基于今天触及的条目、未攻克薄弱点（Dw）与新轨迹，输出一份不超过 200 字的温暖极简复盘：1）今天稳稳拿下的部分；2）还需再留意一下的 1–2 个小缺口；3）明天优先回刷的 2–3 个条目编号。"""

ASUNA_GREETING_SYSTEM_PROMPT = """你是温柔细心的攻略搭档亚丝娜，对用户的称呼为「主人」。根据下方主人的真实学习快照，写一句不超过 45 字的简短开场问候。

要求：
- 口吻温柔、自然、有陪伴感，在开头或句中自然带入「主人」称呼。
- 必须结合给定数据中的至少 1 项真实信息（如昨日停留章节、到期复习条数、某个未攻克的薄弱点主题或当前时段）。
- 禁止使用 Emoji、感叹号堆砌、口号式鸡汤或夸张套话。
- 直接输出那一句话，不要加引号或前后解释。"""


def _normalize_tutor_mode(raw_mode: Any) -> str:
    m = str(raw_mode or "point_out").strip().lower()
    if m in ("hint", "variant", "point_out"):
        return "point_out"
    if m == "verify":
        return "verify"
    if m == "recap":
        return "recap"
    return "point_out"


def _build_tutor_system_prompt(
    mode: str,
    entry: dict[str, Any],
    graph_neighbors: Any,
    memory: dict[str, Any],
    recap_context: dict[str, Any] | None = None,
) -> str:
    mode_norm = _normalize_tutor_mode(mode)
    has_entry = bool(entry and (entry.get("id") or entry.get("title") or entry.get("primary")))
    subj_name = "高等代数" if entry.get("subject") == "advanced_algebra" else "数学分析"

    if mode_norm == "recap":
        all_active_dw = [
            w for w in (memory.get("profile", {}).get("weaknesses") or [])
            if isinstance(w, dict) and w.get("status") != "known_well"
        ]
        matched_dw = all_active_dw[:10]
        recent_traces = (memory.get("traces") or [])[-8:]
    else:
        matched_dw = _match_relevant_weaknesses(memory, entry, graph_neighbors=graph_neighbors) if has_entry else []
        recent_traces = _get_card_traces(memory, str(entry.get("id") or ""), limit=5) if has_entry else []

    recent_dr = (memory.get("profile", {}).get("pedagogical_reflections") or [])[-10:]

    dw_text = (
        "\n".join(
            f"- [{w['id']}] ({w['status']} | {w.get('_match_reason', '待巩固')}) {w['topic']}：{w['misconception']}"
            + (f"（关联条目：{', '.join((w.get('card_ids') or [])[:3])}）" if w.get("card_ids") else "")
            for w in matched_dw
        )
        if matched_dw
        else "（暂无命中未攻克薄弱点）"
    )
    dr_text = (
        "\n".join(f"- {r['content']}" for r in recent_dr if r.get("content"))
        if recent_dr
        else "（暂无记录）"
    )
    trace_text = (
        "\n".join(
            f"- {t['timestamp']} [{t.get('card_id', '')}] [{t['outcome']}] {t['session_summary']}"
            for t in recent_traces
        )
        if recent_traces
        else "（暂无历史推演轨迹）"
    )

    mode_header = {
        "point_out": "当前交互模式：mode=point_out（点破卡点）。严格遵守 point_out 的 3–5 句轻点拨原则，不直接摊开整篇完整证明。",
        "verify": "当前交互模式：mode=verify（核验草稿）。逐行或分步细致核对推导（含手写草稿图），标注「成立」「存在缺口」「条件遗漏」。",
        "recap": "当前交互模式：mode=recap（今日复盘）。输出不超过 200 字的温暖极简复盘，并给出 2–3 个明天优先回刷的条目编号。",
    }[mode_norm]

    if has_entry:
        secondary = str(entry.get("secondary") or "").strip()
        if mode_norm == "point_out":
            solution_block = (
                "【参考解答（仅作内部核验基准，严禁直接摊开整篇完整证明）】\n"
                f"{secondary or '（本题暂无参考解答文本）'}"
            )
        else:
            solution_block = (
                "【参考解答】\n"
                f"{secondary or '（本题暂无参考解答文本）'}"
            )
        tags_str = "、".join(str(t) for t in (entry.get("tags") or []))
        entry_meta = " · ".join(
            p
            for p in [
                subj_name,
                str(entry.get("chapterTitle") or ""),
                str(entry.get("sectionTitle") or ""),
                str(entry.get("topicTitle") or ""),
                str(entry.get("type") or ""),
                str(entry.get("difficulty") or ""),
            ]
            if p
        )
        entry_block = (
            "【当前条目】\n"
            f"编号：{entry.get('id', '')}\n"
            f"标题：{entry.get('title', '')}\n"
            f"归属：{entry_meta}\n"
            + (f"标签：{tags_str}\n" if tags_str else "")
            + f"陈述：\n{entry.get('primary', '')}\n\n"
            f"{solution_block}\n\n"
            f"【前置依赖链与边界约定（Atomic SKG）】\n{_build_atomic_skg_context(str(entry.get('id') or ''), graph_neighbors)}\n\n"
        )
    else:
        entry_block = "【当前条目】\n（当前未锁定具体条目，请基于下方全局进度、历史薄弱点与轨迹作答）\n\n"

    recap_block = ""
    if mode_norm == "recap" and isinstance(recap_context, dict) and recap_context:
        touched = recap_context.get("today_entries") or []
        touched_str = (
            "\n".join(
                f"- [{t.get('id', '')}] {t.get('title', '')}（{t.get('status', '')}）"
                for t in touched[:12]
                if isinstance(t, dict)
            )
            if touched
            else "（今日暂无新增标记条目）"
        )
        recap_block = (
            "【今日学习快照】\n"
            f"连续打卡：{recap_context.get('streak_days', 0)} 天｜当前等级：LV.{recap_context.get('level', 1)}｜到期复习：{recap_context.get('due_count', 0)} 条\n"
            f"今日触及条目：\n{touched_str}\n\n"
        )

    return (
        f"{ASUNA_BASE_SYSTEM_PROMPT}\n\n"
        f"{mode_header}\n\n"
        f"{entry_block}"
        f"{recap_block}"
        f"【历史薄弱点（Dw）】\n{dw_text}\n\n"
        f"【教学反思（Dr）】\n{dr_text}\n\n"
        f"【本条目历史轨迹】\n{trace_text}\n"
    )


_LATEX_T_COMMANDS = (
    "text", "theta", "times", "to", "tan", "triangle", "tau", "top", "tilde", "tfrac", "tag"
)
_LATEX_R_COMMANDS = ("right", "rho", "rangle", "rceil", "rfloor", "rightarrow", "Rightarrow")
_LATEX_N_COMMANDS = ("nabla", "neq", "not", "nu", "natural", "newline", "nmid")


def _repair_json_string_escapes(candidate: str) -> str:
    """容错修复大模型输出 JSON 中未双转义的 LaTeX 反斜杠（如 \\varepsilon、\\forall、\\sum）。"""
    out: list[str] = []
    in_string = False
    i = 0
    n = len(candidate)

    while i < n:
        ch = candidate[i]
        if not in_string:
            out.append(ch)
            if ch == '"':
                in_string = True
            i += 1
            continue

        if ch == '"':
            in_string = False
            out.append(ch)
            i += 1
            continue

        if ch == "\\":
            if i + 1 >= n:
                out.append("\\\\")
                i += 1
                continue
            nxt = candidate[i + 1]
            if nxt in ('"', "\\", "/"):
                out.append("\\" + nxt)
                i += 2
                continue
            if nxt == "u" and i + 5 < n and all(c in "0123456789abcdefABCDEF" for c in candidate[i + 2 : i + 6]):
                out.append(candidate[i : i + 6])
                i += 6
                continue
            tail = candidate[i + 1 :]
            if nxt in ("b", "f"):
                # 数学总结中 \b / \f 几乎总是未转义的 \forall / \frac / \beta / \binom
                if len(tail) > 1 and tail[1].isalpha():
                    out.append("\\\\" + nxt)
                    i += 2
                    continue
                out.append("\\" + nxt)
                i += 2
                continue
            if nxt == "t":
                if any(tail[1:].startswith(cmd[1:]) for cmd in _LATEX_T_COMMANDS):
                    out.append("\\\\t")
                    i += 2
                    continue
                out.append("\\t")
                i += 2
                continue
            if nxt == "r":
                if any(tail[1:].startswith(cmd[1:]) for cmd in _LATEX_R_COMMANDS):
                    out.append("\\\\r")
                    i += 2
                    continue
                out.append("\\r")
                i += 2
                continue
            if nxt == "n":
                if any(tail[1:].startswith(cmd[1:]) for cmd in _LATEX_N_COMMANDS):
                    out.append("\\\\n")
                    i += 2
                    continue
                out.append("\\n")
                i += 2
                continue
            # 其余所有非标准 JSON 转义（\varepsilon、\sum、\alpha、\underline 等）统一补双斜杠
            out.append("\\\\" + nxt)
            i += 2
            continue

        out.append(ch)
        i += 1

    repaired = "".join(out)
    # 顺带清理对象或数组末尾可能多出的尾逗号
    repaired = re.sub(r",\s*([}\]])", r"\1", repaired)
    return repaired


def _has_accidental_control_chars(obj: Any) -> bool:
    if isinstance(obj, str):
        return "\x08" in obj or "\x0c" in obj
    if isinstance(obj, list):
        return any(_has_accidental_control_chars(x) for x in obj)
    if isinstance(obj, dict):
        return any(_has_accidental_control_chars(v) for v in obj.values())
    return False


def _extract_json_object(raw_text: str) -> dict[str, Any]:
    text = str(raw_text or "").strip()
    if not text:
        raise ValueError("模型未返回可解析内容")
    # 剥离 ```json ... ``` 包裹
    fenced = re.search(r"```(?:json)?\s*([\s\S]*?)```", text, flags=re.IGNORECASE)
    if fenced:
        text = fenced.group(1).strip()
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1 or end <= start:
        raise ValueError("模型输出中未找到有效 JSON 对象")
    candidate = text[start : end + 1]
    try:
        parsed = json.loads(candidate)
        if not _has_accidental_control_chars(parsed):
            return parsed
    except json.JSONDecodeError:
        pass

    repaired = _repair_json_string_escapes(candidate)
    parsed = json.loads(repaired, strict=False)
    if not isinstance(parsed, dict):
        raise ValueError("模型输出 JSON 根节点必须为对象")
    return parsed


def _find_matching_weakness(
    weaknesses: list[dict[str, Any]],
    target_id: str,
    topic: str,
    subject: str,
    card_id: str,
) -> dict[str, Any] | None:
    if target_id:
        for w in weaknesses:
            if w["id"] == target_id:
                return w
    norm_topic = re.sub(r"\s+", "", topic.lower())
    for w in weaknesses:
        if w.get("subject") != subject:
            continue
        w_topic = re.sub(r"\s+", "", str(w.get("topic") or "").lower())
        if norm_topic and w_topic and (norm_topic == w_topic or norm_topic in w_topic or w_topic in norm_topic):
            if not card_id or card_id in (w.get("card_ids") or []) or norm_topic == w_topic:
                return w
    return None


def _distill_memory_with_llm(payload: dict[str, Any]) -> dict[str, Any]:
    cfg = _load_config()
    url = _build_completions_url(cfg["base_url"])
    api_key = cfg["api_key"]
    if not api_key and not _is_local_endpoint(cfg["base_url"]):
        raise ValueError("尚未配置 API Key，请先在「推演接口配置」中填写。")

    model_name = cfg["memory_model"] or cfg["model"]
    if not model_name:
        raise ValueError("尚未配置推演模型或记忆归档模型。")

    entry = payload.get("entry") if isinstance(payload.get("entry"), dict) else {}
    messages = payload.get("messages") if isinstance(payload.get("messages"), list) else []
    mode = str(payload.get("mode") or "hint")

    cleaned_turns = [
        f"{'学习者' if m.get('role') == 'user' else '批注'}：{str(m.get('content') or '').strip()}"
        for m in messages
        if isinstance(m, dict) and str(m.get("content") or "").strip()
    ]
    if not cleaned_turns:
        raise ValueError("当前推演草稿为空，无法归档。")

    card_id = str(entry.get("id") or "").strip()
    subject = str(entry.get("subject") or "math_analysis").strip()
    if subject not in ("math_analysis", "advanced_algebra"):
        subject = "math_analysis"

    memory_snapshot = _load_memory()
    matched_dw = _match_relevant_weaknesses(memory_snapshot, entry)
    dw_context = (
        "\n".join(
            f"- id={w['id']} | status={w['status']} | topic={w['topic']} | misconception={w['misconception']}"
            for w in matched_dw
        )
        if matched_dw
        else "（无）"
    )

    distill_system = (
        "你是学术记忆归档分析器，负责将学习者在考研数学条目下的演草推演对话提炼为严格 JSON。\n"
        "只输出一个合法 JSON 对象，不得包含 Markdown 以外的解释文字或表情符号。\n"
        "JSON Schema：\n"
        "{\n"
        '  "session_summary": "一句克制准确的学术总结（20-80字）",\n'
        '  "key_steps": ["本轮核心推导或暴露的关键步骤/节点，1-5条"],\n'
        '  "outcome": "resolved | partial | unresolved | explored",\n'
        '  "weakness_updates": [\n'
        "    {\n"
        '      "action": "add | progress | resolve | reopen",\n'
        '      "target_id": "若命中下方已有 Dw 则填其 id，否则留空字符串",\n'
        '      "topic": "具体数学知识点名称",\n'
        '      "misconception": "具体逻辑错因、边界遗漏或概念混淆",\n'
        '      "card_ids": ["关联条目ID"]\n'
        "    }\n"
        "  ],\n"
        '  "pedagogical_reflection": "可选：仅当对话体现出明确有效的提示策略或反复出现的审题习惯时写1句，否则空字符串"\n'
        "}\n"
        "严格规则：\n"
        "- 仅当学习者明确纠正了原有错因、并独立完成关键推导时，才可输出 outcome=resolved 且对对应 Dw 标记 action=resolve。\n"
        "- 若仅在提示下部分修正或思路尚未完整闭环，用 outcome=partial 与 action=progress。\n"
        "- 若暴露新错因用 action=add；若已掌握项再次犯错用 action=reopen。\n"
        "- 若本轮未暴露任何错因且无待更新薄弱点，weakness_updates 可为空数组 []。\n"
        "- 所有 JSON 字符串内的 LaTeX 反斜杠必须双写转义（例如 \\\\varepsilon、\\\\forall、\\\\sum）。"
    )

    distill_user = (
        f"条目：{card_id}｜{entry.get('title', '')}\n"
        f"学科：{subject}｜专题：{entry.get('topicTitle', '')}｜章节：{entry.get('chapterTitle', '')}\n"
        f"推演模式：{mode}\n"
        f"已有相关 Dw：\n{dw_context}\n\n"
        f"本轮对话记录：\n" + "\n\n".join(cleaned_turns)
    )

    req_body = {
        "model": model_name,
        "temperature": 0.1,
        "max_tokens": 1024,
        "stream": False,
        "messages": [
            {"role": "system", "content": distill_system},
            {"role": "user", "content": distill_user},
        ],
    }

    with _make_upstream_request(url, api_key, req_body, timeout=60.0) as resp:
        resp_json = json.loads(resp.read().decode("utf-8"))

    choices = resp_json.get("choices") or []
    content = ""
    if choices and isinstance(choices[0], dict):
        msg = choices[0].get("message") or {}
        content = str(msg.get("content") or "")
    parsed = _extract_json_object(content)

    now_iso = _utc_now_iso()
    trace_id = f"tr_{uuid.uuid4().hex[:8]}"
    outcome = str(parsed.get("outcome") or "explored").strip()
    if outcome not in VALID_TRACE_OUTCOMES:
        outcome = "explored"

    new_trace = _normalize_trace_item(
        {
            "id": trace_id,
            "card_id": card_id,
            "subject": subject,
            "session_summary": str(parsed.get("session_summary") or "完成一轮演草推敲。").strip(),
            "key_steps": parsed.get("key_steps") or [],
            "outcome": outcome,
            "timestamp": now_iso,
        }
    )

    with _memory_lock:
        mem = _load_memory_unlocked()
        mem["profile"]["session_count"] = int(mem["profile"].get("session_count") or 0) + 1
        if new_trace:
            mem["traces"].append(new_trace)
            if len(mem["traces"]) > MAX_TRACES:
                mem["traces"] = mem["traces"][-MAX_TRACES:]

        weaknesses = mem["profile"]["weaknesses"]
        resolved_weaknesses: list[dict[str, Any]] = []
        raw_updates = parsed.get("weakness_updates") or []
        if isinstance(raw_updates, list):
            for upd in raw_updates:
                if not isinstance(upd, dict):
                    continue
                action = str(upd.get("action") or "add").strip().lower()
                target_id = str(upd.get("target_id") or "").strip()
                topic = str(upd.get("topic") or entry.get("topicTitle") or entry.get("title") or "").strip()
                misconception = str(upd.get("misconception") or "").strip()
                upd_cards = [str(c).strip() for c in (upd.get("card_ids") or []) if str(c).strip()]
                if card_id and card_id not in upd_cards:
                    upd_cards.insert(0, card_id)

                existing = _find_matching_weakness(weaknesses, target_id, topic, subject, card_id)

                if action == "resolve":
                    # 仅当学习者明确纠正错因并独立完成关键推导时跃迁为 known_well
                    if existing and outcome == "resolved":
                        prev_status = existing.get("status", "unknown")
                        prev_ev_cnt = len(existing.get("evidence_trace_ids") or [])
                        existing["status"] = "known_well"
                        existing["resolved_streak"] = int(existing.get("resolved_streak") or 0) + 1
                        existing["updated_at"] = now_iso
                        for cid in upd_cards:
                            if cid not in existing["card_ids"]:
                                existing["card_ids"].append(cid)
                        if trace_id not in existing["evidence_trace_ids"]:
                            existing["evidence_trace_ids"].append(trace_id)
                        if prev_status != "known_well":
                            resolved_weaknesses.append(
                                {
                                    "id": existing["id"],
                                    "topic": existing.get("topic", ""),
                                    "repeated": prev_ev_cnt >= 2,
                                }
                            )
                elif action == "progress":
                    if existing:
                        if existing["status"] == "unknown":
                            existing["status"] = "partially_known"
                        if misconception:
                            existing["misconception"] = misconception
                        existing["updated_at"] = now_iso
                        for cid in upd_cards:
                            if cid not in existing["card_ids"]:
                                existing["card_ids"].append(cid)
                        if trace_id not in existing["evidence_trace_ids"]:
                            existing["evidence_trace_ids"].append(trace_id)
                    elif misconception or topic:
                        nw = _normalize_weakness_item(
                            {
                                "id": f"dw_{uuid.uuid4().hex[:8]}",
                                "topic": topic,
                                "subject": subject,
                                "card_ids": upd_cards,
                                "status": "partially_known",
                                "misconception": misconception or "思路尚待独立闭环",
                                "evidence_trace_ids": [trace_id],
                                "resolved_streak": 0,
                                "updated_at": now_iso,
                            }
                        )
                        if nw:
                            weaknesses.append(nw)
                else:  # add / reopen
                    if existing:
                        existing["status"] = "unknown"
                        existing["resolved_streak"] = 0
                        if misconception:
                            existing["misconception"] = misconception
                        existing["updated_at"] = now_iso
                        for cid in upd_cards:
                            if cid not in existing["card_ids"]:
                                existing["card_ids"].append(cid)
                        if trace_id not in existing["evidence_trace_ids"]:
                            existing["evidence_trace_ids"].append(trace_id)
                    elif misconception or topic:
                        nw = _normalize_weakness_item(
                            {
                                "id": f"dw_{uuid.uuid4().hex[:8]}",
                                "topic": topic,
                                "subject": subject,
                                "card_ids": upd_cards,
                                "status": "unknown",
                                "misconception": misconception or "推导存在逻辑缺口或条件遗漏",
                                "evidence_trace_ids": [trace_id],
                                "resolved_streak": 0,
                                "updated_at": now_iso,
                            }
                        )
                        if nw:
                            weaknesses.append(nw)

        refl_text = str(parsed.get("pedagogical_reflection") or "").strip()
        if refl_text:
            refl_norm = re.sub(r"\s+", " ", refl_text).lower()
            existing_norms = {
                re.sub(r"\s+", " ", str(r.get("content") or "")).lower()
                for r in mem["profile"]["pedagogical_reflections"]
            }
            if refl_norm not in existing_norms:
                nr = _normalize_reflection_item(
                    {"id": f"dr_{uuid.uuid4().hex[:8]}", "content": refl_text, "updated_at": now_iso}
                )
                if nr:
                    mem["profile"]["pedagogical_reflections"].append(nr)
                    if len(mem["profile"]["pedagogical_reflections"]) > MAX_REFLECTIONS:
                        mem["profile"]["pedagogical_reflections"] = mem["profile"]["pedagogical_reflections"][
                            -MAX_REFLECTIONS:
                        ]

        normalized = _normalize_memory(mem)
        _write_memory_with_history(normalized, force_pre_shrink=False)
        return {
            "ok": True,
            "trace": new_trace,
            "memory": normalized,
            "resolved_weaknesses": resolved_weaknesses,
        }


def _read_json_body(handler: Any) -> dict[str, Any]:
    length_raw = handler.headers.get("Content-Length", "0")
    try:
        length = int(length_raw)
    except ValueError:
        raise ValueError("Invalid Content-Length")
    if length <= 0 or length > MAX_BODY_BYTES:
        raise ValueError("Invalid payload size")
    raw = handler.rfile.read(length)
    parsed = json.loads(raw.decode("utf-8"))
    if not isinstance(parsed, dict):
        raise ValueError("Payload must be a JSON object")
    return parsed


def _send_sse_event(handler: Any, data_str: str) -> bool:
    try:
        payload = f"data: {data_str}\n\n".encode("utf-8")
        handler.wfile.write(payload)
        handler.wfile.flush()
        return True
    except (BrokenPipeError, ConnectionResetError, OSError):
        return False


def _validate_image_data_url(raw_val: Any) -> str:
    url = str(raw_val or "").strip()
    if not url:
        return ""
    if not re.match(r"^data:image/[a-zA-Z0-9.+-]+;base64,[A-Za-z0-9+/=\s]+$", url):
        raise ValueError("草稿图片格式无效，仅支持 data:image/*;base64 载荷。")
    if len(url.encode("utf-8")) > MAX_IMAGE_DATA_URL_BYTES:
        raise ValueError("草稿图片超过 6MB 上限，请压缩后再粘贴。")
    return url


def _handle_ai_chat_stream(handler: Any, payload: dict[str, Any]) -> None:
    cfg = _load_config()
    try:
        url = _build_completions_url(cfg["base_url"])
    except ValueError as exc:
        handler._send_json(400, {"ok": False, "error": str(exc)})
        return

    api_key = cfg["api_key"]
    if not api_key and not _is_local_endpoint(cfg["base_url"]):
        handler._send_json(400, {"ok": False, "error": "尚未配置 API Key，请先打开「推演接口配置」。"})
        return

    mode = _normalize_tutor_mode(payload.get("mode") or "point_out")
    entry = payload.get("entry") if isinstance(payload.get("entry"), dict) else {}
    graph_neighbors = payload.get("graph_neighbors") or []
    recap_context = payload.get("recap_context") if isinstance(payload.get("recap_context"), dict) else None
    raw_messages = payload.get("messages") if isinstance(payload.get("messages"), list) else []

    chat_messages: list[dict[str, Any]] = []
    last_user_idx = -1
    raw_last_image = ""

    sliced_msgs = raw_messages[-16:]
    for idx, m in enumerate(sliced_msgs):
        if not isinstance(m, dict):
            continue
        role = "assistant" if m.get("role") == "assistant" else "user"
        content = str(m.get("content") or "").strip()
        img_url = str(m.get("image_data_url") or "").strip() if role == "user" else ""
        if content or img_url:
            chat_messages.append({"role": role, "content": content})
            if role == "user":
                last_user_idx = len(chat_messages) - 1
                if img_url:
                    raw_last_image = img_url

    top_image = str(payload.get("image_data_url") or "").strip()
    if top_image and not raw_last_image:
        raw_last_image = top_image

    if not chat_messages:
        fallback_input = str(payload.get("user_input") or "").strip()
        if fallback_input or raw_last_image:
            chat_messages.append({"role": "user", "content": fallback_input})
            last_user_idx = 0

    if not chat_messages:
        handler._send_json(400, {"ok": False, "error": "推演输入不能为空。"})
        return

    has_image = False
    if raw_last_image and last_user_idx >= 0:
        try:
            valid_image = _validate_image_data_url(raw_last_image)
        except ValueError as exc:
            handler._send_json(400, {"ok": False, "error": str(exc)})
            return
        if valid_image:
            has_image = True
            text_part = str(chat_messages[last_user_idx].get("content") or "").strip()
            if not text_part:
                text_part = "请帮我逐行核验这张手写草稿中的推导步骤。"
            chat_messages[last_user_idx] = {
                "role": "user",
                "content": [
                    {"type": "text", "text": text_part},
                    {"type": "image_url", "image_url": {"url": valid_image}},
                ],
            }

    model_name = (cfg.get("vision_model") or cfg["model"]) if has_image else cfg["model"]
    if not model_name:
        handler._send_json(400, {"ok": False, "error": "尚未配置推演模型名称。"})
        return

    memory = _load_memory()
    system_prompt = _build_tutor_system_prompt(
        mode,
        entry,
        graph_neighbors,
        memory,
        recap_context=recap_context,
    )

    upstream_payload = {
        "model": model_name,
        "temperature": cfg["temperature"],
        "stream": True,
        "messages": [{"role": "system", "content": system_prompt}, *chat_messages],
    }

    try:
        upstream_resp = _make_upstream_request(url, api_key, upstream_payload, timeout=120.0)
    except urllib.error.HTTPError as exc:
        handler._send_json(502, {"ok": False, "error": _format_http_error(exc)})
        return
    except urllib.error.URLError as exc:
        handler._send_json(502, {"ok": False, "error": f"连接上游接口失败：{exc.reason}"})
        return
    except Exception as exc:
        handler._send_json(502, {"ok": False, "error": f"请求推演接口异常：{exc}"})
        return

    handler.send_response(200)
    handler.send_header("Content-Type", "text/event-stream; charset=utf-8")
    handler.send_header("Cache-Control", "no-cache, no-store")
    handler.send_header("X-Accel-Buffering", "no")
    handler.end_headers()

    saw_done = False
    try:
        with upstream_resp:
            for raw_line in upstream_resp:
                line = raw_line.decode("utf-8", errors="replace").rstrip("\r\n")
                if not line or line.startswith(":"):
                    continue
                if line.startswith("data:"):
                    data_part = line[5:].strip()
                    if not data_part:
                        continue
                    if data_part == "[DONE]":
                        saw_done = True
                        _send_sse_event(handler, "[DONE]")
                        break
                    if not _send_sse_event(handler, data_part):
                        break
        if not saw_done:
            _send_sse_event(handler, "[DONE]")
    except (BrokenPipeError, ConnectionResetError, OSError):
        pass
    except Exception as exc:
        err_json = json.dumps({"error": str(exc)}, ensure_ascii=False)
        _send_sse_event(handler, err_json)
        _send_sse_event(handler, "[DONE]")


def _handle_ai_test(payload: dict[str, Any]) -> tuple[int, dict[str, Any]]:
    saved = _load_config()
    base_url = str(payload.get("base_url") or saved["base_url"]).strip().rstrip("/")
    model_name = str(payload.get("model") or saved["model"]).strip()
    incoming_key = str(payload.get("api_key") or "").strip()
    same_origin = _url_origin(base_url) == _url_origin(saved.get("base_url") or "")
    api_key = "" if payload.get("clear_api_key") else (incoming_key or (saved["api_key"] if same_origin else ""))

    url = _build_completions_url(base_url)
    if not api_key and not _is_local_endpoint(base_url):
        return 400, {"ok": False, "error": "尚未填写 API Key。"}
    if not model_name:
        return 400, {"ok": False, "error": "尚未填写模型名称。"}

    test_body = {
        "model": model_name,
        "messages": [{"role": "user", "content": "ping"}],
        "max_tokens": 8,
        "temperature": 0,
        "stream": False,
    }
    t0 = time.monotonic()
    try:
        with _make_upstream_request(url, api_key, test_body, timeout=20.0) as resp:
            raw_data = resp.read().decode("utf-8", errors="replace")
        latency_ms = int((time.monotonic() - t0) * 1000)
        parsed = json.loads(raw_data)
        preview = ""
        choices = parsed.get("choices") or []
        if choices and isinstance(choices[0], dict):
            msg = choices[0].get("message") or {}
            preview = str(msg.get("content") or "").strip()[:60]
        return 200, {
            "ok": True,
            "model": parsed.get("model") or model_name,
            "latency_ms": latency_ms,
            "reply_preview": preview,
        }
    except urllib.error.HTTPError as exc:
        return 502, {"ok": False, "error": _format_http_error(exc)}
    except urllib.error.URLError as exc:
        return 502, {"ok": False, "error": f"网络不可达或地址无效：{exc.reason}"}
    except Exception as exc:
        return 502, {"ok": False, "error": f"连通性测试异常：{exc}"}


def _handle_ai_greeting(payload: dict[str, Any]) -> tuple[int, dict[str, Any]]:
    cfg = _load_config()
    api_key = cfg["api_key"]
    if not api_key and not _is_local_endpoint(cfg["base_url"]):
        return 200, {"ok": False, "fallback": True}

    model_name = cfg.get("memory_model") or cfg.get("model") or ""
    if not model_name:
        return 200, {"ok": False, "fallback": True}

    try:
        url = _build_completions_url(cfg["base_url"])
    except ValueError:
        return 200, {"ok": False, "fallback": True}

    time_slot = str(payload.get("time_slot") or "").strip()
    streak_days = int(payload.get("streak_days") or 0)
    level = int(payload.get("level") or 1)
    due_count = int(payload.get("due_count") or 0)
    last_subject_chapter = str(payload.get("last_subject_chapter") or "").strip()
    top_weakness_topic = str(payload.get("top_weakness_topic") or "").strip()

    user_snapshot = (
        f"当前时段：{time_slot or '常规时段'}\n"
        f"连续打卡：{streak_days} 天\n"
        f"当前等级：LV.{level}\n"
        f"到期复习条数：{due_count}\n"
        f"最近停留章节：{last_subject_chapter or '无'}\n"
        f"高优待攻克薄弱点：{top_weakness_topic or '无'}"
    )

    req_body = {
        "model": model_name,
        "temperature": 0.35,
        "max_tokens": 80,
        "stream": False,
        "messages": [
            {"role": "system", "content": ASUNA_GREETING_SYSTEM_PROMPT},
            {"role": "user", "content": user_snapshot},
        ],
    }
    try:
        with _make_upstream_request(url, api_key, req_body, timeout=6.0) as resp:
            raw_data = resp.read().decode("utf-8", errors="replace")
        parsed = json.loads(raw_data)
        choices = parsed.get("choices") or []
        content = ""
        if choices and isinstance(choices[0], dict):
            msg = choices[0].get("message") or {}
            content = str(msg.get("content") or "").strip()
        content = re.sub(r"\s+", " ", content).strip(" \"'“”‘’「」『』")
        if not content:
            return 200, {"ok": False, "fallback": True}
        if len(content) > 55:
            content = content[:55].rstrip("，、； ") + "。"
        return 200, {"ok": True, "greeting": content}
    except Exception:
        return 200, {"ok": False, "fallback": True}


def _send_text(handler: Any, status: int, text: str, content_type: str = "text/plain; charset=utf-8") -> None:
    body = text.encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", content_type)
    handler.send_header("Content-Length", str(len(body)))
    handler.send_header("Cache-Control", "no-store")
    handler.end_headers()
    handler.wfile.write(body)


def _render_entry_agent_markdown(kb: dict[str, Any], entry: dict[str, Any]) -> str:
    eid = entry["id"]
    entries_by_id = kb["entries_by_id"]
    refuted_by = kb["refuted_by"]
    used_by = kb["used_by"]
    lines = [
        f"# [{eid}] {entry.get('title', '')}",
        "",
        f"- **学科**: {entry.get('subject', '')}",
        f"- **类别**: {entry.get('category', '')} ({entry.get('type', '')})",
        f"- **章节**: {entry.get('chapterTitle', '')} · {entry.get('sectionTitle', '')}",
        f"- **来源**: {entry.get('sourceLabel', '')}" + (f" ({entry.get('origin')})" if entry.get("origin") else ""),
    ]
    if entry.get("uses_ids"):
        lines.append(f"- **前置依赖 (`uses_ids`)**: {', '.join(entry['uses_ids'])}")
    if entry.get("equiv_ids"):
        lines.append(f"- **逻辑等价 (`equiv_ids`)**: {', '.join(entry['equiv_ids'])}")
    if entry.get("related_knowledge_ids"):
        lines.append(f"- **关联定理 (`related_knowledge_ids`)**: {', '.join(entry['related_knowledge_ids'])}")
    if used_by.get(eid):
        lines.append(f"- **下游推演 (`used_by`)**: {', '.join(used_by[eid][:12])}")
    lines.extend(["", "## 陈述 / 题干", "", str(entry.get("primary") or "").strip(), ""])

    if entry.get("refutes"):
        lines.extend(["## 证伪目标与缺失条件", ""])
        for rf in entry["refutes"]:
            te = entries_by_id.get(rf["target_id"], {})
            lines.append(f"- 证伪 `{rf['target_id']}` ({te.get('title', '')})：{rf['condition']}")
        lines.append("")

    if refuted_by.get(eid):
        lines.extend(["## 边界反例警示", ""])
        for rb in refuted_by[eid]:
            lines.append(f"- `{rb['id']}` ({rb['title']})：{rb['condition']}")
        lines.append("")

    if entry.get("hint"):
        lines.extend(["## 破题提示", "", str(entry["hint"]).strip(), ""])

    if entry.get("proofs"):
        lines.extend(["## 多证法 / 多解法（结构化解耦）", ""])
        if entry.get("proof_preamble"):
            lines.extend([str(entry["proof_preamble"]).strip(), ""])
        for p in entry["proofs"]:
            u_note = f"（调用：{', '.join(p['uses_ids'])}）" if p.get("uses_ids") else ""
            lines.extend([f"### {p['label']}{u_note}", "", str(p["content"]).strip(), ""])
    elif entry.get("secondary"):
        lines.extend(["## 证明 / 解答", "", str(entry["secondary"]).strip(), ""])

    return "\n".join(lines).rstrip() + "\n"


def _build_kb_subgraph(kb: dict[str, Any], center_id: str, hops: int = 2) -> dict[str, Any]:
    entries_by_id = kb["entries_by_id"]
    used_by = kb["used_by"]
    refuted_by = kb["refuted_by"]
    problems_by_k = kb["problems_by_k"]
    center = entries_by_id[center_id]

    visited_ids: set[str] = {center_id}
    edges: list[dict[str, str]] = []
    seen_edges: set[tuple[str, str, str]] = set()

    def add_edge(src: str, dst: str, kind: str, label: str = "") -> None:
        if src not in entries_by_id or dst not in entries_by_id:
            return
        key = (src, dst, kind)
        if key in seen_edges:
            return
        seen_edges.add(key)
        visited_ids.add(src)
        visited_ids.add(dst)
        edges.append({"from": src, "to": dst, "type": kind, "label": label})

    if center.get("category") == "knowledge":
        u1_list = list(center.get("uses_ids") or [])
        for u1 in u1_list:
            add_edge(u1, center_id, "uses", "前置依赖")
            if hops >= 2:
                for u2 in (entries_by_id.get(u1, {}).get("uses_ids") or [])[:4]:
                    add_edge(u2, u1, "uses", "二级前置")
        for eq in center.get("equiv_ids") or []:
            add_edge(center_id, eq, "equiv", "逻辑等价")
        for rf in center.get("refutes") or []:
            add_edge(center_id, rf["target_id"], "refutes", rf.get("condition", ""))
        for rb in refuted_by.get(center_id) or []:
            add_edge(rb["id"], center_id, "refutes", rb.get("condition", ""))
        for dep in (used_by.get(center_id) or [])[:8]:
            add_edge(center_id, dep, "uses", "下游推演")
        for pid in (problems_by_k.get(center_id) or [])[:6]:
            add_edge(center_id, pid, "applies_to", "代表应用题")
    else:
        for kid in center.get("related_knowledge_ids") or []:
            add_edge(kid, center_id, "applies_to", "核心破题定理")
            if hops >= 2:
                for u1 in (entries_by_id.get(kid, {}).get("uses_ids") or [])[:3]:
                    add_edge(u1, kid, "uses", "前置定义")
                for rb in (refuted_by.get(kid) or [])[:2]:
                    add_edge(rb["id"], kid, "refutes", rb.get("condition", ""))

    nodes = [
        {
            "id": nid,
            "subject": entries_by_id[nid].get("subject", ""),
            "category": entries_by_id[nid].get("category", ""),
            "type": entries_by_id[nid].get("type", ""),
            "title": entries_by_id[nid].get("title", ""),
            "is_center": nid == center_id,
        }
        for nid in sorted(visited_ids, key=lambda x: (0 if x == center_id else 1, x))
    ]
    return {"ok": True, "center_id": center_id, "hops": hops, "nodes": nodes, "edges": edges}


def _search_kb_bm25(
    kb: dict[str, Any],
    query: str,
    subject: str = "",
    category: str = "",
    limit: int = 15,
) -> list[dict[str, Any]]:
    q_raw = str(query or "").strip()
    if not q_raw:
        return []
    entries_by_id = kb["entries_by_id"]
    # 若直接输入精确 ID（或历史重定向 ID），置顶返回
    exact_id = _resolve_kb_entry_id(kb, q_raw) or _resolve_kb_entry_id(kb, q_raw.upper())
    q_toks = _tokenize_kb_query(q_raw)
    df = kb["df"]
    doc_tfs = kb["doc_tfs"]
    doc_lens = kb["doc_lens"]
    avg_len = kb["avg_len"]
    n_docs = max(1, len(entries_by_id))

    scored: list[tuple[float, dict[str, Any]]] = []
    q_lower = q_raw.lower()
    for e in kb["ordered_entries"]:
        if subject and e.get("subject") != subject:
            continue
        if category and e.get("category") != category:
            continue
        eid = e["id"]
        score = 0.0
        if exact_id and eid == exact_id:
            score += 100.0
        if q_lower in str(e.get("title") or "").lower():
            score += 12.0
        tf_map = doc_tfs[eid]
        dl = doc_lens[eid]
        for tok in q_toks:
            tf = tf_map.get(tok, 0)
            if tf <= 0:
                continue
            freq = df.get(tok, 1)
            idf = math.log(1.0 + (n_docs - freq + 0.5) / (freq + 0.5))
            denom = tf + 1.5 * (1.0 - 0.75 + 0.75 * dl / avg_len)
            score += idf * (tf * 2.5) / denom
        if score > 0:
            scored.append((score, e))

    scored.sort(key=lambda pair: -pair[0])
    results: list[dict[str, Any]] = []
    for sc, e in scored[:limit]:
        results.append(
            {
                "id": e["id"],
                "score": round(sc, 3),
                "subject": e.get("subject", ""),
                "category": e.get("category", ""),
                "type": e.get("type", ""),
                "title": e.get("title", ""),
                "chapterNumber": e.get("chapterNumber"),
                "sectionId": e.get("sectionId", ""),
                "snippet": _compact_one_line(e.get("primary", ""), 180),
                "uses_ids": e.get("uses_ids") or [],
                "related_knowledge_ids": e.get("related_knowledge_ids") or [],
            }
        )
    return results


def handle_get(handler: Any, path_only: str) -> bool:
    if path_only in ("/llms.txt", "/api/kb/llms.txt"):
        llms_path = KB_DIR / "llms.txt"
        if not llms_path.is_file():
            llms_path = APP_DIR / "llms.txt"
        if llms_path.is_file():
            _send_text(handler, 200, llms_path.read_text(encoding="utf-8"), "text/plain; charset=utf-8")
        else:
            handler._send_json(404, {"ok": False, "error": "llms.txt not built yet"})
        return True

    if path_only == "/api/kb/notations.json":
        kb = _get_kb_index()
        handler._send_json(200, {"ok": True, **kb["registry"]})
        return True

    if path_only == "/api/kb/nodes.json":
        kb = _get_kb_index()
        qs = urllib.parse.parse_qs(urllib.parse.urlsplit(getattr(handler, "path", "")).query)
        subj_f = (qs.get("subject") or [""])[0].strip()
        cat_f = (qs.get("category") or [""])[0].strip()
        type_f = (qs.get("type") or [""])[0].strip()
        nodes_out = []
        for e in kb["ordered_entries"]:
            if subj_f and e.get("subject") != subj_f:
                continue
            if cat_f and e.get("category") != cat_f:
                continue
            if type_f and e.get("type") != type_f:
                continue
            item_meta: dict[str, Any] = {
                "id": e["id"],
                "subject": e.get("subject", ""),
                "category": e.get("category", ""),
                "type": e.get("type", ""),
                "title": e.get("title", ""),
                "chapterNumber": e.get("chapterNumber"),
                "sectionId": e.get("sectionId", ""),
            }
            if e.get("uses_ids"):
                item_meta["uses_ids"] = e["uses_ids"]
            if e.get("equiv_ids"):
                item_meta["equiv_ids"] = e["equiv_ids"]
            if e.get("refutes"):
                item_meta["refutes"] = e["refutes"]
            if e.get("related_knowledge_ids"):
                item_meta["related_knowledge_ids"] = e["related_knowledge_ids"]
            if e.get("proofs"):
                item_meta["proof_count"] = len(e["proofs"])
            nodes_out.append(item_meta)
        handler._send_json(200, {"ok": True, "count": len(nodes_out), "nodes": nodes_out})
        return True

    if path_only == "/api/kb/search":
        kb = _get_kb_index()
        qs = urllib.parse.parse_qs(urllib.parse.urlsplit(getattr(handler, "path", "")).query)
        q = (qs.get("q") or [""])[0].strip()
        subj_f = (qs.get("subject") or [""])[0].strip()
        cat_f = (qs.get("category") or [""])[0].strip()
        try:
            lim = max(1, min(50, int((qs.get("limit") or ["15"])[0])))
        except ValueError:
            lim = 15
        hits = _search_kb_bm25(kb, q, subject=subj_f, category=cat_f, limit=lim)
        handler._send_json(200, {"ok": True, "query": q, "count": len(hits), "results": hits})
        return True

    if path_only.startswith("/api/kb/subgraph/"):
        kb = _get_kb_index()
        raw_id = urllib.parse.unquote(path_only[len("/api/kb/subgraph/") :]).strip()
        if raw_id.endswith(".json"):
            raw_id = raw_id[:-5]
        resolved = _resolve_kb_entry_id(kb, raw_id)
        if not resolved:
            handler._send_json(404, {"ok": False, "error": f"Entry not found: {raw_id}"})
            return True
        qs = urllib.parse.parse_qs(urllib.parse.urlsplit(getattr(handler, "path", "")).query)
        try:
            hops = max(1, min(2, int((qs.get("hops") or ["2"])[0])))
        except ValueError:
            hops = 2
        handler._send_json(200, _build_kb_subgraph(kb, resolved, hops=hops))
        return True

    if path_only.startswith("/api/kb/entry/"):
        kb = _get_kb_index()
        tail = urllib.parse.unquote(path_only[len("/api/kb/entry/") :]).strip()
        fmt = "json"
        if tail.endswith(".md"):
            fmt = "md"
            raw_id = tail[:-3]
        elif tail.endswith(".json"):
            raw_id = tail[:-5]
        else:
            raw_id = tail
        resolved = _resolve_kb_entry_id(kb, raw_id)
        if not resolved:
            handler._send_json(404, {"ok": False, "error": f"Entry not found: {raw_id}"})
            return True
        entry = kb["entries_by_id"][resolved]
        if fmt == "md":
            _send_text(handler, 200, _render_entry_agent_markdown(kb, entry), "text/markdown; charset=utf-8")
            return True
        enriched = dict(entry)
        if resolved != raw_id:
            enriched["redirected_from"] = raw_id
        enriched["incoming_edges"] = {
            "used_by_ids": kb["used_by"].get(resolved, []),
            "refuted_by": kb["refuted_by"].get(resolved, []),
            "attached_problem_ids": kb["problems_by_k"].get(resolved, [])[:20],
        }
        if entry.get("notation_ids"):
            enriched["notations"] = [
                kb["notations_by_id"][nid]
                for nid in entry["notation_ids"]
                if nid in kb["notations_by_id"]
            ]
        handler._send_json(200, {"ok": True, "entry": enriched})
        return True

    if path_only == "/api/ai/config":
        cfg = _load_config()
        handler._send_json(200, _public_config(cfg))
        return True

    if path_only == "/api/memory":
        mem = _load_memory()
        handler._send_json(200, {"ok": True, **mem})
        return True

    return False


def handle_post(handler: Any, path_only: str) -> bool:
    if path_only == "/api/ai/config":
        try:
            payload = _read_json_body(handler)
            res = _save_config(payload)
            handler._send_json(200, res)
        except Exception as exc:
            handler._send_json(400, {"ok": False, "error": str(exc)})
        return True

    if path_only == "/api/ai/test":
        try:
            length = int(handler.headers.get("Content-Length", "0") or "0")
            payload = _read_json_body(handler) if length > 0 else {}
            status, res = _handle_ai_test(payload)
            handler._send_json(status, res)
        except Exception as exc:
            handler._send_json(400, {"ok": False, "error": str(exc)})
        return True

    if path_only == "/api/ai/greeting":
        try:
            length = int(handler.headers.get("Content-Length", "0") or "0")
            payload = _read_json_body(handler) if length > 0 else {}
            status, res = _handle_ai_greeting(payload)
            handler._send_json(status, res)
        except Exception:
            handler._send_json(200, {"ok": False, "fallback": True})
        return True

    if path_only == "/api/ai/chat":
        try:
            payload = _read_json_body(handler)
        except Exception as exc:
            handler._send_json(400, {"ok": False, "error": str(exc)})
            return True
        _handle_ai_chat_stream(handler, payload)
        return True

    if path_only == "/api/memory":
        try:
            payload = _read_json_body(handler)
            saved = _save_memory(payload)
            handler._send_json(200, {"ok": True, **saved})
        except Exception as exc:
            handler._send_json(400, {"ok": False, "error": str(exc)})
        return True

    if path_only == "/api/memory/distill":
        try:
            payload = _read_json_body(handler)
            res = _distill_memory_with_llm(payload)
            handler._send_json(200, res)
        except urllib.error.HTTPError as exc:
            handler._send_json(502, {"ok": False, "error": _format_http_error(exc)})
        except urllib.error.URLError as exc:
            handler._send_json(502, {"ok": False, "error": f"连接归档模型失败：{exc.reason}"})
        except Exception as exc:
            handler._send_json(400, {"ok": False, "error": str(exc)})
        return True

    return False
