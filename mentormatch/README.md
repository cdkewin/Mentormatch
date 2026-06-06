# MentorMatch — MVP

The national mentorship platform for the Student Entrepreneurial Society (SAS).
This MVP matches **student entrepreneurs** with **volunteer mentors** and shows
the **insights dashboard** that the marketing plan calls the core differentiator.

It's a Python **FastAPI** API. There's no separate frontend — you interact with
it through the auto-generated, interactive docs page at `/docs`.

## What it does

- **Accounts & auth** — students and mentors register and log in (JWT tokens,
  bcrypt-hashed passwords).
- **Profiles** — students describe their field, idea stage and what help they
  need; mentors describe their expertise, industry, availability and capacity.
- **Matching** — a student gets a ranked list of suggested mentors (scored by
  field match + availability + spare capacity), requests one, and the mentor
  accepts or declines.
- **Dashboard** — totals, match rate, unmatched mentors, mentor utilisation and
  average mentor response time.

## Requirements

- Python 3.11+

## Setup & run

From inside this `mentormatch/` folder:

```bash
# 1. Create a virtual environment and install dependencies
python -m venv .venv
.venv\Scripts\activate          # Windows (PowerShell/cmd)
# source .venv/bin/activate     # macOS / Linux
pip install -r requirements.txt

# 2. (Optional) load sample data so the dashboard isn't empty
python -m app.seed              # add --reset to wipe and reseed

# 3. Start the server
uvicorn app.main:app --reload
```

Then open **http://localhost:8000/docs** in your browser.

## Try it in the browser (`/docs`)

1. **Register** or use a seeded account. All seeded accounts use the password
   `pw12345`. Example student: `dan@uni.ro`. Example mentor: `ana.pop@corp.ro`.
2. **Log in** via `POST /auth/login` and copy the `access_token` from the
   response.
3. Click the green **Authorize** button (top right), paste the token, and
   confirm. Now your requests are authenticated.
4. As a **student**: call `GET /students/me/suggestions` to see ranked mentors,
   then `POST /requests` with a `mentor_id` to request one.
5. As a **mentor**: call `GET /requests` to see incoming requests, then
   `POST /requests/{id}/accept` or `/decline`.
6. Anyone can call `GET /dashboard/stats` to see the live metrics.

## API overview

| Method | Path | Who | Purpose |
|--------|------|-----|---------|
| POST | `/auth/register` | anyone | create a student or mentor account |
| POST | `/auth/login` | anyone | get a JWT access token |
| GET | `/me` | logged in | your account + profile |
| PUT | `/me` | logged in | update your profile |
| GET | `/mentors/{id}` | anyone | a mentor's public profile |
| GET | `/students/me/suggestions` | student | ranked mentor suggestions |
| POST | `/requests` | student | request a mentor |
| GET | `/requests` | logged in | your sent (student) or received (mentor) requests |
| POST | `/requests/{id}/accept` | mentor | accept a request addressed to you |
| POST | `/requests/{id}/decline` | mentor | decline a request addressed to you |
| GET | `/dashboard/stats` | anyone | platform insights |

## How matching is scored

For a student, each eligible mentor gets a score:

- **Field/expertise match** — exact match is worth the most; otherwise partial
  word overlap counts.
- **Availability** — more available hours scores higher (capped).
- **Spare capacity** — mentors with more free student slots rank higher.

Mentors who are at capacity or have no availability are not suggested, and
mentors the student already has an active request with are hidden.

## Running the tests

```bash
pytest
```

The suite (40 tests) covers auth, profiles, matching/requests and the dashboard,
using an isolated in-memory database.

## Project layout

```
app/
  main.py        # app + router wiring
  config.py      # settings (secret key, token expiry, db url)
  database.py    # SQLAlchemy engine/session
  models.py      # tables: User, StudentProfile, MentorProfile, MatchRequest
  schemas.py     # Pydantic request/response models
  security.py    # password hashing + JWT
  deps.py        # auth dependency + role guards
  matching.py    # scoring logic
  routers/       # auth, profiles, requests, dashboard
  seed.py        # sample data
tests/           # pytest suite
```

## Notes / not in this MVP

- In-app messaging and session scheduling (planned next).
- A dedicated web/mobile frontend — the MVP uses the `/docs` UI.
- For real deployment, set `MENTORMATCH_SECRET_KEY` to a strong secret via an
  environment variable (the default is for local development only).
```
