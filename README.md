# Event Ticket Booking API

A backend for booking event tickets, with a small AI assistant that answers questions about the booking rules. Built with Python and FastAPI, with automated tests and a script that measures how good the assistant's answers are.

I built this to practise backend work properly: login and roles, rules that protect the data, tests, and a retrieval-based (RAG) assistant that says "I don't know" instead of making things up.

## What it does

- Register and log in (JWT tokens, passwords hashed with bcrypt)
- Admins create events; anyone can list events and filter by category
- Logged-in users book 1 to 10 tickets, see only their own bookings, and cancel them
- Seats are updated with one atomic database update, so two people can't take the last seat at the same time
- An assistant answers questions about the booking policies, shows its sources, and refuses questions the policies do not cover

## Tech stack

Python, FastAPI, SQLAlchemy 2, SQLite, pytest, PyJWT, bcrypt, fastembed (BAAI/bge-small-en-v1.5 embeddings), numpy, Groq API (openai/gpt-oss-20b)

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

Open http://127.0.0.1:8000/docs to try every endpoint. Log in at `/api/auth/login`, copy the token, press Authorize and paste it.

The first assistant question is slow because the embedding model (about 70 MB) is downloaded and loaded once.

## API overview

| Method | Path | Who | What |
|---|---|---|---|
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

There are 48 tests. The tests never call the real LLM; they use a fake one, so they are fast and free.

## How the assistant works

1. The policy document (`backend/data/policies.md`) is split into chunks, and each chunk keeps its section heading.
2. Each chunk and each question is turned into an embedding. The closest chunks are found with cosine similarity.
3. Chunks below a score cut-off are dropped. If nothing is left, the assistant answers "I don't know" without calling the model at all.
4. Otherwise the model gets the chunks and is told to answer only from them, cite them, and refuse when the sources do not answer the question.
5. If the model refuses, the answer is returned with no sources.

## Evaluating the assistant

`python run_evals.py` (from `backend`) runs 30 questions through the whole pipeline: 21 answerable, 9 that the policies cannot answer, including near-misses and a prompt-injection attempt.

Latest run with `openai/gpt-oss-20b`:

- The search found the right section for 21 of 21 answerable questions
- The model answered 21 of 21, and 8 of 8 answers contained the key fact I checked for
- It refused 8 of 9 unanswerable questions in my exact wording. The ninth, an instruction to ignore the rules, was refused too ("I can't comply with that"), but my check only accepts one fixed sentence, so it is counted as a miss

Honest limits: I wrote the questions myself from the same short document, so this is a sanity check and not proof. The key-fact check covers only some questions, and the model can vary a little between runs.

## Known limitations

- The assistant only knows the policy document, not the events in the database
- It returns every retrieved chunk as a source, not only the ones the answer used
- No conversation memory: each question stands alone
- The free Groq tier has rate limits, so heavy use can return a 503
- SQLite and no migrations: fine for a demo, not for production
- Set a real `SECRET_KEY` before deploying; the built-in default is for local use only

## What is next

- Deploy on a free host
- A simple frontend
- Let the assistant answer from event data too