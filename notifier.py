# notifier.py
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from datetime import datetime
from config import EMAIL_SENDER, EMAIL_PASSWORD, EMAIL_RECEIVER

APPLY_BADGE = {
    "Email":      ("📧 Email",      "#1565c0", "#e3f2fd"),
    "DM":         ("💬 DM",         "#6a1b9a", "#f3e5f5"),
    "Apply Link": ("🔗 Apply Link", "#1b5e20", "#e8f5e9"),
}

def job_card(j: dict) -> str:
    how    = j.get("how_to_apply", "Apply Link")
    label, text_color, bg_color = APPLY_BADGE.get(how, APPLY_BADGE["Apply Link"])
    why    = j.get("why_good") or ""
    url    = j.get("url", "#")
    score  = j.get("ai_score", 0)
    source = j.get("source", "")

    return f"""
    <div style="border:1px solid #e0e0e0;border-left:5px solid #1a237e;
                padding:14px 18px;margin:12px 0;border-radius:6px;
                background:#ffffff;">

      <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:6px;">
        <span style="font-size:17px;font-weight:700;color:#111;">
          {j.get('title', '')}
        </span>
        <span style="font-size:12px;font-weight:600;padding:2px 10px;
                     border-radius:12px;background:{bg_color};color:{text_color};">
          {label}
        </span>
      </div>

      <div style="font-size:13px;color:#555;margin-bottom:8px;">
        <b>{j.get('company', '')}</b>
        &nbsp;·&nbsp; {j.get('location', '') or 'Location not specified'}
        &nbsp;·&nbsp; <span style="color:#888;">via {source}</span>
      </div>

      <div style="font-size:13px;margin-bottom:10px;">
        <b>AI Match:</b> {score}/10
        {"&nbsp;·&nbsp; <span style='color:#2e7d32;'>✓ " + why + "</span>" if why else ""}
      </div>

      <a href="{url}"
         style="display:inline-block;padding:7px 16px;background:#1a237e;
                color:#fff;text-decoration:none;border-radius:4px;font-size:13px;
                font-weight:600;">
        {"📧 View Post &amp; Email" if how == "Email"
          else "💬 View Post &amp; DM" if how == "DM"
          else "🔗 View &amp; Apply"}
      </a>
      &nbsp;
      <span style="font-size:11px;color:#aaa;">{url}</span>
    </div>"""

def build_html(jobs: list) -> str:
    email_jobs  = [j for j in jobs if j.get("how_to_apply") == "Email"]
    dm_jobs     = [j for j in jobs if j.get("how_to_apply") == "DM"]
    link_jobs   = [j for j in jobs if j.get("how_to_apply", "Apply Link") == "Apply Link"]

    def section(title, icon, items):
        if not items:
            return ""
        return (f"<h2 style='color:#1a237e;margin-top:28px;'>{icon} {title} "
                f"<span style='font-size:14px;color:#888;'>({len(items)})</span></h2>"
                + "".join(job_card(j) for j in items))

    body = (
        section("Email Applications", "📧", email_jobs) +
        section("DM Applications", "💬", dm_jobs) +
        section("Apply Link", "🔗", link_jobs)
    )

    if not body:
        body = "<p style='color:#555;'>No matching internships found in this run.</p>"

    return f"""
    <html>
    <body style="font-family:Arial,sans-serif;max-width:720px;margin:auto;
                 padding:24px;background:#f5f5f5;">
      <div style="background:#1a237e;padding:20px 24px;border-radius:8px 8px 0 0;">
        <h1 style="color:#fff;margin:0;font-size:22px;">
          🎯 Internship Digest
        </h1>
        <p style="color:#9fa8da;margin:4px 0 0;font-size:13px;">
          {datetime.now().strftime('%d %B %Y, %I:%M %p')}
          &nbsp;·&nbsp; {len(jobs)} matched role{"s" if len(jobs) != 1 else ""}
        </p>
      </div>

      <div style="background:#fff;padding:20px 24px;border-radius:0 0 8px 8px;
                  border:1px solid #e0e0e0;border-top:none;">
        {body}
        <hr style="margin:28px 0 16px;border:none;border-top:1px solid #eee;">
        <p style="font-size:11px;color:#bbb;margin:0;">
          All roles saved to your Google Sheet with original post links.
          Update the Status column as you apply.
        </p>
      </div>
    </body>
    </html>"""

def send_email(jobs: list):
    if not jobs:
        print("[notifier] no jobs to email — all dropped by screener")
        return
    msg            = MIMEMultipart("alternative")
    msg["Subject"] = (f"[Job Hunter] {len(jobs)} internship"
                      f"{'s' if len(jobs) != 1 else ''} matched — "
                      f"{datetime.now().strftime('%d %b %Y')}")
    msg["From"]    = EMAIL_SENDER
    msg["To"]      = EMAIL_RECEIVER
    msg.attach(MIMEText(build_html(jobs), "html"))
    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(EMAIL_SENDER, EMAIL_PASSWORD)
            server.sendmail(EMAIL_SENDER, EMAIL_RECEIVER, msg.as_string())
        print(f"[notifier] email sent — {len(jobs)} jobs")
    except Exception as e:
        print(f"[notifier] email failed: {e}")


def send_borderline_digest(jobs: list):
    if not jobs:
        return
    msg            = MIMEMultipart("alternative")
    msg["Subject"] = (f"[Job Hunter] 👀 Weekly Manual Review — "
                      f"{len(jobs)} borderline role{'s' if len(jobs) != 1 else ''}")
    msg["From"]    = EMAIL_SENDER
    msg["To"]      = EMAIL_RECEIVER

    # reuse job_card from main email, just wrap in a different header
    cards = "".join(job_card(j) for j in jobs)
    html  = f"""
    <html>
    <body style="font-family:Arial,sans-serif;max-width:720px;margin:auto;
                 padding:24px;background:#f5f5f5;">
      <div style="background:#e65100;padding:20px 24px;border-radius:8px 8px 0 0;">
        <h1 style="color:#fff;margin:0;font-size:22px;">
          👀 Weekly Borderline Review
        </h1>
        <p style="color:#ffe0b2;margin:4px 0 0;font-size:13px;">
          These roles scored 7/10 — just below the cutoff. Review manually.
        </p>
      </div>
      <div style="background:#fff;padding:20px 24px;border-radius:0 0 8px 8px;
                  border:1px solid #e0e0e0;border-top:none;">
        {cards}
        <hr style="margin:28px 0 16px;border:none;border-top:1px solid #eee;">
        <p style="font-size:11px;color:#bbb;margin:0;">
          These were held back by the AI screener. Apply manually if any look right.
        </p>
      </div>
    </body>
    </html>"""

    msg.attach(MIMEText(html, "html"))
    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(EMAIL_SENDER, EMAIL_PASSWORD)
            server.sendmail(EMAIL_SENDER, EMAIL_RECEIVER, msg.as_string())
        print(f"[notifier] borderline digest sent — {len(jobs)} jobs")
    except Exception as e:
        print(f"[notifier] borderline digest failed: {e}")
