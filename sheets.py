# sheets.py
import gspread
from google.oauth2.service_account import Credentials
from datetime import datetime
from config import GOOGLE_SHEET_ID

SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]
CREDS  = Credentials.from_service_account_file("credentials.json", scopes=SCOPES)

# ── Column order ───────────────────────────────────────────────
HEADERS = [
    "Date Found",    # A
    "Title",         # B
    "Company",       # C
    "Location",      # D
    "Source",        # E
    "How to Apply",  # F  ← Email / DM / Apply Link
    "AI Score",      # G
    "Why Good",      # H
    "Post / Job URL",# I  ← always original source link
    "Status",        # J  ← update manually: To Apply / Applied / No Response / Rejected / Offer
]

PRIORITY_COLORS = {
    # all rows are kept (binary), but color by score
    10: {"backgroundColor": {"red": 0.18, "green": 0.80, "blue": 0.44}},   # green
    9:  {"backgroundColor": {"red": 0.18, "green": 0.80, "blue": 0.44}},
    8:  {"backgroundColor": {"red": 1.00, "green": 0.93, "blue": 0.23}},   # yellow
}

def get_sheet():
    gc = gspread.authorize(CREDS)
    sh = gc.open_by_key(GOOGLE_SHEET_ID)
    try:
        ws = sh.worksheet("Jobs")
    except gspread.WorksheetNotFound:
        ws = sh.add_worksheet("Jobs", rows=3000, cols=len(HEADERS) + 1)
        ws.append_row(HEADERS)
        ws.freeze(rows=1)
        ws.format("A1:J1", {
            "textFormat": {"bold": True},
            "backgroundColor": {"red": 0.23, "green": 0.37, "blue": 0.80},
            "horizontalAlignment": "CENTER",
        })
        # format Status column as dropdown hint
        ws.format("J2:J3000", {"wrapStrategy": "CLIP"})
    return ws

def log_jobs(jobs: list):
    if not jobs:
        print("[sheets] nothing to log")
        return
    ws  = get_sheet()
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    rows = []
    for j in jobs:
        rows.append([
            now,
            j.get("title", ""),
            j.get("company", ""),
            j.get("location", "") or "Not specified",
            j.get("source", ""),
            j.get("how_to_apply", "Apply Link"),  # Email / DM / Apply Link
            j.get("ai_score", ""),
            j.get("why_good", "") or "",
            j.get("url", ""),                     # ← original post/job URL
            "To Apply",
        ])
    ws.append_rows(rows, value_input_option="USER_ENTERED")

    # color rows by score (10/9 = green, 8 = yellow)
    total_rows = len(ws.col_values(1))  # current row count
    start_row  = total_rows - len(rows) + 1
    for i, j in enumerate(jobs):
        score  = j.get("ai_score", 8)
        fmt    = PRIORITY_COLORS.get(score, {})
        if fmt:
            row_idx = start_row + i
            ws.format(f"A{row_idx}:J{row_idx}", fmt)

    print(f"[sheets] logged {len(rows)} jobs")
