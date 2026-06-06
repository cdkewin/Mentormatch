# MentorMatch — How to Use

This is an MVP of **MentorMatch**, the mentorship platform from the Marketing
Plan: it connects **student entrepreneurs** with **volunteer mentors** and shows
an **insights dashboard**.

It has two parts:

- **Backend** — a Python **FastAPI** API (`mentormatch/`).
- **Frontend** — a React (Vite + Tailwind) web app in the brand's teal & navy
  style (`frontend/`).

You can use the app two ways: through the polished **frontend** at
`http://localhost:5173`, or through the backend's auto-generated **`/docs`**
page at `http://localhost:8000/docs`. The frontend needs the backend running.

---

## 1. One-time setup

### Backend

Open **PowerShell**, then copy-paste these commands one block at a time.

```powershell
# Go into the app folder
cd "C:\Users\danie\Desktop\MVP_MK\mentormatch"

# Create an isolated Python environment (only needed once)
python -m venv .venv

# Turn the environment on
.venv\Scripts\Activate.ps1

# Install the libraries the app needs (only needed once)
pip install -r requirements.txt
```

> If `Activate.ps1` is blocked, run this once, then try again:
> `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

Requirements: **Python 3.11+**.

### Frontend

In a **second** PowerShell window:

```powershell
cd "C:\Users\danie\Desktop\MVP_MK\frontend"

# Install the libraries (only needed once)
npm install
```

Requirements: **Node.js 20.19+ or 22.12+** (check with `node --version`).

---

## 2. Load sample data (recommended)

So the dashboard isn't empty, load some example students and mentors. In the
**backend** PowerShell (with the environment turned on):

```powershell
python -m app.seed
```

This creates 7 students and 5 mentors. **Every sample account uses the password
`pw12345`.** Examples:
- Student: `dan@uni.ro`
- Mentor: `ana.pop@corp.ro`

(Run `python -m app.seed --reset` later if you want to wipe and start fresh.)

---

## 3. Start the app

You need **both** parts running, each in its own PowerShell window.

**Terminal 1 — backend:**
```powershell
cd "C:\Users\danie\Desktop\MVP_MK\mentormatch"
.venv\Scripts\Activate.ps1
uvicorn app.main:app --reload
```
You'll see a line like `Uvicorn running on http://127.0.0.1:8000`.

**Terminal 2 — frontend:**
```powershell
cd "C:\Users\danie\Desktop\MVP_MK\frontend"
npm run dev
```
Vite prints a URL — open it in your browser:

### 👉 http://localhost:5173

To stop either part later, go back to its PowerShell window and press `Ctrl + C`.

---

## 4. Using the frontend

- The **landing page** shows the slogan and live network stats.
- Click **Log in** and sign in with a sample account (password `pw12345`):
  - Student: `dan@uni.ro` → see ranked mentor suggestions, request a mentor.
  - Mentor: `ana.pop@corp.ro` → see incoming requests, accept/decline.
- **Dashboard** (top nav) is public and shows the insights metrics.
- Or click **Sign up** to create your own student or mentor account.

### How the frontend connects to the backend
- The API base URL defaults to `http://localhost:8000`. To point elsewhere,
  create a `frontend/.env` file with `VITE_API_URL=http://your-host:port`.
- The backend allows the dev origin `http://localhost:5173` via CORS
  (configured in `mentormatch/app/main.py`).
- On login, the JWT is stored in `localStorage` and sent on every request.

---

## 5. Using the API directly (`/docs`)

If you'd rather skip the UI, open **http://localhost:8000/docs**. That page
lists every action the app can do, and you can run each one right there. Click
an endpoint to open it, click **"Try it out"**, fill in the boxes, then click
**"Execute"**.

### A) Log in
1. Open **`POST /auth/login`** → **Try it out**.
2. Enter an email and password, e.g.:
   ```json
   { "email": "dan@uni.ro", "password": "pw12345" }
   ```
3. Click **Execute**. Copy the long `access_token` value from the response.
4. Click the green **Authorize** button at the top-right of the page, paste the
   token, and click **Authorize**. You are now "logged in" for every action.

### B) As a student — find and request a mentor
1. **`GET /students/me/suggestions`** → see mentors ranked by how well they fit.
2. Pick a mentor's `mentor_id` from the list.
3. **`POST /requests`** → enter `{ "mentor_id": <that id> }` to ask for them.

### C) As a mentor — accept a student
1. Log in as a mentor instead (e.g. `ana.pop@corp.ro` / `pw12345`) and
   re-Authorize with the new token.
2. **`GET /requests`** → see students who requested you.
3. **`POST /requests/{request_id}/accept`** (or `/decline`) to respond.

### D) See the dashboard (the key feature)
- **`GET /dashboard/stats`** → totals, match rate, unmatched mentors, mentor
  utilisation, and average mentor response time. No login needed.

### Make your own account
Use **`POST /auth/register`**. Pick a `role` of `"student"` or `"mentor"`:

Student example:
```json
{ "email": "me@uni.ro", "password": "pw12345", "name": "Me",
  "role": "student", "field": "Engineering", "idea_stage": "prototype",
  "help_needed": "funding" }
```
Mentor example:
```json
{ "email": "me@corp.ro", "password": "pw12345", "name": "Me",
  "role": "mentor", "expertise": "Engineering", "industry": "SaaS",
  "availability_hours": 5, "capacity": 3 }
```

### API overview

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

---

## 6. How matching is scored

For a student, each eligible mentor gets a score:

- **Field/expertise match** — exact match is worth the most; otherwise partial
  word overlap counts.
- **Availability** — more available hours scores higher (capped).
- **Spare capacity** — mentors with more free student slots rank higher.

Mentors who are at capacity or have no availability are not suggested, and
mentors the student already has an active request with are hidden.

---

## 7. Checking that it works (tests)

To run the automated backend test suite (40 tests):

```powershell
cd "C:\Users\danie\Desktop\MVP_MK\mentormatch"
.venv\Scripts\Activate.ps1
pytest
```

The suite covers auth, profiles, matching/requests and the dashboard, using an
isolated in-memory database.

To lint the frontend:

```powershell
cd "C:\Users\danie\Desktop\MVP_MK\frontend"
npm run lint
```

---

## Building the frontend for production

```powershell
cd "C:\Users\danie\Desktop\MVP_MK\frontend"
npm run build      # outputs to dist/
npm run preview    # serve the built files locally
```

---

## Where things live

```
mentormatch/         # the backend (FastAPI)
  app/
    main.py          # app + router wiring (and CORS for the frontend)
    config.py        # settings (secret key, token expiry, db url)
    database.py      # SQLAlchemy engine/session
    models.py        # tables: User, StudentProfile, MentorProfile, MatchRequest
    schemas.py       # Pydantic request/response models
    security.py      # password hashing + JWT
    deps.py          # auth dependency + role guards
    matching.py      # mentor-scoring logic
    routers/         # auth, profiles, requests, dashboard
    seed.py          # sample data
  tests/             # pytest suite

frontend/            # the React (Vite + Tailwind) web app
  src/
    api.js           # fetch wrapper + all API calls
    auth.jsx         # auth context (current user, login/logout)
    App.jsx          # routes + role-protected routes
    main.jsx         # app bootstrap (router + auth provider)
    index.css        # Tailwind + brand theme (teal & navy)
    components/      # Navbar, Logo, ui primitives, StatCard, MentorCard
    pages/           # Landing, Login, StudentHome, MentorHome, Dashboard

docs/superpowers/specs/   # the design document this was built from
```

---

## Troubleshooting

- **`Cannot find module './rolldown-binding.win32-x64-msvc.node'`** after a
  fresh `npm install`: a known npm bug with optional native packages. Fix with:
  ```powershell
  npm install @rolldown/binding-win32-x64-msvc
  ```
- **"Can't reach the server"** in the UI: make sure the backend is running on
  port 8000 in its own terminal.

---

## Good to know

- The data is stored in a local file `mentormatch/mentormatch.db`. Deleting it
  resets everything; `python -m app.seed --reset` reloads the samples.
- **Not in this MVP:** in-app messaging and session scheduling (planned next).
- This is a local development build. Before putting it online, set a strong
  secret key via the `MENTORMATCH_SECRET_KEY` environment variable (the default
  is for local development only).
```