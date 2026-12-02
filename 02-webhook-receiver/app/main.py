import hashlib, hmac, json, os
from fastapi import FastAPI, Request, HTTPException, Header
from pydantic import BaseModel, Field, ValidationError

SECRET = os.getenv("WEBHOOK_SECRET", "mysecret")


app = FastAPI(title="Webhook Receiver")


class webHookPayload(BaseModel):
    source: str = Field(min_length=1, max_length=50)
    event_type: str = Field(min_length=1, max_length=100)
    data: dict


@app.post("/webhook")
async def receive(request: Request, x_signature: str = Header(...)):
    body = await request.body()

    expected = hmac.new(SECRET.encode(), body, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, x_signature):
        raise HTTPException(status_code=401, detail="Invalid signature")

    try:
        event = webHookPayload.model_validate_json(body)
    except ValidationError as e:
        raise HTTPException(status_code=422, detail=json.loads(e.json()))

    print("Verified")
    return {
        "status": "received",
        "source": event.source,
        "event_type": event.event_type,
        "data": event.data,
    }
