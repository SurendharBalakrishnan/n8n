import hashlib
import hmac
import json

import requests

URL = "http://localhost:8000/webhook"
SECRET = "mysecret"

events = [
    {"source": "github", "event_type": "push", "data": {"repo": "demo"}},
    {
        "source": "github",
        "event_type": "pull_request.opened",
        "data": {
            "repo": "demo",
            "pr_number": 42,
            "title": "Add login",
            "files_changed": 7,
        },
    },
    {
        "source": "razorpay",
        "event_type": "payment.captured",
        "data": {"order_id": "ORD1", "amount": 100},
    },
    {"source": "slack", "event_type": "slash_command", "data": {"command": "/deploy"}},
    {
        "source": "github",
        "event_type": "push",
        "data": {
            "repo": "demo",
            "author": {"name": "SK", "email": "sk@example.com"},
            "tags": ["v1", "release"],
        },
    },
]

for evt in events:
    body = json.dumps(evt).encode()
    sig = hmac.new(SECRET.encode(), body, hashlib.sha256).hexdigest()
    r = requests.post(
        URL, data=body, headers={"X-Signature": sig, "Content-Type": "application/json"}
    )
    print(r.status_code, r.json())
