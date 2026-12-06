from fastapi import FastAPI
from pydantic import BaseModel

from llm import ask_json

app = FastAPI(title="A5 LLM Receipt Categorizer")

CATEGORIES = ["food", "transport", "shopping", "utilities", "health", "entertainment", "other"]

SYSTEM = (
    "You categorize receipts. Return JSON with keys: category (one of "
    + ", ".join(CATEGORIES)
    + "), merchant (string), amount (number or null), confidence (0 to 1)."
)

KEYWORDS = {
    "food": ["restaurant", "cafe", "coffee", "pizza", "swiggy", "zomato", "grocery", "biryani"],
    "transport": ["uber", "ola", "fuel", "petrol", "metro", "bus", "train", "taxi"],
    "shopping": ["amazon", "flipkart", "mall", "store"],
    "utilities": ["electricity", "water", "internet", "broadband", "recharge", "gas"],
    "health": ["pharmacy", "hospital", "clinic", "medical"],
    "entertainment": ["netflix", "movie", "cinema", "spotify"],
}


class Receipt(BaseModel):
    text: str


def mock_categorize(text: str):
    def fallback():
        lowered = text.lower()
        category = next((c for c, words in KEYWORDS.items() if any(w in lowered for w in words)), "other")
        import re

        m = re.search(r"([\d,]+\.?\d*)", text)
        return {
            "category": category,
            "merchant": text.split("\n")[0][:40],
            "amount": float(m.group(1).replace(",", "")) if m else None,
            "confidence": 0.5,
            "mock": True,
        }

    return fallback


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/categorize")
def categorize(receipt: Receipt):
    return ask_json(SYSTEM, receipt.text, mock_categorize(receipt.text))
