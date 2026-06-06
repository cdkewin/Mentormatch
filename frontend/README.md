# MentorMatch — Frontend

A React (Vite + Tailwind) interface for the MentorMatch API, in the brand's
teal & navy style. It covers the full flow: landing page, login/register,
student matching, mentor request handling, and the insights dashboard.

## Prerequisites

- **Node.js 20.19+ or 22.12+** (check with `node --version`)
- The **backend running** on port 8000 (see `../mentormatch/README.md`)

## Run it (two terminals)

**Terminal 1 — backend:**
```bash
cd ../mentormatch
.venv\Scripts\activate
python -m app.seed        # sample data (once)
uvicorn app.main:app --reload
```

**Terminal 2 — frontend:**
```bash
cd frontend
npm install
npm run dev
```

Then open the URL Vite prints — **http://localhost:5173**.

## Try it

- The **landing page** shows the slogan and live network stats.
- Click **Log in** and sign in with a sample account (password `pw12345`):
  - Student: `dan@uni.ro` → see ranked mentor suggestions, request a mentor.
  - Mentor: `ana.pop@corp.ro` → see incoming requests, accept/decline.
- **Dashboard** (top nav) is public and shows the insights metrics.
- Or click **Sign up** to create your own student or mentor account.

## How it connects to the backend

- The API base URL defaults to `http://localhost:8000`. To point elsewhere,
  create a `.env` file with `VITE_API_URL=http://your-host:port`.
- The backend allows the dev origin `http://localhost:5173` via CORS
  (configured in `../mentormatch/app/main.py`).
- On login, the JWT is stored in `localStorage` and sent on every request.

## Project layout

```
src/
  api.js              # fetch wrapper + all API calls
  auth.jsx            # auth context (current user, login/logout)
  App.jsx             # routes + role-protected routes
  main.jsx            # app bootstrap (router + auth provider)
  index.css           # Tailwind + brand theme (teal & navy)
  components/         # Navbar, Logo, ui primitives, StatCard, MentorCard
  pages/              # Landing, Login, StudentHome, MentorHome, Dashboard
```

## Build for production

```bash
npm run build      # outputs to dist/
npm run preview    # serve the built files locally
```

## Troubleshooting

- **`Cannot find module './rolldown-binding.win32-x64-msvc.node'`** after a
  fresh `npm install`: a known npm bug with optional native packages. Fix with:
  ```bash
  npm install @rolldown/binding-win32-x64-msvc
  ```
- **"Can't reach the server"** in the UI: make sure the backend is running on
  port 8000 in the other terminal.
```
