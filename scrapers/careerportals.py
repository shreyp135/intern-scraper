# scrapers/career_pages.py
import httpx
from bs4 import BeautifulSoup
from config import TARGET_COMPANIES, INCLUDE_KEYWORDS

HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                  "Chrome/120.0.0.0 Safari/537.36",
}

def scrape() -> list:
    jobs = []
    for company in TARGET_COMPANIES:
        try:
            r = httpx.get(company["url"], headers=HEADERS,
                          timeout=15, follow_redirects=True)
            soup = BeautifulSoup(r.text, "lxml")
            text = soup.get_text(separator=" ").lower()

            # check if any intern keyword exists on the page at all
            if not any(kw in text for kw in ["intern", "internship", "trainee"]):
                continue

            # try to extract job links generically
            for a in soup.find_all("a", href=True):
                link_text = a.text.strip().lower()
                href      = a["href"]
                if any(kw in link_text for kw in INCLUDE_KEYWORDS):
                    full_url = href if href.startswith("http") \
                               else company["url"].rstrip("/") + "/" + href.lstrip("/")
                    jobs.append({
                        "source":      "Career Page",
                        "title":       a.text.strip()[:120],
                        "company":     company["name"],
                        "location":    "India",
                        "url":         full_url,
                        "description": f"Found on {company['name']} careers page.",
                    })
        except Exception as e:
            print(f"[career_pages] error @ {company['name']}: {e}")

    print(f"[career_pages] {len(jobs)} roles found")
    return jobs
