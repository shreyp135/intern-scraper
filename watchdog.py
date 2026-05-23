# watchdog.py — run this on a separate cron every 6 hours
import json
import smtplib
from pathlib import Path
from datetime import datetime, timedelta
from email.mime.text import MIMEText
from config import EMAIL_SENDER, EMAIL_PASSWORD, EMAIL_RECEIVER

HEARTBEAT_FILE = Path("heartbeat.json")
MAX_SILENCE_HOURS = 25   # alert if no run in 25 hours

def write_heartbeat():
    """Call this at the END of every main.py run."""
    HEARTBEAT_FILE.write_text(json.dumps({
        "last_run": datetime.now().isoformat()
    }))

def check_heartbeat():
    if not HEARTBEAT_FILE.exists():
        _alert("Heartbeat file missing — job hunter may never have run")
        return
    data     = json.loads(HEARTBEAT_FILE.read_text())
    last_run = datetime.fromisoformat(data["last_run"])
    silence  = datetime.now() - last_run
    if silence > timedelta(hours=MAX_SILENCE_HOURS):
        _alert(f"Job hunter has not run in {silence.seconds // 3600} hours. "
               f"Last run: {last_run.strftime('%d %b %Y %H:%M')}")
    else:
        print(f"[watchdog] OK — last run {silence} ago")

def _alert(msg: str):
    body          = MIMEText(f"⚠️ {msg}\n\nCheck: systemctl status cron")
    body["Subject"]= "[Job Hunter] ⚠️ System not running"
    body["From"]   = EMAIL_SENDER
    body["To"]     = EMAIL_RECEIVER
    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as s:
            s.login(EMAIL_SENDER, EMAIL_PASSWORD)
            s.sendmail(EMAIL_SENDER, EMAIL_RECEIVER, body.as_string())
        print(f"[watchdog] alert sent: {msg}")
    except Exception as e:
        print(f"[watchdog] alert failed: {e}")

if __name__ == "__main__":
    check_heartbeat()
