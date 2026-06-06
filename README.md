# MentorMatch — How to Use

This is an MVP of **MentorMatch**, the mentorship platform from your Marketing
Plan: it connects **student entrepreneurs** with **volunteer mentors** and shows
an **insights dashboard**.

It's a Python app. You don't write any code to use it — you click through a web
page that the app generates for you.

---

## 1. One-time setup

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

---

## 2. Load sample data (recommended)

So the dashboard isn't empty, load some example students and mentors:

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

```powershell
uvicorn app.main:app --reload
```

You'll see a line like `Uvicorn running on http://127.0.0.1:8000`.
Open this address in your browser:

### 👉 http://localhost:8000/docs

That page lists every action the app can do, and you can run each one right
there. To stop the app later, go back to PowerShell and press `Ctrl + C`.

---

## 4. Using it in the browser (step by step)

The `/docs` page shows a list of endpoints. Click one to open it, click
**"Try it out"**, fill in the boxes, then click **"Execute"** to run it.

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

---

## 5. Make your own account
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

---

## Checking that it works (tests)

To run the automated test suite (40 tests):

```powershell
cd "C:\Users\danie\Desktop\MVP_MK\mentormatch"
.venv\Scripts\Activate.ps1
pytest
```

---

## Where things live
- **`mentormatch/`** — the app. See `mentormatch/README.md` for the technical details.
- **`mentormatch/app/`** — the source code (`matching.py` is the mentor-scoring logic).
- **`mentormatch/tests/`** — the automated tests.
- **`docs/superpowers/specs/`** — the design document this was built from.

## Good to know
- The data is stored in a local file `mentormatch/mentormatch.db`. Deleting it
  resets everything; `python -m app.seed --reset` reloads the samples.
- This is a local development build. Before putting it online, set a strong
  secret key via the `MENTORMATCH_SECRET_KEY` environment variable.
