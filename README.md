# Event Ticket Booking

A full-stack ticket booking app: a FastAPI backend, a React frontend, and an assistant that answers booking-rule questions from a policy document.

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
- An assistant that answers questions about booking and cancellation rules, using only the policy document, and says "I don't know" when the document has no answer

## How it is built

**Backend** (`backend/`): Python, FastAPI, SQLAlchemy 2.x, PostgreSQL (SQLite for local work and tests), Pydantic v2, PyJWT, bcrypt

- Seat counts are changed with atomic database updates, so two people cannot book the same last seats
- Cancelling checks the booking's current state in the same update, so a double cancel cannot return seats twice
- Order of checks on cancel: ownership (404), already cancelled (409), more than booked (400)
- The app refuses to start in production with the default secret key
- Admin user and demo events are created on startup from environment settings

**Assistant** (`backend/app/rag/`): the policy file is split into chunks, embedded with `BAAI/bge-small-en-v1.5` (fastembed), and searched with cosine similarity. The best chunks go to an LLM (Groq) with an instruction to use only those sources. If nothing scores high enough, or the model cannot answer from them, the reply is a fixed "I don't know".

**Frontend** (`frontend/`): React and Vite, plain CSS, `fetch`. The token is stored in `localStorage`, and an expired token logs the user out and opens the login window.

**Tests:** 65 automated tests with pytest, covering auth, events, bookings, cancellation, the assistant, CORS and startup seeding. Each test uses its own temporary database.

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

## What I would do next

- Return only the sources the assistant actually cited
- Add payments and email confirmations