
# scrapers/linkedin_posts.py
import re
import httpx
from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                  "Chrome/120.0.0.0 Safari/537.36",
}


RSSHUB_QUERIES = [
    "hiring intern SDE 2027",
    "hiring backend intern India",
    "hiring fullstack intern remote",
    "internship opening software engineer India",
    "send resume intern software India",
    "dm me intern developer India",
    "apply email intern SDE India",
    "sde intern",
    "software engineer intern",
    "backend intern",
]

EMAIL_PATTERN = re.compile(r'[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}')
DM_PATTERNS   = ["dm me", "direct message", "message me", "drop a dm",
                  "reach out", "ping me", "message on linkedin", "dm for"]

def detect_how_to_apply(text: str) -> str:
    if EMAIL_PATTERN.search(text):
        return "Email"
    if any(p in text.lower() for p in DM_PATTERNS):
        return "DM"
    return "Apply Link"

def extract_post_url(raw: str) -> str:
    m = re.search(
        r'(https://www\.linkedin\.com/(?:posts|feed/update)/[^\s&"<>]+)', raw)
    return m.group(1) if m else raw

def clean_xml_text(text: str) -> str:
    # remove invalid XML control characters
    text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', '', text)
    # replace unescaped & that aren't part of an entity
    text = re.sub(r'&(?!(?:amp|lt|gt|quot|apos|#\d+|#x[\da-fA-F]+);)', '&amp;', text)
    return text

def parse_rss_with_bs4(xml_text: str) -> list:
    """
    Use BeautifulSoup with lxml-xml parser as fallback —
    much more tolerant of malformed XML than stdlib ET.
    """
    soup  = BeautifulSoup(xml_text, "lxml-xml")
    items = soup.find_all("item")
    posts = []
    for item in items:
        title = item.find("title")
        link  = item.find("link")
        desc  = item.find("description")
        posts.append({
            "title": title.text.strip() if title else "",
            "link":  link.text.strip()  if link  else "",
            "desc":  BeautifulSoup(desc.text, "lxml").get_text(" ").strip()
                     if desc else "",
        })
    return posts

def scrape() -> list:
    jobs     = []
    seen_urls = set()

    for query in RSSHUB_QUERIES:
        url = (f"https://rsshub.app/linkedin/search/posts"
               f"?keywords={query.replace(' ', '%20')}")
        try:
            r        = httpx.get(url, headers=HEADERS, timeout=20)
            cleaned  = clean_xml_text(r.text)
            posts    = parse_rss_with_bs4(cleaned)

            for p in posts:
                post_url = extract_post_url(p["link"])
                if post_url in seen_urls or not p["title"]:
                    continue
                seen_urls.add(post_url)
                full_text    = p["title"] + " " + p["desc"]
                how_to_apply = detect_how_to_apply(full_text)
                jobs.append({
                    "source":       "LinkedIn Posts",
                    "title":        p["title"][:120],
                    "company":      "Via LinkedIn Post",
                    "location":     "",
                    "url":          post_url,
                    "description":  p["desc"][:1500],
                    "how_to_apply": how_to_apply,
                })
        except Exception as e:
            print(f"[linkedin_posts] error for '{query}': {e}")

    print(f"[linkedin_posts] {len(jobs)} posts found "
          f"({sum(1 for j in jobs if j['how_to_apply']=='Email')} email, "
          f"{sum(1 for j in jobs if j['how_to_apply']=='DM')} DM)")
    return jobs
