# main.py
from pathlib import Path
from datetime import datetime
from scrapers import (
    linkedinjobs, linkedinposts, wellfound,
    telegram, careerportals, twitter, other
)
from dedup     import deduplicate
from screener  import screen_all
from notifier  import send_email, send_borderline_digest
from sheets    import log_jobs
from health    import check_and_alert
from watchdog  import write_heartbeat

def run():
    print(f"\n{'='*50}")
    print(f"[main] starting — {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print(f"{'='*50}")

    # ── 1. Scrape ──────────────────────────────────────────────
    source_results = {
        "LinkedIn Jobs":  linkedinjobs.scrape(),
        "LinkedIn Posts": linkedinposts.scrape(),
        "Wellfound":      wellfound.scrape(),
        "Telegram":       telegram.scrape(),
        "Career Pages":   careerportals.scrape(),
        "Twitter/X":      twitter.scrape(),
        "Job Board":      other.scrape(),
    }

    # ── 2. Health check ────────────────────────────────────────
    source_counts = {k: len(v) for k, v in source_results.items()}
    check_and_alert(source_counts)

    # ── 3. Merge + dedup ───────────────────────────────────────
    raw_jobs    = [job for jobs in source_results.values() for job in jobs]
    unique_jobs = deduplicate(raw_jobs)
    print(f"[main] {len(raw_jobs)} raw → {len(unique_jobs)} unique")

    # ── 4. AI screen — binary ──────────────────────────────────
    kept_jobs, borderline_jobs = screen_all(unique_jobs)

    # ── 5. Log + email kept jobs ───────────────────────────────
    log_jobs(kept_jobs)
    send_email(kept_jobs)

    # ── 6. Weekly borderline digest (every Sunday) ─────────────
    if datetime.now().weekday() == 6 and borderline_jobs:
        send_borderline_digest(borderline_jobs)

    # ── 7. Heartbeat ───────────────────────────────────────────
    write_heartbeat()

    print(f"[main] done — kept: {len(kept_jobs)}, "
          f"borderline: {len(borderline_jobs)}")
    print(f"{'='*50}\n")

if __name__ == "__main__":
    run()
