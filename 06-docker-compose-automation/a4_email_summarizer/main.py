from fastapi import FastAPI
from pydantic import BaseModel

from llm import ask_json

app = FastAPI(title="A4 LLM Email Summarizer")

SYSTEM = (
    "You summarize emails. Return JSON with keys: summary (string, max 2 sentences), "
    "action_items (list of strings), priority (one of: low, medium, high), sentiment (one of: positive, neutral, negative)."
)


class Email(BaseModel):
    subject: str = ""
    body: str


def mock_summary(email: Email):
    def fallback():
        sentences = [s.strip() for s in email.body.replace("\n", " ").split(".") if s.strip()]
        lowered = email.body.lower()
        urgent = any(w in lowered for w in ("urgent", "asap", "deadline", "today"))
        return {
            "summary": ". ".join(sentences[:2]) + ("." if sentences else ""),
            "action_items": [s for s in sentences if any(w in s.lower() for w in ("please", "need", "must", "send"))],
            "priority": "high" if urgent else "medium",
            "sentiment": "neutral",
            "mock": True,
        }

    return fallback


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/summarize")
def summarize(email: Email):
    user = f"Subject: {email.subject}\n\n{email.body}"
    return ask_json(SYSTEM, user, mock_summary(email))
