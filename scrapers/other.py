# scrapers/job_board.py
# Generic scraper — paste your private job board URL in config
import httpx
from bs4 import BeautifulSoup
from config import INCLUDE_KEYWORDS

HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                  "Chrome/120.0.0.0 Safari/537.36",
}

# ← put your private job board URL here
JOB_BOARD_URL = "https://aman0046.github.io/job-portal/"

def scrape() -> list:
    jobs = []
    try:
        r = httpx.get(JOB_BOARD_URL, headers=HEADERS,
                      timeout=15, follow_redirects=True)
        soup = BeautifulSoup(r.text, "lxml")
        for a in soup.find_all("a", href=True):
            text = a.text.strip().lower()
            if any(kw in text for kw in INCLUDE_KEYWORDS):
                href = a["href"]
                full_url = href if href.startswith("http") \
                           else JOB_BOARD_URL.rstrip("/") + "/" + href.lstrip("/")
                jobs.append({
                    "source":      "Job Board",
                    "title":       a.text.strip()[:120],
                    "company":     "Via Job Board",
                    "location":    "",
                    "url":         full_url,
                    "description": "",
                })
    except Exception as e:
        print(f"[job_board] error: {e}")
    print(f"[job_board] {len(jobs)} jobs found")
    return jobs
