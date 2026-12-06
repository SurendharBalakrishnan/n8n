import os

import feedparser
import httpx
from fastapi import FastAPI

app = FastAPI(title="A1 Daily RSS Digest")

FEEDS = [f.strip() for f in os.getenv("RSS_FEEDS", "").split(",") if f.strip()]


def build_digest(limit: int = 5) -> list[dict]:
    items = []
    for url in FEEDS:
        feed = feedparser.parse(url)
        for entry in feed.entries[:limit]:
            items.append(
                {
                    "source": feed.feed.get("title", url),
                    "title": entry.get("title", ""),
                    "link": entry.get("link", ""),
                }
            )
    return items


def to_text(items: list[dict]) -> str:
    return "Daily digest\n\n" + "\n".join(f"- [{i['source']}] {i['title']}\n  {i['link']}" for i in items)


@app.get("/health")
def health():
    return {"status": "ok", "feeds": FEEDS}


@app.get("/digest")
def digest(limit: int = 5):
    items = build_digest(limit)
    return {"count": len(items), "items": items}


@app.post("/send")
def send(limit: int = 5):
    text = to_text(build_digest(limit))
    token, chat_id = os.getenv("TELEGRAM_BOT_TOKEN"), os.getenv("TELEGRAM_CHAT_ID")
    if not token or not chat_id:
        return {"sent": False, "reason": "Telegram not configured (dry run)", "preview": text}
    resp = httpx.post(
        f"https://api.telegram.org/bot{token}/sendMessage",
        json={"chat_id": chat_id, "text": text[:4000], "disable_web_page_preview": True},
        timeout=15,
    )
    return {"sent": resp.is_success, "status": resp.status_code}
