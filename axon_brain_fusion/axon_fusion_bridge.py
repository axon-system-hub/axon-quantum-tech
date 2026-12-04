#!/usr/bin/env python3
"""
AXON 4-Tier Brain Fusion Bridge v2.0 (Neuroscience SOTA Edition)
================================================================
Integrates:
  L0 (Sensory Cortex):     KIRI (DuckDB + FTS + AST + Git Co-change)
  L1 (Hippocampus):        Claude-Mem (Local SQLite + Hooks, no cloud)
  L2 (Temporal Neocortex): AXON LanceDB + gbrain-postgres + Proven Ledgers
  L3 (Prefrontal Cortex):  AXON Ontology + Meta-Cognitive Engine

Neuroscience mechanisms (2025-2026 SOTA):
  1. Ebbinghaus / FSRS Retention Decay & Active Forgetting (ZenBrain / SCM)
  2. Bi-Temporal Versioning & Proactive Interference Resolution (Graphiti / SleepGate)
  3. Hebbian Plasticity & Homeostatic Synaptic Downscaling (EngramRAG)
  4. Offline Dreaming Consolidation Cycle (`dream`: NREM + REM)
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import socket
import sqlite3
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

# Canonical local paths
HOME = Path.home()
KIRI_ROOT = Path(r"D:\kiri")
CLAUDE_MEM_ROOT = Path(r"D:\claude-mem")
CLAUDE_MEM_HOME = HOME / ".claude-mem"
CLAUDE_MEM_DB = CLAUDE_MEM_HOME / "claude-mem.db"
CLAUDE_MEM_SETTINGS = CLAUDE_MEM_HOME / "settings.json"

AXON_PERSISTENCE = Path(r"H:\.hermes\axon_persistence")
AXON_ONTOLOGY_DB = AXON_PERSISTENCE / "ontology" / "ontology.db"
AXON_DAILY_LEDGER = AXON_PERSISTENCE / "daily_proven_ledger.jsonl"
AXON_STAGING_LEDGER = AXON_PERSISTENCE / "fusion_staged_observations.jsonl"
AXON_META_DB = HOME / ".gemini" / "antigravity" / "scratch" / "axon_meta_cognitive_memory" / "meta_knowledge_store.db"

FUSION_DIR = Path(r"D:\AxonMemoryOS\fusion")
OBSIDIAN_VAULT = Path(r"D:\obsidian\axon")
OBSIDIAN_BRAIN_DIR = OBSIDIAN_VAULT / "Brain_Fusion"
OBSIDIAN_PROMOTED_DIR = OBSIDIAN_BRAIN_DIR / "Promoted"
BRAIN_ROUTER_FILE = FUSION_DIR / "brain_router.json"
WATERMARK_FILE = FUSION_DIR / "promotion_watermark.json"
PROMOTED_QUEUE_FILE = FUSION_DIR / "promoted_queue.jsonl"
FORGOTTEN_ARCHIVE_FILE = FUSION_DIR / "archived_forgetting.jsonl"
HEBBIAN_WEIGHTS_FILE = FUSION_DIR / "hebbian_weights.json"
DREAM_REPORT_FILE = FUSION_DIR / "last_dream_report.json"

DEFAULT_PROMOTE_TYPES = {"decision", "bugfix", "feature", "discovery", "refactor", "architecture"}

# Base stability S0 (in days) per observation type for Ebbinghaus decay R(t) = exp(-t / S)
TYPE_BASE_STABILITY_DAYS = {
    "architecture": 45.0,
    "decision": 30.0,
    "bugfix": 21.0,
    "discovery": 21.0,
    "feature": 14.0,
    "refactor": 14.0,
    "observation": 7.0,
}

TOKEN_RE = re.compile(r"[a-zA-Z0-9_가-힣]{2,}")


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def parse_iso(ts: str | None) -> datetime:
    if not ts:
        return utc_now()
    try:
        dt = datetime.fromisoformat(ts.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt
    except Exception:
        return utc_now()


def tokenize(text: str) -> set[str]:
    return {m.group(0).lower() for m in TOKEN_RE.finditer(text or "")}


def jaccard_similarity(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    union = a | b
    return len(a & b) / len(union) if union else 0.0


def compute_retention(item: dict[str, Any], now: datetime | None = None) -> float:
    """Ebbinghaus/FSRS-inspired retention R(t) = exp(-t / S)."""
    now = now or utc_now()
    obs_type = str(item.get("obs_type") or "observation").lower()
    base_s = TYPE_BASE_STABILITY_DAYS.get(obs_type, 7.0)
    access_count = int(item.get("access_count", 0))
    stability = base_s * (1.0 + 0.5 * access_count)

    ref_ts = item.get("last_accessed_at") or item.get("promoted_at") or item.get("created_at")
    elapsed_days = max(0.0, (now - parse_iso(ref_ts)).total_seconds() / 86400.0)
    return round(math.exp(-elapsed_days / max(stability, 0.1)), 4)


def check_tcp(host: str, port: int, timeout: float = 1.5) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def count_sqlite_rows(db_path: Path, table_candidates: list[str]) -> dict[str, Any]:
    if not db_path.exists():
        return {"exists": False}
    info: dict[str, Any] = {"exists": True, "size_bytes": db_path.stat().st_size, "tables": {}}
    try:
        conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
        cur = conn.cursor()
        existing = {
            row[0]
            for row in cur.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
        }
        for tbl in table_candidates:
            if tbl in existing:
                cnt = cur.execute(f"SELECT COUNT(*) FROM {tbl}").fetchone()[0]
                info["tables"][tbl] = cnt
        conn.close()
    except Exception as exc:
        info["error"] = str(exc)
    return info


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    items: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                items.append(json.loads(line))
            except Exception:
                continue
    return items


def write_jsonl(path: Path, items: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for item in items:
            f.write(json.dumps(item, ensure_ascii=False) + "\n")


def append_jsonl(path: Path, items: list[dict[str, Any]]) -> None:
    if not items:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        for item in items:
            f.write(json.dumps(item, ensure_ascii=False) + "\n")


# --- Hebbian Plasticity Store ---

def load_hebbian() -> dict[str, Any]:
    if HEBBIAN_WEIGHTS_FILE.exists():
        try:
            return json.loads(HEBBIAN_WEIGHTS_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {
        "region_weights": {},
        "coactivation_edges": {},
        "skill_weights": {},
        "updates": 0,
        "updated_at": None,
    }


def save_hebbian(state: dict[str, Any]) -> None:
    FUSION_DIR.mkdir(parents=True, exist_ok=True)
    state["updated_at"] = utc_now().isoformat()
    HEBBIAN_WEIGHTS_FILE.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")


def reinforce_hebbian(
    regions: list[str],
    skills: list[str],
    outcome: str = "success",
    learning_rate: float = 0.2,
) -> dict[str, Any]:
    """Hebbian update: neurons (regions/skills) that fire together wire together."""
    state = load_hebbian()
    delta = learning_rate if outcome == "success" else -0.5 * learning_rate

    rw = state.setdefault("region_weights", {})
    for r in regions:
        rw[r] = round(min(5.0, max(0.1, float(rw.get(r, 1.0)) + delta)), 4)

    edges = state.setdefault("coactivation_edges", {})
    uniq_regions = sorted(set(regions))
    for i in range(len(uniq_regions)):
        for j in range(i + 1, len(uniq_regions)):
            key = f"{uniq_regions[i]}<->{uniq_regions[j]}"
            edges[key] = round(min(5.0, max(0.1, float(edges.get(key, 1.0)) + delta)), 4)

    sw = state.setdefault("skill_weights", {})
    for s in skills:
        sw[s] = round(min(5.0, max(0.1, float(sw.get(s, 1.0)) + delta)), 4)

    state["updates"] = int(state.get("updates", 0)) + 1
    save_hebbian(state)
    return state


def downscale_hebbian(factor: float = 0.98) -> dict[str, Any]:
    """Homeostatic synaptic downscaling during sleep (REM phase) to prevent runaway weights."""
    state = load_hebbian()
    for bucket in ("region_weights", "coactivation_edges", "skill_weights"):
        mapping = state.get(bucket, {})
        for k, v in list(mapping.items()):
            # Gently pull toward baseline 1.0
            new_v = 1.0 + (float(v) - 1.0) * factor
            mapping[k] = round(min(5.0, max(0.1, new_v)), 4)
    save_hebbian(state)
    return state


# --- Bi-Temporal & Proactive Interference Resolution ---

def resolve_bitemporal_conflicts(
    existing: list[dict[str, Any]],
    incoming: list[dict[str, Any]],
    similarity_threshold: float = 0.45,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], int]:
    """
    Detect proactive interference: if a new observation in the same (project, obs_type)
    overlaps semantically with an active prior observation (valid_until is None)
    but has a different content hash, expire the old one and link `supersedes`.
    """
    now_iso = utc_now().isoformat()
    conflicts_resolved = 0

    for new_item in incoming:
        new_item.setdefault("valid_from", new_item.get("created_at") or now_iso)
        new_item.setdefault("valid_until", None)
        new_item.setdefault("supersedes", None)
        new_item.setdefault("access_count", 0)

        new_tokens = tokenize(f"{new_item.get('title', '')} {new_item.get('content', '')}")
        new_proj = new_item.get("project")
        new_type = new_item.get("obs_type")
        new_hash = new_item.get("content_hash")

        best_old = None
        best_sim = 0.0
        for old_item in existing:
            if old_item.get("valid_until") is not None:
                continue
            if old_item.get("project") != new_proj or old_item.get("obs_type") != new_type:
                continue
            if old_item.get("content_hash") == new_hash:
                continue
            old_tokens = tokenize(f"{old_item.get('title', '')} {old_item.get('content', '')}")
            sim = jaccard_similarity(new_tokens, old_tokens)
            if sim >= similarity_threshold and sim > best_sim:
                best_sim = sim
                best_old = old_item

        if best_old is not None:
            best_old["valid_until"] = now_iso
            best_old["status"] = "SUPERSEDED"
            new_item["supersedes"] = best_old.get("promotion_id")
            new_item["conflict_similarity"] = round(best_sim, 4)
            conflicts_resolved += 1

    return existing, incoming, conflicts_resolved


def apply_active_forgetting(
    items: list[dict[str, Any]],
    decay_threshold: float = 0.25,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Separate active memories from decayed/superseded low-retention memories."""
    now = utc_now()
    kept: list[dict[str, Any]] = []
    forgotten: list[dict[str, Any]] = []
    for item in items:
        r = compute_retention(item, now)
        item["retention_score"] = r
        is_superseded = item.get("valid_until") is not None
        if r < decay_threshold or (is_superseded and r < 0.5):
            item["forgotten_at"] = now.isoformat()
            item["forgetting_reason"] = "superseded_and_decayed" if is_superseded else "ebbinghaus_decay"
            forgotten.append(item)
        else:
            kept.append(item)
    return kept, forgotten


# --- Watermark ---

def load_watermark() -> dict[str, Any]:
    if WATERMARK_FILE.exists():
        return json.loads(WATERMARK_FILE.read_text(encoding="utf-8"))
    return {"last_observation_id": 0, "seen_hashes": []}


def save_watermark(wm: dict[str, Any]) -> None:
    FUSION_DIR.mkdir(parents=True, exist_ok=True)
    wm["seen_hashes"] = wm.get("seen_hashes", [])[-5000:]
    wm["updated_at"] = utc_now().isoformat()
    WATERMARK_FILE.write_text(json.dumps(wm, ensure_ascii=False, indent=2), encoding="utf-8")


# --- Commands ---

def cmd_status(_args: argparse.Namespace) -> int:
    kiri_dbs = sorted(str(p) for p in (KIRI_ROOT / "var").glob("*.duckdb")) if (KIRI_ROOT / "var").exists() else []
    cm_settings: dict[str, Any] = {}
    if CLAUDE_MEM_SETTINGS.exists():
        try:
            cm_settings = json.loads(CLAUDE_MEM_SETTINGS.read_text(encoding="utf-8"))
        except Exception:
            cm_settings = {"error": "invalid json"}

    hebbian = load_hebbian()
    promoted_items = load_jsonl(PROMOTED_QUEUE_FILE)
    active_promoted = sum(1 for x in promoted_items if x.get("valid_until") is None)

    report = {
        "schema_version": "2.0.0-neuroscience-sota",
        "timestamp": utc_now().isoformat(),
        "L0_kiri": {
            "installed": (KIRI_ROOT / "dist" / "src" / "client" / "proxy.js").exists(),
            "security_lock": (KIRI_ROOT / "var" / "security.lock").exists(),
            "duckdb_indexes": kiri_dbs,
        },
        "L1_claude_mem": {
            "installed": (CLAUDE_MEM_ROOT / "plugin" / "scripts" / "mcp-server.cjs").exists(),
            "local_only_guard": {
                "telemetry_disabled": str(cm_settings.get("CLAUDE_MEM_TELEMETRY_ENABLED", "")).lower() == "false",
                "cloud_sync_disabled": str(cm_settings.get("CLAUDE_MEM_CLOUD_SYNC_ENABLED", "")).lower() == "false",
                "chroma_disabled": str(cm_settings.get("CLAUDE_MEM_CHROMA_ENABLED", "")).lower() == "false",
            },
            "worker_port_37777_up": check_tcp("127.0.0.1", 37777),
            "sqlite_db": count_sqlite_rows(CLAUDE_MEM_DB, ["observations", "session_summaries", "sdk_sessions"]),
        },
        "L2_axon_long_term": {
            "gbrain_postgres_5433_up": check_tcp("127.0.0.1", 5433),
            "ontology_db": count_sqlite_rows(AXON_ONTOLOGY_DB, ["nodes", "edges", "entities"]),
            "daily_proven_ledger_entries": len(load_jsonl(AXON_DAILY_LEDGER)),
            "fusion_staged_entries": len(load_jsonl(AXON_STAGING_LEDGER)),
            "obsidian_vault": {
                "path": str(OBSIDIAN_VAULT),
                "exists": OBSIDIAN_VAULT.exists(),
                "brain_fusion_notes": len(list(OBSIDIAN_BRAIN_DIR.rglob("*.md"))) if OBSIDIAN_BRAIN_DIR.exists() else 0,
            },
        },
        "L3_axon_metacog": {
            "meta_db_exists": AXON_META_DB.exists(),
            "meta_db_size_bytes": AXON_META_DB.stat().st_size if AXON_META_DB.exists() else 0,
        },
        "neuroscience_state": {
            "promoted_queue_total": len(promoted_items),
            "promoted_queue_active": active_promoted,
            "forgotten_archive_entries": len(load_jsonl(FORGOTTEN_ARCHIVE_FILE)),
            "hebbian_updates": hebbian.get("updates", 0),
            "hebbian_edges": len(hebbian.get("coactivation_edges", {})),
            "last_dream_report_exists": DREAM_REPORT_FILE.exists(),
        },
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


def cmd_route(args: argparse.Namespace) -> int:
    if not BRAIN_ROUTER_FILE.exists():
        print(f"Brain router config not found: {BRAIN_ROUTER_FILE}", file=sys.stderr)
        return 1
    cfg = json.loads(BRAIN_ROUTER_FILE.read_text(encoding="utf-8"))
    hebbian = load_hebbian()
    rw = hebbian.get("region_weights", {})
    sw = hebbian.get("skill_weights", {})

    query = args.query.strip()
    q_lower = query.lower()

    matched_regions: list[dict[str, Any]] = []
    for region_id, spec in cfg.get("regions", {}).items():
        hits = [t for t in spec.get("triggers", []) if t.lower() in q_lower]
        if hits:
            h_weight = float(rw.get(region_id, 1.0))
            weighted_score = round(len(hits) * h_weight, 4)
            ranked_skills = sorted(
                spec.get("skills", []),
                key=lambda s: float(sw.get(s, 1.0)),
                reverse=True,
            )
            matched_regions.append(
                {
                    "region": region_id,
                    "korean_name": spec.get("korean_name"),
                    "layer": spec.get("layer"),
                    "matched_triggers": hits,
                    "hebbian_weight": h_weight,
                    "weighted_score": weighted_score,
                    "mcp_servers": spec.get("mcp_servers", []),
                    "primary_tools": spec.get("primary_tools", []),
                    "skills": ranked_skills,
                }
            )

    matched_regions.sort(key=lambda r: r["weighted_score"], reverse=True)
    if not matched_regions:
        for rid in ["sensory_cortex", "temporal_neocortex", "prefrontal_cortex"]:
            spec = cfg["regions"][rid]
            matched_regions.append(
                {
                    "region": rid,
                    "korean_name": spec.get("korean_name"),
                    "layer": spec.get("layer"),
                    "matched_triggers": ["default_baseline"],
                    "hebbian_weight": float(rw.get(rid, 1.0)),
                    "weighted_score": 0.0,
                    "mcp_servers": spec.get("mcp_servers", []),
                    "primary_tools": spec.get("primary_tools", []),
                    "skills": spec.get("skills", []),
                }
            )

    if args.reinforce:
        top_regions = [r["region"] for r in matched_regions[:3]]
        top_skills = [r["skills"][0] for r in matched_regions[:3] if r["skills"]]
        reinforce_hebbian(top_regions, top_skills, outcome="success")

    print(
        json.dumps(
            {
                "query": query,
                "cognitive_cycle": cfg.get("cognitive_cycle", []),
                "activated_regions": matched_regions,
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


def cmd_reinforce(args: argparse.Namespace) -> int:
    regions = [r.strip() for r in args.regions.split(",") if r.strip()]
    skills = [s.strip() for s in args.skills.split(",") if s.strip()]
    state = reinforce_hebbian(regions, skills, outcome=args.outcome, learning_rate=args.lr)
    print(json.dumps({"status": "reinforced", "outcome": args.outcome, "state": state}, ensure_ascii=False, indent=2))
    return 0


def extract_l1_candidates(
    allowed_types: set[str],
    min_chars: int,
    limit: int,
) -> tuple[list[dict[str, Any]], dict[str, int], int, int, dict[str, Any], set[str], str | None]:
    wm = load_watermark()
    last_id = int(wm.get("last_observation_id", 0))
    seen_hashes = set(wm.get("seen_hashes", []))

    if not CLAUDE_MEM_DB.exists():
        return [], {"private": 0, "type_filtered": 0, "too_short": 0, "duplicate": 0}, 0, last_id, wm, seen_hashes, "no_l1_db_yet"

    conn = sqlite3.connect(f"file:{CLAUDE_MEM_DB}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    tables = {r[0] for r in cur.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
    if "observations" not in tables:
        conn.close()
        return [], {"private": 0, "type_filtered": 0, "too_short": 0, "duplicate": 0}, 0, last_id, wm, seen_hashes, "no_observations_table"

    cols = {r[1] for r in cur.execute("PRAGMA table_info(observations)").fetchall()}
    select_cols = [
        c for c in ["id", "project", "type", "title", "subtitle", "narrative", "facts", "concepts", "files_read", "files_modified", "created_at"]
        if c in cols
    ]
    rows = cur.execute(f"SELECT {', '.join(select_cols)} FROM observations WHERE id > ? ORDER BY id ASC LIMIT ?", (last_id, limit)).fetchall()
    conn.close()

    candidates: list[dict[str, Any]] = []
    skipped = {"private": 0, "type_filtered": 0, "too_short": 0, "duplicate": 0}
    max_seen_id = last_id
    now_iso = utc_now().isoformat()

    for row in rows:
        data = dict(row)
        obs_id = int(data.get("id", 0))
        if obs_id > max_seen_id:
            max_seen_id = obs_id

        obs_type = str(data.get("type") or "").lower()
        if allowed_types and obs_type and obs_type not in allowed_types:
            skipped["type_filtered"] += 1
            continue

        title = str(data.get("title") or "").strip()
        narrative = str(data.get("narrative") or data.get("subtitle") or "").strip()
        combined = f"{title}\n{narrative}".strip()

        if "<private>" in combined.lower():
            skipped["private"] += 1
            continue
        if len(combined) < min_chars:
            skipped["too_short"] += 1
            continue

        content_hash = hashlib.sha256(combined.encode("utf-8")).hexdigest()[:16]
        if content_hash in seen_hashes:
            skipped["duplicate"] += 1
            continue

        seen_hashes.add(content_hash)
        item = {
            "promotion_id": f"FUSION-CM-{obs_id}-{content_hash[:8]}",
            "source_layer": "L1_claude_mem",
            "target_layer": "L2_axon_lancedb_ontology",
            "status": "STAGED_FOR_METACOG_VERIFY",
            "source_observation_id": obs_id,
            "project": data.get("project") or "unknown",
            "obs_type": obs_type or "observation",
            "title": title,
            "content": narrative,
            "facts": data.get("facts"),
            "concepts": data.get("concepts"),
            "files_modified": data.get("files_modified"),
            "created_at": data.get("created_at") or now_iso,
            "promoted_at": now_iso,
            "valid_from": data.get("created_at") or now_iso,
            "valid_until": None,
            "supersedes": None,
            "access_count": 0,
            "retention_score": 1.0,
            "content_hash": content_hash,
        }
        candidates.append(item)

    return candidates, skipped, len(rows), max_seen_id, wm, seen_hashes, None


def cmd_promote(args: argparse.Namespace) -> int:
    allowed_types = {t.strip().lower() for t in args.types.split(",") if t.strip()}
    candidates, skipped, scanned, max_seen_id, wm, seen_hashes, status_err = extract_l1_candidates(
        allowed_types=allowed_types,
        min_chars=args.min_chars,
        limit=args.limit,
    )
    if status_err:
        print(json.dumps({"status": status_err, "db_path": str(CLAUDE_MEM_DB)}, ensure_ascii=False, indent=2))
        return 0

    existing = load_jsonl(PROMOTED_QUEUE_FILE)
    existing, candidates, conflicts = resolve_bitemporal_conflicts(existing, candidates, args.conflict_threshold)

    if args.apply and (candidates or conflicts > 0):
        merged = existing + candidates
        write_jsonl(PROMOTED_QUEUE_FILE, merged)
        if AXON_PERSISTENCE.exists():
            write_jsonl(AXON_STAGING_LEDGER, merged)
        wm["last_observation_id"] = max_seen_id
        wm["seen_hashes"] = list(seen_hashes)
        save_watermark(wm)

    print(
        json.dumps(
            {
                "mode": "apply" if args.apply else "dry_run",
                "scanned_rows": scanned,
                "promoted_count": len(candidates),
                "bitemporal_conflicts_resolved": conflicts,
                "skipped": skipped,
                "next_watermark_id": max_seen_id,
                "sample": candidates[:3],
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


def sync_obsidian_vault(kept_items: list[dict[str, Any]], dream_report: dict[str, Any] | None = None) -> dict[str, Any]:
    """
    Phase 5 (External Neocortex / Obsidian Vault Sync):
    Exports AXON Perfect Brain MOC, Hebbian weights, and promoted memories
    as YAML-frontmatter + Wikilink Markdown notes inside D:\\obsidian\\axon\\Brain_Fusion.
    """
    if not OBSIDIAN_VAULT.exists():
        return {"synced": False, "reason": f"Vault not found: {OBSIDIAN_VAULT}"}

    OBSIDIAN_BRAIN_DIR.mkdir(parents=True, exist_ok=True)
    OBSIDIAN_PROMOTED_DIR.mkdir(parents=True, exist_ok=True)

    hebbian = load_hebbian()
    now_iso = utc_now().isoformat()

    # 1. Write individual promoted memory notes
    note_links: list[str] = []
    for item in kept_items:
        pid = str(item.get("promotion_id") or "FUSION-ITEM").replace("/", "_")
        note_path = OBSIDIAN_PROMOTED_DIR / f"{pid}.md"
        title = str(item.get("title") or pid).replace('"', "'")
        fm = [
            "---",
            f'id: "{pid}"',
            f'title: "{title}"',
            f'project: "{item.get("project", "unknown")}"',
            f'obs_type: "{item.get("obs_type", "observation")}"',
            f'status: "{item.get("status", "STAGED")}"',
            f'valid_from: "{item.get("valid_from", now_iso)}"',
            f'valid_until: "{item.get("valid_until") or ""}"',
            f'supersedes: "{item.get("supersedes") or ""}"',
            f'retention_score: {item.get("retention_score", 1.0)}',
            f'tags: [axon-brain, l1-promoted, {item.get("obs_type", "observation")}]',
            "---",
            "",
            f"# {title}",
            "",
            f"- **Parent Hub**: [[AXON_Perfect_Brain_MOC]]",
            f"- **Patent Spec**: [[AXON_PAT-41_Brain_Fusion_Spec]]",
            f"- **Retention Score**: `{item.get('retention_score', 1.0)}`",
            "",
            "## Content",
            str(item.get("content") or ""),
            "",
        ]
        if item.get("supersedes"):
            fm.append(f"## Bi-Temporal Lineage\n- Supersedes: [[{item['supersedes']}]]\n")
        note_path.write_text("\n".join(fm), encoding="utf-8")
        note_links.append(f"- [[{pid}]] — {title} (`{item.get('obs_type')}`, R=`{item.get('retention_score', 1.0)}`)")

    # 2. Write / refresh AXON Perfect Brain MOC
    rw = hebbian.get("region_weights", {})
    sw = hebbian.get("skill_weights", {})
    edges = hebbian.get("coactivation_edges", {})

    moc_lines = [
        "---",
        'title: "AXON Perfect Brain — Map of Content (MOC)"',
        'schema_version: "2.0.0-neuroscience-sota"',
        f'updated_at: "{now_iso}"',
        "tags: [axon-brain, moc, neuroscience, memory-os, pat-41]",
        "---",
        "",
        "# AXON Perfect Brain — 6-Region Cognitive MOC",
        "",
        "## Core Documents",
        "- [[AXON_PAT-41_Brain_Fusion_Spec]] — AXON-PAT-41 특허명세서 (6개 뇌 영역 + 4계층 융합 + Dreaming)",
        "",
        "## 6-Region Architecture & Hebbian Weights",
        "| Region | Layer | Role | Hebbian Weight |",
        "| --- | --- | --- | --- |",
        f"| 감각·시지각 피질 (KIRI / CUA / Artemis) | L0 | 실시간 코드·AST·Co-change 지각 | `{rw.get('sensory_cortex', 1.0)}` |",
        f"| 해마 (Claude-Mem / Local SQLite) | L1 | 단기 에피소드 버퍼 & 승격 | `{rw.get('hippocampus', 1.0)}` |",
        f"| 측두엽 신피질 (LanceDB / Ontology / gbrain / Obsidian) | L2 | 영구 장기기억 & 시각화 지식 그래프 | `{rw.get('temporal_neocortex', 1.0)}` |",
        f"| 전전두엽 (Metacognition / Astra / EXAONE) | L3 | 사고·계획·형식검증·원칙 수호 | `{rw.get('prefrontal_cortex', 1.0)}` |",
        f"| 기저핵·소뇌 (EDA / CAD / Solid / Art / FL Studio) | EXEC | 전문 절차 기억(스킬) 실행 | `{rw.get('basal_ganglia_cerebellum', 1.0)}` |",
        f"| 뇌량·시상 (Fusion Bridge v2.0 / Swarm) | BUS | 영역 간 라우팅 & 수면 응고 | `{rw.get('corpus_callosum_thalamus', 1.0)}` |",
        "",
        "## Top Co-Activated Brain Pathways (Hebbian Edges)",
    ]
    if edges:
        for k, v in sorted(edges.items(), key=lambda kv: kv[1], reverse=True)[:10]:
            moc_lines.append(f"- `{k}`: **{v}**")
    else:
        moc_lines.append("- (아직 강화된 경로 없음 — `route --reinforce` 또는 `reinforce` 실행 시 자동 누적)")

    moc_lines.append("")
    moc_lines.append("## Top Reinforced Skills")
    if sw:
        for k, v in sorted(sw.items(), key=lambda kv: kv[1], reverse=True)[:10]:
            moc_lines.append(f"- `{k}`: **{v}**")
    else:
        moc_lines.append("- (기본 가중치 1.0)")

    if dream_report:
        moc_lines.extend([
            "",
            "## Latest Dreaming Consolidation Cycle",
            f"- Timestamp: `{dream_report.get('timestamp')}`",
            f"- NREM Promoted: `{dream_report.get('phase1_nrem_l1_scan', {}).get('new_promoted', 0)}`",
            f"- SleepGate Conflicts Resolved: `{dream_report.get('phase2_sleepgate_bitemporal', {}).get('conflicts_resolved', 0)}`",
            f"- Active Forgetting Archived: `{dream_report.get('phase3_active_forgetting', {}).get('forgotten_archived', 0)}`",
        ])

    moc_lines.append("")
    moc_lines.append("## Promoted Episodic Notes (L1 -> L2-Vis)")
    if note_links:
        moc_lines.extend(note_links)
    else:
        moc_lines.append("- (아직 L1에서 승격된 에피소드 노트가 없습니다. `claude-mem` 사용 후 `dream --apply` 실행 시 자동 생성됩니다.)")

    moc_path = OBSIDIAN_BRAIN_DIR / "AXON_Perfect_Brain_MOC.md"
    moc_path.write_text("\n".join(moc_lines) + "\n", encoding="utf-8")

    return {
        "synced": True,
        "moc_path": str(moc_path),
        "promoted_notes_written": len(note_links),
    }


def cmd_obsidian_sync(_args: argparse.Namespace) -> int:
    kept = load_jsonl(PROMOTED_QUEUE_FILE)
    dream_rep = json.loads(DREAM_REPORT_FILE.read_text(encoding="utf-8")) if DREAM_REPORT_FILE.exists() else None
    result = sync_obsidian_vault(kept, dream_rep)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


def cmd_dream(args: argparse.Namespace) -> int:
    """
    Offline Dreaming Consolidation Cycle (Sleep-Time Compute + EngramRAG + SleepGate):
      Phase 1 (NREM): Extract & filter high-signal L1 observations
      Phase 2 (SleepGate): Bi-temporal conflict detection & superseding
      Phase 3 (Active Forgetting): Ebbinghaus decay archival
      Phase 4 (REM): Homeostatic Hebbian synaptic downscaling
    """
    allowed_types = {t.strip().lower() for t in args.types.split(",") if t.strip()}
    candidates, skipped, scanned, max_seen_id, wm, seen_hashes, l1_status = extract_l1_candidates(
        allowed_types=allowed_types,
        min_chars=args.min_chars,
        limit=args.limit,
    )

    existing = load_jsonl(PROMOTED_QUEUE_FILE)
    existing, candidates, conflicts = resolve_bitemporal_conflicts(existing, candidates, args.conflict_threshold)
    combined = existing + candidates

    kept, forgotten = apply_active_forgetting(combined, decay_threshold=args.decay_threshold)

    if args.apply:
        write_jsonl(PROMOTED_QUEUE_FILE, kept)
        if AXON_PERSISTENCE.exists():
            write_jsonl(AXON_STAGING_LEDGER, kept)
        append_jsonl(FORGOTTEN_ARCHIVE_FILE, forgotten)
        if l1_status is None and scanned > 0:
            wm["last_observation_id"] = max_seen_id
            wm["seen_hashes"] = list(seen_hashes)
            save_watermark(wm)
        hebbian_after = downscale_hebbian(factor=args.downscale_factor)
    else:
        hebbian_after = load_hebbian()

    report = {
        "mode": "apply" if args.apply else "dry_run",
        "timestamp": utc_now().isoformat(),
        "phase1_nrem_l1_scan": {
            "l1_status": l1_status or "ok",
            "scanned_rows": scanned,
            "new_promoted": len(candidates),
            "skipped": skipped,
        },
        "phase2_sleepgate_bitemporal": {
            "conflicts_resolved": conflicts,
            "conflict_threshold": args.conflict_threshold,
        },
        "phase3_active_forgetting": {
            "decay_threshold": args.decay_threshold,
            "kept_active_memories": len(kept),
            "forgotten_archived": len(forgotten),
        },
        "phase4_rem_synaptic_downscaling": {
            "downscale_factor": args.downscale_factor,
            "hebbian_regions": len(hebbian_after.get("region_weights", {})),
            "hebbian_edges": len(hebbian_after.get("coactivation_edges", {})),
            "hebbian_skills": len(hebbian_after.get("skill_weights", {})),
        },
    }
    if args.apply:
        obsidian_sync = sync_obsidian_vault(kept, report)
        report["phase5_external_neocortex_obsidian"] = obsidian_sync
        FUSION_DIR.mkdir(parents=True, exist_ok=True)
        DREAM_REPORT_FILE.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


def cmd_selftest(_args: argparse.Namespace) -> int:
    """In-memory self-test verifying Ebbinghaus decay, bi-temporal conflict resolution, and Hebbian weighting."""
    now = utc_now()
    # 1. Ebbinghaus decay check
    fresh = {"obs_type": "decision", "promoted_at": now.isoformat(), "access_count": 0}
    stale = {"obs_type": "observation", "promoted_at": "2026-01-01T00:00:00+00:00", "access_count": 0}
    r_fresh = compute_retention(fresh, now)
    r_stale = compute_retention(stale, now)
    assert r_fresh > 0.99, f"Expected fresh retention > 0.99, got {r_fresh}"
    assert r_stale < 0.05, f"Expected stale retention < 0.05, got {r_stale}"

    # 2. Bi-temporal conflict resolution check
    old_obs = [
        {
            "promotion_id": "FUSION-CM-1-aaaa1111",
            "project": "axon-quantum",
            "obs_type": "decision",
            "title": "KIRI MCP daemon mode on Windows",
            "content": "Use proxy.js daemon mode for KIRI MCP on Windows",
            "content_hash": "aaaa1111",
            "valid_from": "2026-12-01T00:00:00+00:00",
            "valid_until": None,
            "supersedes": None,
            "promoted_at": "2026-12-01T00:00:00+00:00",
            "access_count": 0,
        }
    ]
    new_obs = [
        {
            "promotion_id": "FUSION-CM-2-bbbb2222",
            "project": "axon-quantum",
            "obs_type": "decision",
            "title": "KIRI MCP stdio mode on Windows",
            "content": "Use main.js stdio mode with DuckDBInstance.closeSync patch for KIRI MCP on Windows",
            "content_hash": "bbbb2222",
            "promoted_at": now.isoformat(),
            "access_count": 0,
        }
    ]
    old_after, new_after, conflicts = resolve_bitemporal_conflicts(old_obs, new_obs, similarity_threshold=0.35)
    assert conflicts == 1, f"Expected 1 conflict resolved, got {conflicts}"
    assert old_after[0]["valid_until"] is not None, "Old observation should be expired"
    assert new_after[0]["supersedes"] == "FUSION-CM-1-aaaa1111", "New observation should supersede old ID"

    # 3. Active forgetting check
    kept, forgotten = apply_active_forgetting([stale, new_after[0]], decay_threshold=0.25)
    assert len(kept) == 1 and len(forgotten) == 1, f"Unexpected forgetting split: kept={len(kept)}, forgotten={len(forgotten)}"

    print(
        json.dumps(
            {
                "selftest": "PASS",
                "checks": {
                    "ebbinghaus_decay": {"fresh": r_fresh, "stale": r_stale},
                    "bitemporal_conflict_resolved": conflicts,
                    "superseded_id": new_after[0]["supersedes"],
                    "active_forgetting": {"kept": len(kept), "forgotten": len(forgotten)},
                },
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


def cmd_index_repo(args: argparse.Namespace) -> int:
    repo = Path(args.repo).resolve()
    if not repo.exists():
        print(f"Repository path not found: {repo}", file=sys.stderr)
        return 1
    db_path = Path(args.db).resolve() if args.db else (KIRI_ROOT / "var" / f"{repo.name}.duckdb")
    cmd = [
        "node",
        str(KIRI_ROOT / "dist" / "src" / "indexer" / "cli.js"),
        "--repo",
        str(repo),
        "--db",
        str(db_path),
    ]
    if args.full:
        cmd.append("--full")
    print(f"Running: {' '.join(cmd)}")
    proc = subprocess.run(cmd, cwd=str(KIRI_ROOT))
    return proc.returncode


def main() -> int:
    parser = argparse.ArgumentParser(description="AXON 4-Tier Brain Fusion Bridge v2.0")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("status", help="Inspect health across L0-L3 and neuroscience memory state")

    p_route = sub.add_parser("route", help="Route a task query to AXON brain regions, MCP tools, and skills")
    p_route.add_argument("query", help="Task or question to route")
    p_route.add_argument("--reinforce", action="store_true", help="Apply Hebbian reinforcement to top activated regions/skills")

    p_reinf = sub.add_parser("reinforce", help="Manually reinforce Hebbian weights for regions and skills")
    p_reinf.add_argument("--regions", required=True, help="Comma-separated region IDs")
    p_reinf.add_argument("--skills", default="", help="Comma-separated skill names")
    p_reinf.add_argument("--outcome", choices=["success", "fail"], default="success")
    p_reinf.add_argument("--lr", type=float, default=0.2, help="Learning rate")

    p_promote = sub.add_parser("promote", help="Promote high-signal L1 observations with bi-temporal conflict resolution")
    p_promote.add_argument("--apply", action="store_true", help="Write staged records and advance watermark")
    p_promote.add_argument("--types", default=",".join(sorted(DEFAULT_PROMOTE_TYPES)))
    p_promote.add_argument("--min-chars", type=int, default=40)
    p_promote.add_argument("--limit", type=int, default=200)
    p_promote.add_argument("--conflict-threshold", type=float, default=0.45)

    p_dream = sub.add_parser("dream", help="Run full offline Dreaming consolidation cycle (NREM + SleepGate + Forgetting + REM)")
    p_dream.add_argument("--apply", action="store_true", help="Apply consolidation, archival, and synaptic downscaling")
    p_dream.add_argument("--types", default=",".join(sorted(DEFAULT_PROMOTE_TYPES)))
    p_dream.add_argument("--min-chars", type=int, default=40)
    p_dream.add_argument("--limit", type=int, default=500)
    p_dream.add_argument("--conflict-threshold", type=float, default=0.45)
    p_dream.add_argument("--decay-threshold", type=float, default=0.25)
    p_dream.add_argument("--downscale-factor", type=float, default=0.98)

    sub.add_parser("selftest", help="Run in-memory verification of decay, bi-temporal conflicts, and forgetting")
    sub.add_parser("obsidian-sync", help="Sync AXON Perfect Brain MOC, Hebbian weights, and promoted notes to Obsidian vault")

    p_idx = sub.add_parser("index-repo", help="Index a Git repository into L0 KIRI DuckDB")
    p_idx.add_argument("repo", help="Path to Git repository")
    p_idx.add_argument("--db", help="Optional DuckDB output path")
    p_idx.add_argument("--full", action="store_true", help="Force full re-index")

    args = parser.parse_args()
    handlers = {
        "status": cmd_status,
        "route": cmd_route,
        "reinforce": cmd_reinforce,
        "promote": cmd_promote,
        "dream": cmd_dream,
        "selftest": cmd_selftest,
        "obsidian-sync": cmd_obsidian_sync,
        "index-repo": cmd_index_repo,
    }
    return handlers[args.command](args)


if __name__ == "__main__":
    raise SystemExit(main())
