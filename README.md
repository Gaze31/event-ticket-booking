# Event Ticket Booking

A full-stack ticket booking app with AI customer support: a FastAPI backend, a React frontend, an assistant that answers booking-rule questions, and support replies that AI drafts and a person approves.

**Live demo**

- App: https://frontend-vjiq.vercel.app
- API docs: https://event-ticket-booking-api-7gwq.onrender.com/docs
- Health check: https://event-ticket-booking-api-7gwq.onrender.com/health

The demo runs on free plans, so please read the notes at the bottom: the first load can take up to a minute.

## What it does

- Register and log in (JWT, bcrypt-hashed passwords)
- Browse events, filter by category, see live seat counts
- Book 1 to 10 tickets; a booking is confirmed only if enough seats are left
- Cancel a whole booking, or only some of its tickets; the cancelled seats go back on sale straight away
- Admins create and manage events; normal users cannot
- Customers can write to support and read the reply in the app. AI drafts each reply, but the customer sees it only after an admin has checked and approved it
- An assistant that answers questions about booking and cancellation rules, using only the policy document, and says "I don't know" when the document has no answer

## AI support, checked by a person

The drafts are written by [FlowPilot](https://github.com/Gaze31/flowpilot), my own workflow engine, which runs on a separate server (AWS EC2).

```mermaid
flowchart LR
    C[Customer] -- sends a message --> APP[Booking app]
    APP -- new messages, every hour --> F[FlowPilot]
    F -- asks Gemini, sends drafts back --> APP
    APP -- drafts --> A[Admin fixes and approves]
    A -- approved reply --> C
```

A message moves through three states: `new`, `drafted`, `answered`.

- **AI never replies on its own.** Until an admin approves, the customer only sees "Waiting for a reply". The API doesn't send the draft to them at all.
- **Two kinds of access.** FlowPilot uses its own key (`X-Support-Key`), which can only read new messages and save drafts. Only an admin login can approve. If no key is set, those two routes stay locked.
- **Safe to run twice.** Only `new` messages accept a draft, so a second run can't overwrite one. Only `drafted` messages can be approved (409 otherwise).
- **Nothing gets lost.** If FlowPilot or the AI is down, the message stays `new` and is picked up on the next run.
- The review button is hidden for normal users, but the real lock is the admin check on the server.

How good the drafts are, and where they fail, is measured in the [FlowPilot README](https://github.com/Gaze31/flowpilot#support-replies-for-another-app).

## How it is built

**Backend** (`backend/`): Python, FastAPI, SQLAlchemy 2.x, PostgreSQL (SQLite for local work and tests), Pydantic v2, PyJWT, bcrypt

- Seat counts are changed with atomic database updates, so two people cannot book the same last seats
- Cancelling checks the booking's current state in the same update, so a double cancel cannot return seats twice
- Order of checks on cancel: ownership (404), already cancelled (409), more than booked (400)
- The app refuses to start in production with the default secret key
- Admin user and demo events are created on startup from environment settings

**Assistant** (`backend/app/rag/`): the policy file is split into chunks, embedded with `BAAI/bge-small-en-v1.5` (fastembed), and searched with cosine similarity. The best chunks go to an LLM (Groq) with an instruction to use only those sources. If nothing scores high enough, or the model cannot answer from them, the reply is a fixed "I don't know".

**Frontend** (`frontend/`): React and Vite, plain CSS, `fetch`. The token is stored in `localStorage`, and an expired token logs the user out and opens the login window.

**Tests:** 81 automated tests with pytest, covering auth, events, bookings, cancellation, support messages and approvals, the assistant, CORS and startup seeding. Each test uses its own temporary database.

## API

| Method | Path | Notes |
|---|---|---|
| GET | `/health` | Health check |
| POST | `/api/auth/register` | Create an account |
| POST | `/api/auth/login` | Returns a JWT |
| GET | `/api/events` | Optional `?category=` filter |
| POST | `/api/events` | Admin only |
| POST | `/api/bookings` | Body: `event_id`, `quantity` (1 to 10) |
| GET | `/api/bookings` | The current user's bookings |
| POST | `/api/bookings/{id}/cancel` | Optional body `{"quantity": n}` cancels only n tickets; no body cancels all |
| POST | `/api/support` | Send a support message, optionally about one of your bookings |
| GET | `/api/support` | Your own messages, with the reply once it is approved |
| GET | `/api/support/inbox` | Support key only: the 5 oldest new messages |
| POST | `/api/support/drafts` | Support key only: save AI drafts |
| GET | `/api/support/drafts` | Admin only: drafts waiting for review |
| POST | `/api/support/{id}/approve` | Admin only. Body: `reply`, the final text |
| POST | `/api/assistant/ask` | Body: `question`; returns `answer` and `sources` |

Full interactive docs are at `/docs`.

## Run it locally

Backend:

```
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Frontend (in a second terminal):

```
cd frontend
npm install
npm run dev
```

The frontend opens at http://localhost:5173 and talks to http://127.0.0.1:8000 by default.

Run the tests:

```
cd backend
pytest -q
```

## Settings

Set these as environment variables (never commit real values):

| Name | Used for |
|---|---|
| `APP_ENV` | Set to `production` to turn on the secret-key safety check |
| `DATABASE_URL` | PostgreSQL address. Without it, the app uses a local SQLite file |
| `SECRET_KEY` | Signs login tokens |
| `ADMIN_EMAIL`, `ADMIN_PASSWORD` | Creates (or promotes) an admin at startup |
| `SUPPORT_API_KEY` | The key FlowPilot uses to read new messages and save drafts |
| `GROQ_API_KEY`, `GROQ_MODEL` | The assistant's language model |
| `CORS_ORIGINS` | Comma-separated list of frontend addresses allowed to call the API |
| `SEED_DEMO_EVENTS` | Set to `true` to create demo events when the database is empty |
| `VITE_API_URL` | Frontend only: the API address |

## Deployment

- Backend on Render (free web service), root directory `backend`, start command `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- Frontend on Vercel (free plan), root directory `frontend`
- Database on Neon (free PostgreSQL)

## Notes about the free demo

- The server sleeps when idle, so the first request can take up to a minute. The page shows a message while it wakes up.
- Accounts and bookings are stored in a hosted PostgreSQL database (Neon), so they are kept when the server restarts.
- The assistant loads a small embedding model on first use, so its first answer can be slow.
- The admin login is not public.
- Support drafts are written once an hour, so a reply is not instant.

## What I would do next

- Tell customers by email when their reply is ready
- Return only the sources the assistant actually cited
- Add payments and email confirmations