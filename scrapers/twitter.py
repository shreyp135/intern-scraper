# scrapers/twitter.py — full replacement

import httpx

HN_SEARCH_URL = "https://hn.algolia.com/api/v1/search"

QUERIES = [
    "intern software engineer",
    "intern backend node",
    "intern fullstack react",
    "intern devops",
]

def scrape() -> list:
    jobs = []
    seen = set()
    for query in QUERIES:
        try:
            r = httpx.get(HN_SEARCH_URL, params={
                "query": query,
                "tags": "comment,story",
                "numericFilters": "created_at_i>1700000000"
            }, timeout=15)
            data = r.json()
            for hit in data.get("hits", []):
                text  = hit.get("comment_text") or hit.get("title") or ""
                url   = f"https://news.ycombinator.com/item?id={hit['objectID']}"
                if url in seen or len(text) < 30:
                    continue
                seen.add(url)
                jobs.append({
                    "source":       "HackerNews",
                    "title":        text[:80].replace("\n", " "),
                    "company":      "Via HN",
                    "location":     "",
                    "url":          url,
                    "description":  text[:1500],
                    "how_to_apply": "Apply Link",
                })
        except Exception as e:
            print(f"[hn] error for '{query}': {e}")
    print(f"[hn] {len(jobs)} posts found")
    return jobs
