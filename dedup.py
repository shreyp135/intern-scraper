# dedup.py — add these two things

import json
import hashlib
from pathlib import Path
from datetime import datetime, timedelta
from rapidfuzz import fuzz
from sentence_transformers import SentenceTransformer, util

SEEN_FILE   = Path("seen_jobs.json")
AUDIT_FILE  = Path("dedup_audit.json")   # ← new: tracks what got dropped
WINDOW_DAYS = 14                          # ← only dedup against last 14 days
model       = SentenceTransformer("all-MiniLM-L6-v2")

def load_seen() -> dict:
    if SEEN_FILE.exists():
        data = json.loads(SEEN_FILE.read_text())
        # prune entries older than WINDOW_DAYS
        cutoff = (datetime.now() - timedelta(days=WINDOW_DAYS)).isoformat()
        data["entries"] = [e for e in data.get("entries", [])
                           if e.get("date", "9999") > cutoff]
        return data
    return {"entries": []}

def save_seen(seen: dict):
    SEEN_FILE.write_text(json.dumps(seen, indent=2))

def log_dropped(job: dict, reason: str):
    audit = []
    if AUDIT_FILE.exists():
        audit = json.loads(AUDIT_FILE.read_text())
    audit.append({
        "date":    datetime.now().isoformat(),
        "title":   job.get("title", ""),
        "company": job.get("company", ""),
        "url":     job.get("url", ""),
        "reason":  reason,
    })
    # keep last 500 dropped entries
    AUDIT_FILE.write_text(json.dumps(audit[-500:], indent=2))

def exact_hash(job: dict) -> str:
    key = f"{job['company'].lower().strip()}{job['title'].lower().strip()}{job['url'].strip()}"
    return hashlib.md5(key.encode()).hexdigest()

def is_duplicate(job: dict, seen: dict) -> tuple[bool, str]:
    entries = seen.get("entries", [])
    hashes     = [e["hash"]  for e in entries]
    titles     = [e["title"] for e in entries]
    embeddings = [e["emb"]   for e in entries if e.get("emb")]

    # Layer 1 — exact hash
    h = exact_hash(job)
    if h in hashes:
        return True, "exact hash match"

    # Layer 2 — fuzzy (same company + similar title, threshold 88)
    job_key = f"{job['company'].lower()} {job['title'].lower()}"
    for seen_title in titles:
        if fuzz.ratio(job_key, seen_title) > 88:
            return True, f"fuzzy match: '{seen_title}'"

    # Layer 3 — semantic (only if description exists, threshold 0.93)
    if job.get("description") and embeddings:
        import torch
        job_emb = model.encode(job["description"][:500], convert_to_tensor=True)
        for stored_emb in embeddings[-150:]:
            score = util.cos_sim(job_emb, torch.tensor(stored_emb)).item()
            if score > 0.93:   # tightened from 0.92 to reduce false drops
                return True, f"semantic similarity {score:.2f}"

    return False, ""

def mark_seen(job: dict, seen: dict):
    entry = {
        "hash":  exact_hash(job),
        "title": f"{job['company'].lower()} {job['title'].lower()}",
        "date":  datetime.now().isoformat(),
        "emb":   None,
    }
    if job.get("description"):
        entry["emb"] = model.encode(job["description"][:500]).tolist()
    seen.setdefault("entries", []).append(entry)

def deduplicate(jobs: list) -> list:
    seen   = load_seen()
    unique = []
    for job in jobs:
        is_dup, reason = is_duplicate(job, seen)
        if is_dup:
            log_dropped(job, reason)
        else:
            unique.append(job)
            mark_seen(job, seen)
    save_seen(seen)
    print(f"[dedup] {len(jobs)} raw → {len(unique)} unique "
          f"({len(jobs) - len(unique)} dropped)")
    return unique
