from fastapi import FastAPI, Request
from pydantic import BaseModel, Field

app = FastAPI(title="Webhook Receiver")


class webHookPayload(BaseModel):
    source: str = Field(min_length=1, max_length=50)
    event_type: str = Field(min_length=1, max_length=100)
    data: dict


@app.post("/webhook")
async def receive(event: webHookPayload):
    print("Received:", event)
    return {
        "status": "received",
        "source": event.source,
        "event_type": event.event_type,
        "data": event.data,
    }
