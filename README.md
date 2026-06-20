# AURA — Backend

FastAPI + PostgreSQL backend for the **AURA** private-banking relationship-manager
workspace. It serves the exact data the TanStack Router frontend
(`clients.tsx`, `index.tsx`, `recommendations.$id.tsx`, `events.$id.tsx`,
`copilot.tsx`) expects — the JSON shapes are reverse-engineered from how those
components consume `@/lib/mock-data`, so swapping the mock imports for `fetch`
calls is the only frontend change required.

All routes are mounted under **`/api`** to match the frontend's fetch base and
the copilot's `DefaultChatTransport({ api: "/api/chat" })`.

---

## Quick start

```bash
# 1. Start PostgreSQL (Docker)
docker compose up -d

# 2. Install dependencies (a virtualenv is recommended)
pip install -r requirements.txt

# 3. Configure environment
cp .env.example .env          # defaults already match docker-compose.yml

# 4. Seed the book (4 clients, 5 recommendations, 2 events, KPIs)
python -m app.seed

# 5. Run the API
uvicorn app.main:app --reload
```

The API is now at `http://localhost:8000`, interactive docs at
`http://localhost:8000/docs`, and a health probe at `http://localhost:8000/health`.

> **No Docker?** Point `DATABASE_URL` in `.env` at any reachable PostgreSQL
> instance (the URL must use the `postgresql+asyncpg://` driver prefix), then run
> steps 4–5.

---

## Endpoints

Each endpoint maps one-to-one to a helper the frontend imports from
`@/lib/mock-data`:

| Method & path | Frontend helper | Notes |
|---|---|---|
| `GET /api/clients` | `clients` | Full book (clients.tsx, dashboard, copilot count) |
| `GET /api/clients/{id}` | `getClient(id)` | `404` when missing |
| `GET /api/clients/{id}/recommendations` | `getRecsForClient(id)` | Drives the recommendation carousel |
| `GET /api/recommendations` | `recommendations` | Dashboard "Next best actions" |
| `GET /api/recommendations/{id}` | `getRecommendation(id)` | `404` → route `notFound()` |
| `GET /api/recommendations/by-ticker?clientId=&ticker=` | `findRecByTicker(clientId, ticker)` | Returns `null` (200) on a miss |
| `GET /api/events` | `marketEvents` | Dashboard event rows + copilot live alerts |
| `GET /api/events/{id}` | `getEvent(id)` | `404` → route `notFound()` |
| `GET /api/events/by-ticker?ticker=` | `findEventByTicker(ticker)` | Returns `null` (200) on a miss |
| `GET /api/kpis` | `kpis` | `clients`/`aum` derived from the book; `netNewMoney`/`profitability` from `book_metrics` |
| `POST /api/chat` | copilot `useChat` | AI SDK v5 **UI Message Stream** (SSE) |

The `by-ticker` routes are declared before the `{id}` routes so `by-ticker` is
never swallowed as an identifier. Absent optional recommendation sections
(`confidence`, `counterArguments`, `alternatives`, `pastTrack`, `revenueImpact`,
`personalImpact`) are **omitted** from the JSON rather than sent as `null`, so the
frontend's `?.` / `&&` guards behave exactly as they did against the mock data.

---

## Data model

Async **SQLAlchemy 2.0** over **asyncpg**. The frontend reads deeply nested,
largely read-as-a-whole documents (a client's `dna` and `portfolio`, a
recommendation's `reason`/`confidence`/`outreach`, an event's `affected` list).
Rather than shred those into ~20 tables, the design keeps:

- **Queryable attributes as real columns** — the fields the route helpers filter
  on: client `id`; recommendation `id` + `client_id` + `ticker` (powers
  `findRecByTicker`), `priority`, `category`; event `id`; etc.
- **Rich nested blobs as PostgreSQL `JSONB`**, stored in the precise camelCase
  shape the components expect, so they pass straight to the wire.

`serializers.py` builds each response dict explicitly (ORM row → camelCase),
keeping the wire contract unambiguous and easy to eyeball against the `.tsx`
files. Tables are created on boot (`init_db`); for production migrations, swap in
Alembic.

### Seed cross-links

The seed is internally consistent so every frontend link resolves:

- Schneider holds **NVDA** (flagged) → `r-nvda-schneider` (`findRecByTicker`).
- Huber holds **AMZN** (flagged) → `r-amzn-huber`.
- Räber & Ammann hold **AMZN** (flagged) with no client-specific rec → fall
  through to event **`e-amazon`** via `findEventByTicker("AMZN")`.
- Schneider has two open recs → the recommendation carousel renders.
- Opportunity **`e-privatecredit`** fits Ammann and Schneider.

---

## Copilot (`POST /api/chat`)

`copilot.tsx` uses `@ai-sdk/react`'s `useChat` + `DefaultChatTransport`, which
speaks the AI SDK v5 **UI Message Stream** protocol: Server-Sent Events carrying
`start → start-step → text-start → text-delta… → text-end → finish-step → finish`
and a final `[DONE]`, with the response header
`x-vercel-ai-ui-message-stream: v1`.

By default (no `ANTHROPIC_API_KEY`) the endpoint runs a **deterministic reasoner
grounded in your seeded book** — it ranks events by relevance to the query, briefs
exposed/best-fit clients in exposure or fit order, and handles scenario prompts.
It works fully offline, which makes the whole app demoable without any external
calls.

To stream from a real model instead: uncomment `anthropic` in
`requirements.txt`, `pip install anthropic`, and set `ANTHROPIC_API_KEY` (and
optionally `ANTHROPIC_MODEL`) in `.env`. The handler reads all book data from the
database **before** returning the streaming response, since the request-scoped DB
session closes once the handler returns.

---

## Wiring the frontend

The Vite dev server runs on `:5173` and the API on `:8000`. Two options:

1. **Vite proxy (recommended)** — proxy `/api` to the backend so same-origin
   requests just work and CORS is moot:

   ```ts
   // vite.config.ts
   export default defineConfig({
     server: { proxy: { "/api": "http://localhost:8000" } },
   });
   ```

2. **CORS** — call `http://localhost:8000/api/...` directly. The allowed origins
   are configurable via `CORS_ORIGINS` in `.env` (defaults cover `5173` and
   `3000`).

Then replace the `@/lib/mock-data` helpers with `fetch` calls to the matching
endpoints above — the response shapes are identical, including the `?? null`
semantics of the `by-ticker` lookups.

---

## Project layout

```
aura-backend/
├─ app/
│  ├─ main.py            # FastAPI app, CORS, router wiring, lifespan→init_db
│  ├─ config.py          # pydantic-settings (DATABASE_URL, CORS, copilot)
│  ├─ database.py        # async engine, session, Base, init_db
│  ├─ models.py          # Client, Recommendation, MarketEvent, BookMetric
│  ├─ serializers.py     # ORM → camelCase wire dicts
│  ├─ crud.py            # query helpers (mirror the frontend helpers)
│  ├─ seed.py            # python -m app.seed  (idempotent)
│  └─ routers/
│     ├─ clients.py
│     ├─ recommendations.py
│     ├─ events.py
│     ├─ kpis.py
│     └─ chat.py         # AI SDK v5 UI Message Stream
├─ requirements.txt
├─ docker-compose.yml    # postgres:16-alpine
└─ .env.example
```
