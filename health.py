# health.py
import json
import smtplib
from pathlib import Path
from datetime import datetime
from email.mime.text import MIMEText
from config import EMAIL_SENDER, EMAIL_PASSWORD, EMAIL_RECEIVER

HEALTH_FILE = Path("health_log.json")

# minimum expected jobs per source per run
# set conservatively — alert only on clear failures
MIN_EXPECTED = {
    "LinkedIn Jobs":  3,
    "LinkedIn Posts": 2,
    "Wellfound":      2,
    "Telegram":       0,   # 0 is fine — depends on channel activity
    "Career Pages":   1,
    "Twitter/X":      1,
    "Job Board":      1,
}

def load_history() -> dict:
    if HEALTH_FILE.exists():
        return json.loads(HEALTH_FILE.read_text())
    return {}

def save_history(data: dict):
    HEALTH_FILE.write_text(json.dumps(data, indent=2))

def check_and_alert(source_counts: dict):
    """
    source_counts = {"LinkedIn Jobs": 12, "Wellfound": 0, ...}
    Alerts if any source returns below minimum expected.
    """
    history = load_history()
    now     = datetime.now().isoformat()
    alerts  = []

    for source, count in source_counts.items():
        minimum = MIN_EXPECTED.get(source, 1)

        # consecutive zero check — only alert if zero twice in a row
        last_count = history.get(source, {}).get("last_count", 999)
        if count < minimum and last_count < minimum:
            alerts.append(f"⚠️  {source}: returned {count} jobs (expected ≥ {minimum}) — possible scraper failure")

        history[source] = {"last_count": count, "updated": now}

    save_history(history)

    if alerts:
        _send_alert_email(alerts)
    else:
        print("[health] all sources OK")

def _send_alert_email(alerts: list):
    body = "\n".join(alerts)
    body += "\n\nCheck your server logs: cat logs/run.log"
    msg           = MIMEText(body)
    msg["Subject"]= "[Job Hunter] ⚠️ Scraper failure detected"
    msg["From"]   = EMAIL_SENDER
    msg["To"]     = EMAIL_RECEIVER
    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as s:
            s.login(EMAIL_SENDER, EMAIL_PASSWORD)
            s.sendmail(EMAIL_SENDER, EMAIL_RECEIVER, msg.as_string())
        print(f"[health] alert sent — {len(alerts)} issues")
    except Exception as e:
        print(f"[health] alert email failed: {e}")
