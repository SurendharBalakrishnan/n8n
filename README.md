# n8n Automations: 30 Days, 30 Workflows

One new n8n workflow every day from Dec 1 to Dec 30, 2026. Each automation lives in its own folder with a README (problem, architecture, setup, lessons) and an importable `workflow.json`.

Built by **Surendhar Balakrishnan** as part of a transition into AI Engineering. The workflows from the later weeks feed into a larger flagship project, an Enterprise Knowledge Assistant (RAG, agents, evals, tracing, guardrails, deploy).

## Automations

| # | Date | Automation | Folder | Status |
| --- | --- | --- | --- | --- |
| 1 | Dec 1 | Daily RSS digest to Telegram | [01-daily-rss-digest-telegram](./01-daily-rss-digest-telegram) | Done |
| 2 | Dec 2 | Webhook receiver (FastAPI, Pydantic, Postgres) | 02-webhook-receiver | Planned |
| 3 | Dec 3 | PDF invoice extractor to JSON | 03-pdf-invoice-extractor | Planned |
| 4 | Dec 4 | LLM email summarizer with structured JSON output | 04-llm-email-summarizer | Planned |
| 5 | Dec 5 | LLM receipt categorizer | 05-receipt-categorizer | Planned |
| ... | ... | Updated daily | ... | ... |

## Repository structure

```
n8n/
├── README.md                          
├── .gitignore
├── 01-daily-rss-digest-telegram/
│   ├── README.md
│   ├── workflow.json                 
│   ├── .env.example
│   └── screenshots/
│       ├── canvas.png
│       └── telegram-output.png
├── 02-webhook-receiver/
│   └── ...
└── docs/
    └── conventions.md                
```

## How to use any workflow

1. Open n8n and create a new workflow.
2. Use the menu (top right) and choose **Import from file**, then select the folder's `workflow.json`.
3. Open each node with a warning icon and attach your own credentials (Telegram, OpenAI, Postgres and so on).
4. Follow the folder's README for the one-time setup (bot tokens, chat IDs, environment variables).
5. Click **Execute workflow** to test, then switch the workflow to **Active**.

## Conventions

- Folder names are `NN-short-name`, lowercase, with hyphens.
- `workflow.json` never contains secrets. Credentials appear only as references, and the export is checked before every commit.
- Every README follows the same sections: Problem, Architecture, Nodes, Setup, Sample output, Limitations, Next ideas.
- One commit per automation, e.g. `feat: add automation 01 daily RSS digest to Telegram`.

## Tech

n8n (self-hosted or cloud), Telegram Bot API, REST/HTTP, JavaScript in Code nodes, Docker.

## Progress log

Follow the daily build on LinkedIn: add your profile link here.

## License

MIT. See [LICENSE](./LICENSE).
