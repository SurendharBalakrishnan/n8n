import os

import psycopg
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="A2 Webhook Receiver")

DATABASE_URL = os.getenv("DATABASE_URL", "")


class WebhookEvent(BaseModel):
    source: str
    event_type: str
    payload: dict


def get_conn():
    return psycopg.connect(DATABASE_URL, autocommit=True)


@app.on_event("startup")
def init_db():
    with get_conn() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS webhook_events (
                id SERIAL PRIMARY KEY,
                source TEXT NOT NULL,
                event_type TEXT NOT NULL,
                payload JSONB NOT NULL,
                received_at TIMESTAMPTZ NOT NULL DEFAULT now()
            )
            """
        )


@app.get("/health")
def health():
    try:
        with get_conn() as conn:
            conn.execute("SELECT 1")
        return {"status": "ok", "db": "connected"}
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"db error: {exc}")


@app.post("/webhook", status_code=201)
def receive(event: WebhookEvent):
    import json

    with get_conn() as conn:
        row = conn.execute(
            "INSERT INTO webhook_events (source, event_type, payload) VALUES (%s, %s, %s::jsonb) RETURNING id",
            (event.source, event.event_type, json.dumps(event.payload)),
        ).fetchone()
    return {"id": row[0], "stored": True}


@app.get("/events")
def list_events(limit: int = 20):
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT id, source, event_type, payload, received_at FROM webhook_events ORDER BY id DESC LIMIT %s",
            (limit,),
        ).fetchall()
    return [
        {"id": r[0], "source": r[1], "event_type": r[2], "payload": r[3], "received_at": r[4].isoformat()}
        for r in rows
    ]
