# scrapers/wellfound.py
import httpx
from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                  "Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml",
}

URLS = [
    "https://wellfound.com/jobs?role=software-engineer&jobType=internship&locations[]=India",
    "https://wellfound.com/jobs?role=backend-engineer&jobType=internship&locations[]=India",
    "https://wellfound.com/jobs?role=full-stack-engineer&jobType=internship&locations[]=India",
    "https://wellfound.com/jobs?role=devops-engineer&jobType=internship&locations[]=India",
]

def scrape() -> list:
    jobs = []
    for url in URLS:
        try:
            r = httpx.get(url, headers=HEADERS, timeout=15, follow_redirects=True)
            soup = BeautifulSoup(r.text, "lxml")
            cards = soup.find_all("div", attrs={"data-test": "StartupResult"})
            for card in cards:
                title_el   = card.find("span", class_="role")
                company_el = card.find("h2")
                link_el    = card.find("a", href=True)
                location_el= card.find("span", class_="location")
                if not title_el:
                    continue
                jobs.append({
                    "source":      "Wellfound",
                    "title":       title_el.text.strip(),
                    "company":     company_el.text.strip() if company_el else "",
                    "location":    location_el.text.strip() if location_el else "India",
                    "url":         "https://wellfound.com" + link_el["href"] if link_el else url,
                    "description": "",
                })
        except Exception as e:
            print(f"[wellfound] error: {e}")
    print(f"[wellfound] {len(jobs)} jobs found")
    return jobs
