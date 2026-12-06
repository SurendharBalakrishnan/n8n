"""Shared LLM helper. Returns parsed JSON from Claude, or the mock fallback if no key is set."""
import json
import os


def ask_json(system: str, user: str, fallback):
    key = os.getenv("ANTHROPIC_API_KEY")
    if not key:
        return fallback()
    try:
        import anthropic

        client = anthropic.Anthropic(api_key=key)
        msg = client.messages.create(
            model=os.getenv("LLM_MODEL", "claude-haiku-5-5"),
            max_tokens=600,
            system=system + " Respond with only valid JSON, no prose, no code fences.",
            messages=[{"role": "user", "content": user}],
        )
        text = msg.content[0].text.strip()
        text = text.removeprefix("```json").removeprefix("```").removesuffix("```").strip()
        return json.loads(text)
    except Exception as exc:  # fall back so the service never crashes on an LLM error
        print(f"LLM call failed, using mock: {exc}", flush=True)
        return fallback()
