# Event Ticket Booking API

A backend for booking event tickets, with a small AI assistant that answers questions about the booking rules. Built with Python and FastAPI, with automated tests and a script that measures how good the assistant's answers are.

I built this to practise backend work properly: login and roles, rules that protect the data, tests, and a retrieval-based (RAG) assistant that says "I don't know" instead of making things up.

## Live demo

- **API (live):** https://event-ticket-booking-api-7gwq.onrender.com
- **Interactive docs:** https://event-ticket-booking-api-7gwq.onrender.com/docs
- **Health check:** https://event-ticket-booking-api-7gwq.onrender.com/health

Try it: open the docs link, register a user with `POST /api/auth/register`, log in with `POST /api/auth/login`, press **Authorize** and paste the token.

It runs on Render's free plan, so please know:

- **Slow first request.** The service sleeps when idle. The first request after a break can take 50 seconds or more.
- **Data resets.** The database is SQLite on a temporary disk. Users, events and bookings are wiped whenever the service restarts. The admin account is recreated automatically at startup from environment settings.
- **Admin access is private.** Creating events needs an admin account, and its login is not published here.

## What it does

- Register and log in (JWT tokens, passwords hashed with bcrypt)
- Admins create events; anyone can list events and filter by category
- Logged-in users book 1 to 10 tickets, see only their own bookings, and cancel them
- Seats are updated with one atomic database update, so two people can't take the last seat at the same time
- An assistant answers questions about the booking policies, shows its sources, and refuses questions the policies do not cover

## Tech stack

Python, FastAPI, SQLAlchemy 2, SQLite, pytest, PyJWT, bcrypt, fastembed (BAAI/bge-small-en-v1.5 embeddings), numpy, Groq API (openai/gpt-oss-20b), deployed on Render

## Run it locally

```
git clone https://github.com/Gaze31/event-ticket-booking.git
cd event-ticket-booking/backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Create a file called `.env` in the `backend` folder (it is ignored by git):

```
SECRET_KEY=put-a-long-random-string-here
GROQ_API_KEY=your-groq-key
GROQ_MODEL=openai/gpt-oss-20b
```

You can make a random secret with `python -c "import secrets; print(secrets.token_hex(32))"`. The Groq key is free to create at console.groq.com. Without it, everything works except the assistant, which returns a 503.

Create an admin user, then start the server:

```
ADMIN_EMAIL=admin@example.com ADMIN_PASSWORD=choose-a-password python seed_admin.py
uvicorn app.main:app --reload
```

Instead of the script, you can set `ADMIN_EMAIL` and `ADMIN_PASSWORD` in `.env`. The server then creates (or promotes) that admin every time it starts.

Open http://127.0.0.1:8000/docs to try every endpoint. Log in at `/api/auth/login`, copy the token, press Authorize and paste it.

The first assistant question is slow because the embedding model (about 70 MB) is downloaded and loaded once.

## Deployment

The live version runs as a Render web service on the free plan, with the `backend` folder as the root directory.

- Build command: `pip install -r requirements.txt`
- Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- Health check path: `/health`
- Environment settings: `APP_ENV=production`, `SECRET_KEY`, `GROQ_API_KEY`, `GROQ_MODEL`, `PYTHON_VERSION`, `ADMIN_EMAIL`, `ADMIN_PASSWORD`

With `APP_ENV=production` the app refuses to start if `SECRET_KEY` is still the built-in default. Secrets are set in the Render dashboard and are never committed to the repository.

## API overview

| Method | Path | Who | What |
|---|---|---|---|
| GET | /health | anyone | is the server running |
| POST | /api/auth/register | anyone | create an account |
| POST | /api/auth/login | anyone | get a token |
| GET | /api/users/me | logged in | who am I |
| POST | /api/events | admin | create an event |
| GET | /api/events | anyone | list events, optional `?category=` |
| GET | /api/events/{id} | anyone | one event |
| POST | /api/bookings | logged in | book 1 to 10 tickets |
| GET | /api/bookings | logged in | my bookings |
| POST | /api/bookings/{id}/cancel | logged in | cancel, seats go back |
| POST | /api/assistant/ask | logged in | ask about the policies |

## Tests

```
cd backend
pytest -q
```

There are 52 tests. The tests never call the real LLM; they use a fake one, so they are fast and free.

## How the assistant works

1. The policy document (`backend/data/policies.md`) is split into chunks, and each chunk keeps its section heading.
2. Each chunk and each question is turned into an embedding. The closest chunks are found with cosine similarity.
3. Chunks below a score cut-off are dropped. If nothing is left, the assistant answers "I don't know" without calling the model at all.
4. Otherwise the model gets the chunks and is told
