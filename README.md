# Shop Fix Log

Shop Fix Log is a simple fault tracker for a shop or café. Staff can look up a short help guide, report a broken card machine or printer, and follow each fault from **Open** to **In progress** to **Resolved**.

This demo is set in a made-up venue called **Harbour Lane Coffee**. The sample tickets are invented for training. They are not real workplace outages.

## Who this is for

- **Shop managers and staff** get a clear board of what is broken, who reported it, and what has already been tried.
- **Hiring managers** can see a small, complete IT support tool: a web screen, a database, a strict status workflow, reports on time-to-close, automated tests, and Docker.

## What you can do

1. **Read a help article** before logging a ticket. There are three plain-English guides:
   - Restarting the Card Machine
   - Clearing a Receipt Printer Jam
   - Troubleshooting Venue Wi-Fi
2. **Report a fault** with a title, category, priority, your name, and a short description.
3. **Work the issue board**, grouped by Open, In progress, and Resolved. You can also filter by status or category.
4. **Open a ticket** to start work, mark it resolved with a note, or reopen it if the fault comes back.
5. **Check time-to-close**. Resolved tickets show how long they took. The board also shows the average resolution time.

Faults cannot skip steps. A ticket cannot jump from Open straight to Resolved, and it cannot move to a made-up status such as “closed”. If someone tries, the app explains the next allowed step.

## Categories and priorities

| Category | Meaning |
| --- | --- |
| `card_machine` | Card payment terminal |
| `printer` | Receipt or ticket printer |
| `wifi` | Staff or guest Wi-Fi |
| `till` | Cash till or drawer |
| `other` | Anything else on the shop floor |

Priorities are `low`, `medium`, and `high`.

## Run it on your computer

You need Python 3.12 or newer.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Then open [http://127.0.0.1:8000](http://127.0.0.1:8000).

The first start creates a local SQLite database and loads the Harbour Lane Coffee demo tickets.

## Run it with Docker

```bash
docker compose up --build
```

Then open [http://127.0.0.1:8000](http://127.0.0.1:8000). Ticket data is kept in a Docker volume, so it is still there after a restart.

## Useful pages

| Page | Address |
| --- | --- |
| Issue board | `/` |
| Report a fault | `/issues/new` |
| Help articles | `/articles` |
| Health check | `/health` |

## JSON API

The same information is available as JSON, which is handy for checks and integrations.

| Action | Request |
| --- | --- |
| List issues and summary metrics | `GET /api/issues` |
| Filter issues | `GET /api/issues?status=open&category=wifi` |
| Create an issue | `POST /api/issues` |
| Read one issue | `GET /api/issues/{id}` |
| Change status | `POST /api/issues/{id}/status` |
| List help articles | `GET /api/articles` |
| Health check | `GET /health` |

Example: start work on ticket 1.

```bash
curl -X POST http://127.0.0.1:8000/api/issues/1/status \
  -H "Content-Type: application/json" \
  -d '{"status": "in_progress"}'
```

Example: mark it resolved.

```bash
curl -X POST http://127.0.0.1:8000/api/issues/1/status \
  -H "Content-Type: application/json" \
  -d '{"status": "resolved", "resolution_notes": "Restarted the card machine and ran a test payment."}'
```

## Tests

```bash
pytest
```

The tests cover creating tickets, rejecting bad input, allowing only valid status changes, calculating time-to-close, and loading the help articles and web pages.

GitHub Actions runs the same test suite on every push.

## Project layout

```text
app/                 FastAPI app, database helpers, templates, and CSS
app/templates/       HTML pages
app/static/          Stylesheet
tests/               Automated tests
Dockerfile           Container image
docker-compose.yml   One-command local run
.github/workflows/   Continuous integration
```

## Notes for a real shop

This portfolio demo has no staff login. A live shop system would add sign-in, backups, and a named owner for each ticket. The workflow rules, timestamps, and help articles are the parts a small venue would actually use on day one.
