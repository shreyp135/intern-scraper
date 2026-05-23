# scrapers/telegram_scraper.py
# Called by main.py on demand — fetches messages from all channels since last run
from datetime import datetime, timezone, timedelta

import asyncio
import json
from datetime import datetime, timezone
from pathlib import Path
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import TELEGRAM_API_ID, TELEGRAM_API_HASH, TELEGRAM_CHANNELS, INCLUDE_KEYWORDS
from telethon import TelegramClient

SESSION       = "tg_session"
STATE_FILE    = Path("telegram_state.json")   # persists last-run timestamp

def load_state() -> dict:
    if STATE_FILE.exists():
        return json.loads(STATE_FILE.read_text())
    return {}

def save_state(state: dict):
    STATE_FILE.write_text(json.dumps(state, indent=2, default=str))


async def _fetch_all(since: dict) -> list:
    client = TelegramClient(SESSION, TELEGRAM_API_ID, TELEGRAM_API_HASH)
    await client.start()

    results = []

    for channel in TELEGRAM_CHANNELS:
        cutoff_str = since.get(str(channel))
        if cutoff_str:
            cutoff = datetime.fromisoformat(cutoff_str)
            if cutoff.tzinfo is None:
                cutoff = cutoff.replace(tzinfo=timezone.utc)
        else:
            # First run — only look back 5 days
            cutoff = datetime.now(tz=timezone.utc) - timedelta(days=5)

        newest_seen: datetime | None = None

        try:
            async for msg in client.iter_messages(channel, offset_date=cutoff, reverse=True):
                msg_dt = msg.date
                if msg_dt.tzinfo is None:
                    msg_dt = msg_dt.replace(tzinfo=timezone.utc)

                if newest_seen is None or msg_dt > newest_seen:
                    newest_seen = msg_dt

                text = msg.text or ""
                if any(kw.lower() in text.lower() for kw in INCLUDE_KEYWORDS):
                    username = getattr(msg.chat, "username", None) or str(channel)
                    results.append({
                        "source":      "Telegram",
                        "title":       text[:80].replace("\n", " "),
                        "company":     "Via Telegram",
                        "location":    "",
                        "url":         f"https://t.me/{username}/{msg.id}",
                        "description": text[:1500],
                    })
                    print(f"[telegram] matched: {text[:60]}")

        except Exception as e:
            print(f"[telegram] error fetching {channel}: {e}")

        if newest_seen:
            since[str(channel)] = newest_seen.isoformat()

    await client.disconnect()
    return results

def scrape() -> list:
    state = load_state()
    results, updated_state = asyncio.run(_fetch_and_update(state))
    save_state(updated_state)
    print(f"[telegram] {len(results)} new matching messages")
    return results


async def _fetch_and_update(state: dict):
    results = await _fetch_all(state)
    return results, state   # state is mutated in-place by _fetch_all


if __name__ == "__main__":
    # Quick test run
    items = scrape()
    for item in items:
        print(item["url"], "|", item["title"])
