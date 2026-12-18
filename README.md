# Shetu (সেতু)

An AI system that keeps a job intact through a long leave. Software Engineering Lab project (CSE 3422, Section E), United International University.

**Team Anomaly:** Sadia Noman Tonni · Nazha Tarannum Roza · Ahmad Maruf Hossain · Mohammad Mahadi Hasan

## What it does

When an employee goes on a long leave, nobody holds a full picture of her job. Shetu manages the whole leave in three stages:

| Stage | What happens |
|---|---|
| **MAP** (before leave) | An AI interview in Bangla, English or Banglish builds a map of her real duties, each with evidence, finds duties she forgot, and plans who takes each one |
| **HOLD** (during leave) | Colleagues hold her duties. When something changes, the manager says so in plain words and the AI proposes a new plan |
| **FIT** (return) | She states the arrangement she needs. Rules find clashes; the AI proposes fixes |

AI proposes, rules check, people decide.

## Try it

| | Address |
|---|---|
| **The app (live)** | https://shetu-lab.vercel.app |
| The API (Render) | https://shetu-jgiv.onrender.com (health check: `/healthz`) |
| Learning guide | https://team-anomaly-ai.github.io/shetu/ |

Sign in with a demo account (all data is synthetic; the demo password is in [backend/README.md](backend/README.md)). Nusrat Jahan is the employee going on leave and Shirin Akter is her manager. The interview uses a live AI model when the server is set to live mode and a recorded reply otherwise; the page says which.

The API is on Render's free plan and sleeps after about 15 minutes, so the first request after a pause takes around 30 seconds. How the hosting is set up (Vercel, Render, Neon): [docs/DEPLOY.md](docs/DEPLOY.md).

## Status

**Proposal presented on 15 November 2026.** The project is now at about the halfway mark: a working backend and frontend, hosted online. The MAP interview (live AI), the Cover plan with its rules, and the audit trail work; HOLD and FIT are not built yet. What is done and what is next: [the current state](docs/PROJECT-STATE.md).

## Start here

| If you want to... | Read |
|---|---|
| Understand the whole project quickly | [docs/planning/00-Overview.md](docs/planning/00-Overview.md) |
| See the proposal slides | [docs/planning/05-Shetu-Proposal-Deck.pdf](docs/planning/05-Shetu-Proposal-Deck.pdf) |
| Learn the whole project, interactively (best first step for everyone) | Open https://team-anomaly-ai.github.io/shetu/ (or [docs/learn/index.html](docs/learn/index.html) after pulling) |
| Know what is done and what is next | [docs/PROJECT-STATE.md](docs/PROJECT-STATE.md) |
| Run it on your own machine | [Run it locally](#run-it-locally) |
| Put it online (Vercel, Render, Neon) | [docs/DEPLOY.md](docs/DEPLOY.md) |
| Write code with an AI assistant | [AGENTS.md](AGENTS.md) first, always |
| Know why something was decided | [docs/DECISIONS.md](docs/DECISIONS.md) |

## Repository layout

```
AGENTS.md            Briefing and rules for AI assistants (CLAUDE.md points here)
AI-USAGE.md          Where AI tools were used (course requirement)
docs/
  PROJECT-STATE.md   What works, who is doing what, what is next. Updated in every pull request
  DEPLOY.md          Hosting: Neon (database), Render (API), Vercel (app)
  UPDATE-1-PLAN.md   First checkpoint scope, proposed owners, schedule and handoff
  DECISIONS.md       Settled decisions and their reasons
  worklog/           One short note per pull request
  learn/             Interactive learning guide: open index.html in a browser
  planning/          The full plan: overview, investigation report, pitch pack, slides, Excel draft
    reference/       Course documents, competition materials, logos, old prototype code
.github/             Pull request template
backend/             FastAPI app, rules and the AI gateway, with tests
frontend/            React app (Vite, TypeScript)
e2e/                 Selenium browser tests (need Chrome; not in CI)
eval/                Synthetic cases with answer keys
Dockerfile           Builds the API and the app for Render
render.yaml          Render service settings
```

## Tech stack

Python and FastAPI (backend), React and TypeScript (frontend), pytest and Selenium. SQLite on your machine and in tests, Postgres on Neon when hosted. The AI model is reached through our own gateway: recorded replies by default, Groq when `SHETU_AI_MODE=live`, so the provider can be changed.

## Run it locally

Windows, from the repository root: double-click `start-shetu.bat` if you have it, or by hand:

```
cd backend
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m app.seed
.venv\Scripts\python -m uvicorn app.main:app --reload
```

and in a second terminal `cd frontend`, `npm install`, `npm run dev`, then open http://localhost:5173. Tests: from the repository root, `backend/.venv/Scripts/python -m pytest -q`. For the live AI, copy `backend/.env.example` to `backend/.env` and put your own key in it; never commit that file. Details: [backend/README.md](backend/README.md) and [frontend/README.md](frontend/README.md).

## How we work

1. Pull `main` before you start.
2. If you use an AI assistant, have it read [AGENTS.md](AGENTS.md) and [docs/PROJECT-STATE.md](docs/PROJECT-STATE.md) first.
3. One Issue, one branch, one pull request, reviewed by a teammate. Nobody pushes straight to `main`.
4. Every pull request adds a worklog note and updates the project state. See [docs/worklog/README.md](docs/worklog/README.md).
5. Commit from your own GitHub account, and be able to explain your own code.

## Data

All data in this repository is synthetic. No real employee information is used.
