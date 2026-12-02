from operator import add
import hashlib, hmac, json, os
from datetime import datetime, timezone
from fastapi import Depends, FastAPI, Request, HTTPException, Header
from pydantic import BaseModel, Field, ValidationError
from sqlalchemy import Column, DateTime, Integer, String, create_engine
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Session, declarative_base, sessionmaker

SECRET = os.getenv("WEBHOOK_SECRET", "mysecret")

DATABASEURL = os.getenv(
    "DATABASE_URL", "postgresql://user:password@localhost:5432/webhooks"
)

engine = create_engine(DATABASEURL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class Event(Base):
    __tablename__ = "events"

    id = Column(Integer, primary_key=True, index=True)
    source = Column(String(50), nullable=False)
    event_type = Column(String(100), nullable=False)
    data = Column(JSONB, nullable=False)
    received_at = Column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )


class webHookPayload(BaseModel):
    source: str = Field(min_length=1, max_length=50)
    event_type: str = Field(min_length=1, max_length=100)
    data: dict


app = FastAPI(title="Webhook Receiver")
Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.post("/webhook")
async def receive(
    request: Request, x_signature: str = Header(...), db: Session = Depends(get_db)
):
    body = await request.body()

    expected = hmac.new(SECRET.encode(), body, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, x_signature):
        raise HTTPException(status_code=401, detail="Invalid signature")

    try:
        evt = webHookPayload.model_validate_json(body)
    except ValidationError as e:
        raise HTTPException(status_code=422, detail=json.loads(e.json()))

    row = Event(source=evt.source, event_type=evt.event_type, data=evt.data)
    db.add(row)
    db.commit()
    return {"id": row.id, "message": "Event received successfully"}


@app.get("/events")
def list_events(limit: int = 20, db: Session = Depends(get_db)):
    rows = db.query(Event).order_by(Event.id.desc()).limit(limit).all()
    return [
        {
            "id": r.id,
            "source": r.source,
            "type": r.event_type,
            "payload": r.data,
            "received_at": r.received_at,
        }
        for r in rows
    ]
