# Automation 01: Daily RSS Digest to Telegram

Every morning this workflow pulls AI and finance news from several RSS feeds, keeps only the last 24 hours, groups it by source, and sends one clean digest to Telegram.

## Problem

Checking 7 news sites every day costs time, and most of what you open isn't new. This workflow does the collecting and sends only what was published in the last day, in one message.

## Architecture

```
Schedule Trigger
      |
   Feeds  (list of RSS URLs, one item per feed)
      |
 Fetch Feed  (HTTP Request with browser User-Agent)
      |
 Parse XML  (XML to JSON)
      |
Flatten Items  (one item per article, tag source and category)
      |
  Last 24h  (Filter)
      |
Build Message  (sort, top 5 per source, Telegram HTML)
      |
  Telegram  (Send Message)
```

## Nodes

| Node | Type | Purpose |
| --- | --- | --- |
| Schedule Trigger | Schedule Trigger | Runs daily at the chosen time (timezone Asia/Kolkata) |
| Feeds | Code (or Data table) | Outputs one item per feed: `source`, `category`, `url` |
| Fetch Feed | HTTP Request | Downloads each feed as text with a browser User-Agent, On Error: Continue |
| Parse XML | XML | Converts the XML text to JSON, On Error: Continue |
| Flatten Items | Code | Turns each feed into article items and labels them by source and category |
| Last 24h | Filter | Keeps only articles published in the last 24 hours |
| Build Message | Code | Sorts newest first, keeps 5 per source, builds HTML, splits under 4096 characters |
| Telegram | Telegram | Sends the digest with HTML parse mode and link previews disabled |

## Feeds used

| Category | Source |
| --- | --- |
| AI | OpenAI, Google DeepMind, Hugging Face, TechCrunch AI |
| Finance (India) | Economic Times Markets, Business Standard Finance, RBI updates |

Feed URLs are kept in the **Feeds** node. Add or remove a line to change the sources.

## Why HTTP Request + XML instead of the RSS Read node

The RSS Read node ran one feed at a time and some publishers (RBI, ET, TechCrunch) returned empty results to its default request. Fetching with HTTP Request lets us send a normal browser User-Agent, and parsing in our own Code node lets us handle RSS, Atom and RDF feeds the same way.

## Setup

### 1. Create the Telegram bot

1. Open **@BotFather** in Telegram and send `/newbot`.
2. Copy the **token** (looks like `123456789:AAH...`). Treat it like a password.
3. Open your new bot and send `/start`.

### 2. Find your chat ID

- Easiest: message **@userinfobot** and copy the numeric ID it returns.
- Or open `https://api.telegram.org/bot<TOKEN>/getUpdates` after messaging your bot and copy `chat.id`.
- The chat ID is **not** the digits at the start of the token. Using the bot's own ID causes `403 Forbidden: the bot can't send messages to the bot`.
- For a group, the ID is negative. For a channel, add the bot as admin, and the ID starts with `-100`.

### 3. Import and configure in n8n

1. Import `workflow.json` (**Import from file**).
2. In the **Telegram** node, create a credential and paste the bot token.
3. Set **Chat ID** to your numeric ID.
4. Set the workflow timezone to `Asia/Kolkata` under **Workflow Settings**.
5. Set the Schedule Trigger time (for example 08:00).
6. Click **Execute workflow** and check Telegram.
7. Switch the workflow to **Active** so the schedule runs on its own.

## Sample output

```
📰 Daily Digest – 01 Dec 2026

━━ AI ━━

OpenAI
• Netomi unlocks the agentic web for the enterprise
• ...

TechCrunch AI
• Next-gen CPU startup Nuvacore hits $2.2B valuation

━━ Finance ━━

Business Standard
• RBI trims record short dollar forward book to $231.38 billion in October
```

Add a screenshot at `screenshots/telegram-output.png`.

## Problems hit while building (and fixes)

| Problem | Cause | Fix |
| --- | --- | --- |
| One RSS node can read only one URL | RSS Read runs once per input item | Feed list in a Code node, one item per feed |
| 2493 items from 7 feeds | Feeds keep a long history | Filter on `isoDate` for the last 24 hours |
| Some feeds returned `null` rows | Publishers blocked the default RSS request | HTTP Request with a browser User-Agent, On Error: Continue |
| Articles labelled with the wrong source | Labels were matched by position, but failed feeds were skipped so positions shifted | Label each article from its own link domain, matched against the feed list |
| Every source showed `Unknown` | `new URL()` failed silently in the Code node | Regex-based domain extraction |
| Telegram `403 Forbidden: the bot can't send messages to the bot` | Bot ID used as chat ID | Use the personal chat ID from @userinfobot |
| Telegram `404 Not Found` on getUpdates | Malformed URL or token | Use `bot<full token>`, no angle brackets or spaces |

## Limitations

- Feeds that block server IPs may still fail. Failed feeds are skipped and do not stop the run.
- Duplicates can appear if a feed re-publishes an item. A Remove Duplicates node is a planned improvement.
- Items without a publish date are dropped by the filter.

## Next ideas

- Remove Duplicates node keyed on `link`.
- LLM node that writes a 3-line summary of the top stories.
- Feed list in an n8n Data table with an `enabled` column.
- Move `hoursBack`, `maxPerSource` and the chat ID into a Config node.
- Error alert: send a Telegram message if a feed fails.

## Files

| File | What it is |
| --- | --- |
| `workflow.json` | Exported n8n workflow, credentials removed |
| `screenshots/` | Canvas and Telegram output images |
| `README.md` | This file |

## Security note

The bot token lives only in the n8n credential. It is never written into `workflow.json`. Before committing, open the export and search for `token`, `AAH` and your chat ID. If a token is ever exposed, send `/revoke` to @BotFather.
