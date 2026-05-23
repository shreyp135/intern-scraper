# config.py
import os
from dotenv import load_dotenv
load_dotenv()

# ── API Keys ───────────────────────────────────────────────────
GROQ_API_KEY        = os.getenv("GROQ_API_KEY")
TELEGRAM_API_ID     = os.getenv("TELEGRAM_API_ID")
TELEGRAM_API_HASH   = os.getenv("TELEGRAM_API_HASH")
EMAIL_SENDER        = os.getenv("EMAIL_SENDER")       # your Gmail
EMAIL_PASSWORD      = os.getenv("EMAIL_PASSWORD")     # app password
EMAIL_RECEIVER      = os.getenv("EMAIL_RECEIVER")     # your email
GOOGLE_SHEET_ID     = os.getenv("GOOGLE_SHEET_ID")    # from sheet URL

# ── Your Profile (screener uses this) ─────────────────────────
PROFILE = """
Batch: 2027 (3rd year, pre-final year student)
Degree: B.Tech Computer Science
Skills: JavaScript, Node.js, React, Next.js, C++
Domains: Backend/APIs, Fullstack, DevOps/Infrastructure, Software Engineering
Locations: Remote, Bangalore, Delhi/NCR, any metro
Companies: Product companies, funded startups, early-stage startups — all fine
NOT interested in: non-tech roles, sales, marketing, content, data entry,
                   unpaid with no stipend or stipend less than 15k, roles requiring 2+ years experience
AVOID: certificate farms, unknown micro-startups with no web presence,
       job aggregator platforms posting on behalf of others,
       companies with no LinkedIn page or website,

"""

# ── Target companies for career page scraping ─────────────────
TARGET_COMPANIES = [
    {"name": "Google",      "url": "https://careers.google.com/jobs/results/?q=software+intern"},
    {"name": "Microsoft",   "url": "https://jobs.careers.microsoft.com/global/en/search?q=intern&p=Software%20Engineering"},
    {"name": "Atlassian",   "url": "https://www.atlassian.com/company/careers/all-jobs?team=Interns"},
    {"name": "Razorpay",    "url": "https://razorpay.com/jobs/#openings"},
    {"name": "CRED",        "url": "https://careers.cred.club/"},
    {"name": "Zepto",       "url": "https://jobs.lever.co/zepto"},
    {"name": "Groww",       "url": "https://groww.in/careers"},
    {"name": "Swiggy",      "url": "https://careers.swiggy.com/#careers"},
    {"name": "Zomato",      "url": "https://www.zomato.com/careers"},
    {"name": "PhonePe",     "url": "https://www.phonepe.com/careers/all-jobs/"},
    {"name": "Meesho",      "url": "https://meesho.io/jobs"},
    {"name": "Postman",     "url": "https://www.postman.com/company/careers/"},
    {"name": "BrowserStack","url": "https://www.browserstack.com/careers"},
    {"name": "HasuraHQ",    "url": "https://hasura.io/careers/"},
    {"name": "Setu",        "url": "https://setu.co/careers"},
]

# ── Telegram channels to monitor ──────────────────────────────
TELEGRAM_CHANNELS = [
    "internfreak",
    "algoprep_in",
    "jobsvillaa",
    "goyalarsh",
    "TechUprise_Updates",
    "jobs_and_internships_updates",
    "vijaykushal",
    
]

# ── Keywords for filtering ─────────────────────────────────────
INCLUDE_KEYWORDS = [
    "intern", "internship", "sde intern", "software intern",
    "backend intern", "fullstack intern", "devops intern",
    "software engineer intern", "2027 batch", "pre-final",
    "fresher", "entry level", "junior", "trainee"
]

EXCLUDE_KEYWORDS = [
    "senior", "lead", "manager", "director", "10+ years",
    "5+ years", "7+ years", "MBA", "sales intern",
    "marketing intern", "content intern", "data entry",
    "unpaid", "commission", "MLM"
]

# ── Scoring — binary mode ──────────────────────────────────────
MIN_SCORE_TO_KEEP = 8   # strictly >= 8 AND eligible → kept. Else dropped.
