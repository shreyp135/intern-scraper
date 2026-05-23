# screener.py
import json
import re
from pathlib import Path
from datetime import datetime
from groq import Groq
from config import GROQ_API_KEY, PROFILE, MIN_SCORE_TO_KEEP

client = Groq(api_key=GROQ_API_KEY)

BORDERLINE_FILE = Path("borderline.json")

SCREEN_PROMPT = """
You are a strict internship screener. Your job is binary — either this role
is genuinely right for this candidate, or it is not. No maybes.

Candidate profile:
{profile}

Job posting:
Title: {title}
Company: {company}
Location: {location}
Description: {description}

Respond ONLY with valid JSON, no markdown, no explanation:
{{
  "is_genuine": true/false,
  "is_internship": true/false,
  "eligible": true/false,
  "match_score": <integer 1-10>,
  "keep": true/false,
  "why_good": "<one line reason, only if keep is true, else null>"
}}

Strict rules:
- is_genuine false → keep must be false. Red flags: vague company, no description,
  commission-based, certificate-only unpaid, diploma mill, MLM structure
- is_internship false → keep must be false. Full-time, contract, freelance = false
- eligible false → keep must be false. Requires 2+ years exp, wrong degree,
  senior/lead/manager title, role clearly not for students
- match_score: how well candidate skills + domain align with this specific role
  10 = perfect (Node.js/React/backend role, intern-level, India/remote)
  7-9 = strong match, candidate can do this
  4-6 = partial match, missing some key skills
  1-3 = wrong domain or stack entirely
- keep = true ONLY IF: is_genuine AND is_internship AND eligible AND match_score >= {min_score}
- keep = false for everything else, no exceptions
- why_good: fill only when keep is true, one line explaining the fit
"""

def load_borderline() -> list:
    if BORDERLINE_FILE.exists():
        return json.loads(BORDERLINE_FILE.read_text())
    return []

def save_borderline(jobs: list):
    BORDERLINE_FILE.write_text(json.dumps(jobs, indent=2))

def screen_job(job: dict) -> dict:
    prompt = SCREEN_PROMPT.format(
        profile=PROFILE,
        title=job.get("title", ""),
        company=job.get("company", ""),
        location=job.get("location", "Not specified"),
        description=job.get("description", "")[:1500],
        min_score=MIN_SCORE_TO_KEEP
    )
    try:
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1,
            max_tokens=200
        )
        content = response.choices[0].message.content.strip()

        # strip markdown fences
        content = content.replace("```json", "").replace("```", "").strip()

        # strip <think>...</think> blocks (some models add these)
        content = re.sub(r"<think>.*?</think>", "", content, flags=re.DOTALL).strip()

        return json.loads(content)

    except json.JSONDecodeError as e:
        print(f"[screener] JSON parse error — {job.get('title')} @ {job.get('company')}: {e}")
        print(f"[screener] raw response: {content[:200]}")
        return {"keep": False, "match_score": 0, "why_good": None,
                "eligible": False}

    except Exception as e:
        print(f"[screener] error — {job.get('title')} @ {job.get('company')}: {e}")
        return {"keep": False, "match_score": 0, "why_good": None,
                "eligible": False}

def screen_all(jobs: list) -> tuple[list, list]:
    kept       = []
    borderline = load_borderline()

    for job in jobs:
        result = screen_job(job)
        score  = result.get("match_score", 0)

        if not result.get("keep", False):
            # borderline — score 7, eligible, genuine, is internship
            # goes into weekly manual review digest instead of being hard dropped
            if (score == 7
                    and result.get("eligible", False)
                    and result.get("is_genuine", False)
                    and result.get("is_internship", False)):
                job["ai_score"] = 7
                job["why_good"] = result.get("why_good")
                borderline.append({
                    **job,
                    "flagged_date": datetime.now().isoformat()
                })
                print(f"[screener] BORDERLINE 7/10 — "
                      f"{job['title']} @ {job['company']}")
            else:
                print(f"[screener] DROP {score}/10 — "
                      f"{job['title']} @ {job['company']}")
            continue

        job["ai_score"] = score
        job["why_good"] = result.get("why_good", "")
        kept.append(job)
        print(f"[screener] KEEP {score}/10 — "
              f"{job['title']} @ {job['company']}")

    # cap borderline buffer at 50 most recent
    save_borderline(borderline[-50:])

    kept.sort(key=lambda x: -x["ai_score"])
    print(f"\n[screener] {len(jobs)} screened → "
          f"{len(kept)} kept | {len(borderline)} borderline")
    return kept, borderline
