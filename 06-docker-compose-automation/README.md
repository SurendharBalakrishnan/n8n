# Automations 1 to 5, one Docker Compose stack

Five small FastAPI automations that run together with one command. Automation 6 of the 30-day challenge.

| # | Service | Port | What it does |
| --- | --- | --- | --- |
| 1 | `a1-rss-digest` | 8001 | Reads RSS feeds, builds a digest, optionally sends it to Telegram |
| 2 | `a2-webhook` | 8002 | Receives webhooks, validates with Pydantic, stores in Postgres |
| 3 | `a3-invoice` | 8003 | Extracts invoice fields from an uploaded PDF as JSON |
| 4 | `a4-email-summarizer` | 8004 | LLM email summary as structured JSON |
| 5 | `a5-receipt` | 8005 | LLM receipt categorizer |

Automations 4 and 5 run in mock mode when `ANTHROPIC_API_KEY` is empty, so everything works with no keys.

## How it is built

- One shared multi-stage `Dockerfile`. Stage 1 installs dependencies into a venv, stage 2 copies only the venv and the app code, so the final image stays small and runs as a non-root user.
- The `APP` build arg picks which folder is copied in, so five services share one image recipe.
- Postgres has a healthcheck, and automation 2 waits for it with `depends_on: condition: service_healthy`.
- Data persists in the `pgdata` volume.

## Run

```bash
cp .env.example .env        # edit POSTGRES_PASSWORD, optionally add ANTHROPIC_API_KEY
docker compose up --build -d
docker compose ps
```

Swagger docs for each service: http://localhost:8001/docs ... http://localhost:8005/docs

## Stop

```bash
docker compose down         # keep data
docker compose down -v      # also delete the Postgres volume
```
