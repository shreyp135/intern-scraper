# scrapers/linkedin_jobs.py
import httpx
import time
from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9",
}

SEARCHES = [
    "SDE intern India",
    "software engineer intern India",
    "backend intern India",
    "fullstack intern India",
    "devops intern India",
    "Node.js intern India",
    "React intern India",
]

def fetch_description(job_url: str) -> str:
    """Fetch the actual job description from the job post page."""
    try:
        r = httpx.get(job_url, headers=HEADERS, timeout=15, follow_redirects=True)
        soup = BeautifulSoup(r.text, "lxml")
        desc_el = soup.find("div", class_="show-more-less-html__markup")
        if desc_el:
            return desc_el.get_text(separator=" ").strip()[:2000]
    except Exception:
        pass
    return ""

def scrape() -> list:
    jobs = []
    seen_urls = set()

    for query in SEARCHES:
        url = (
            "https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search"
            f"?keywords={query.replace(' ', '%20')}"
            "&location=India&f_TPR=r86400&f_JT=I&start=0"
        )
        try:
            r = httpx.get(url, headers=HEADERS, timeout=15)
            soup = BeautifulSoup(r.text, "lxml")
            cards = soup.find_all("li")

            for card in cards:
                title_el    = card.find("h3", class_="base-search-card__title")
                company_el  = card.find("h4", class_="base-search-card__subtitle")
                location_el = card.find("span", class_="job-search-card__location")
                link_el     = card.find("a", class_="base-card__full-link")

                if not title_el or not company_el or not link_el:
                    continue

                # ── Original post URL ──────────────────────────
                post_url = link_el["href"].strip().split("?")[0]  # clean tracking params
                if post_url in seen_urls:
                    continue
                seen_urls.add(post_url)

                # fetch description from the actual post page
                description = fetch_description(post_url)
                time.sleep(1.5)   # polite delay between detail fetches

                jobs.append({
                    "source":       "LinkedIn Jobs",
                    "title":        title_el.text.strip(),
                    "company":      company_el.text.strip(),
                    "location":     location_el.text.strip() if location_el else "India",
                    "url":          post_url,        # ← original job post URL
                    "description":  description,
                    "how_to_apply": "Apply Link",
                })
        except Exception as e:
            print(f"[linkedin_jobs] error for '{query}': {e}")
        time.sleep(3)   # delay between search queries

    print(f"[linkedin_jobs] {len(jobs)} jobs found")
    return jobs
