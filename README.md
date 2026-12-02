# Cover Board

A small demo for a home cleaning company: a supervisor's day board that helps when a cleaner calls in sick.

**Demo:** https://cover-board.onrender.com
No login needed. The demo runs on a free plan, so the first load can take up to a minute.
If the board looks empty, click **Reset demo** (it creates fresh visits for today).

## Problem

A cleaner calls in sick in the morning. The supervisor has to:

1. see which visits are now without a cleaner,
2. find someone who can replace them,
3. inform the new cleaner and the customer.

Usually this means checking calendars, phoning people and writing messages by hand. Cover Board shows the whole day on one board and turns this into a few clicks.

## How to try it

1. Click **Mark sick** next to Aino Virtanen. Her visits move to "No cleaner".
2. Click **Find replacement** on one of the visits. You see the suitable cleaners, best first, with reasons.
3. Click **Assign**. The board updates and two messages appear: an SMS to the cleaner and an email to the customer.
4. Click **Reset demo** to start again.

All people, addresses and visits are fictional. Messages are only saved to an outbox in the database, nothing is really sent.

## Main decisions

- **Rules first, then score.** A cleaner is not suggested if they are sick, allergic to the customer's pet or already have a visit at the same time. The others are ranked:
  - knows the customer (has cleaned there before): +100
  - same area as the customer: +10
  - each visit already assigned today: −1
- **Reasons are shown** next to every candidate ("knows customer", "same area", "2 visits today"), so the supervisor understands why someone is suggested.
- **The supervisor decides.** The app only suggests. A person clicks Assign.
- **Messages are written automatically** with the time, address and key location, so the supervisor does not have to type them.
- **GET for reading, POST for actions** (mark sick, assign, reset). After every action the page loads the board again from the server, so it always shows the real data.
- **Simple stack:** FastAPI + SQLModel + PostgreSQL in the backend, plain HTML, CSS and JavaScript in the frontend. No frameworks, so the code is easy to read.

## Testing

- **Automated tests** with pytest in `backend/tests/test_api.py`. They call the API and check that:
  - a cleaner with an allergy to the customer's pet is not suggested,
  - a cleaner who is busy at that time is not suggested,
  - the best candidate is the cleaner who knows the customer.
- **Manual testing** of the whole flow in the browser, locally and on the deployed demo.

## Not finished / next steps

- No login or user roles. It is a demo.
- Messages are not really sent (no SMS or email service).
- Only today is shown. There is no calendar for other days.
- A sick cleaner cannot be marked healthy again, only with Reset demo.
- No clear error message for a visit or cleaner that does not exist (the API should return 404).
- The tests use the same database as the app and reset it. A separate test database would be better.
- More tests: sick cleaner, assigning and the messages.

## Project structure

```
backend/
  app/
    main.py        FastAPI app, serves the API and the frontend
    models.py      database tables: Cleaner, Customer, Visit, Message
    seed.py        fictional demo data
    database.py    database connection
    routers/
      board.py     GET /api/board, GET /api/outbox, POST /api/demo/reset
      cleaners.py  POST /api/cleaners/{id}/sick
      visits.py    GET /api/visits/{id}/candidates, POST /api/visits/{id}/assign/{cleaner_id}
  tests/
    test_api.py
frontend/
  index.html
  css/styles.css
  js/app.js
docker-compose.yml   local PostgreSQL
```

## Run locally

Requirements: Python 3.12+ and Docker.

```
# 1. start the database
docker compose up -d db

# 2. settings
cp .env.example .env
# in .env set: DATABASE_URL=postgresql+psycopg://cleanflow:cleanflow@localhost:5432/cleanflow

# 3. backend
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m app.seed
uvicorn app.main:app --reload
```

Open http://localhost:8000. The API docs are at http://localhost:8000/docs.

Run the tests (from `backend`):

```
python -m pytest -v
```

## Deployment

- App: Render (free web service), root directory `backend`, start command `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- Database: Neon (free PostgreSQL)
- `DATABASE_URL` is set as an environment variable on Render, it is not in the code.
