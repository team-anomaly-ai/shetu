<p align="center">
  <img src="frontend/public/shetu-mark.svg" alt="Shetu crimson bridge" width="84">
</p>
<h1 align="center">Shetu (সেতু)</h1>
<p align="center"><b>Map the job. Hold the role. Guard the return.</b><br>
Role continuity through planned leave.</p>
<p align="center">
  <a href="https://github.com/team-anomaly-ai/shetu/actions/workflows/ci.yml"><img src="https://github.com/team-anomaly-ai/shetu/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <img src="https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white" alt="Python 3.11+">
  <img src="https://img.shields.io/badge/FastAPI-API-009688?logo=fastapi&logoColor=white" alt="FastAPI">
  <img src="https://img.shields.io/badge/React-19-087EA4?logo=react&logoColor=white" alt="React 19">
  <img src="https://img.shields.io/badge/TypeScript-strict-3178C6?logo=typescript&logoColor=white" alt="TypeScript">
  <img src="https://img.shields.io/badge/data-synthetic-D99A1E" alt="Synthetic data">
</p>
<p align="center">Team Anomaly · CSE 3422 Software Engineering Laboratory · United International University</p>
<p align="center">
  <a href="https://shetu-lab.vercel.app"><b>Live app</b></a> ·
  <a href="https://shetu-jgiv.onrender.com">API status</a> ·
  <a href="https://shetu-jgiv.onrender.com/docs">API reference</a> ·
  <a href="https://team-anomaly-ai.github.io/shetu/">Learning guide</a> ·
  <a href="docs/README.md">Documentation</a>
</p>

---

## Overview

Long leave can leave undocumented work without an owner, overload colleagues, and permanently change the returning employee's role. Shetu gives the employee, manager and HR a shared record of what must be covered, who agreed to cover it and what should return to the employee.

The design starts with maternity leave and supports planned leave in general. The system never asks why someone is away.

> **AI proposes, rules check, people decide.**

## Try the demo

| Service | Link | What to expect |
|---|---|---|
| Web app | [shetu-lab.vercel.app](https://shetu-lab.vercel.app) | Select a synthetic demo account on the sign-in screen |
| API status | [Render](https://shetu-jgiv.onrender.com) | Database health, API version, process uptime and AI configuration |
| API reference | [Scalar](https://shetu-jgiv.onrender.com/docs) · [Swagger fallback](https://shetu-jgiv.onrender.com/swagger) | Interactive OpenAPI operations |
| Health endpoint | [Health](https://shetu-jgiv.onrender.com/healthz) | Browser health view; JSON for scripts and monitoring |
| Learning guide | [GitHub Pages](https://team-anomaly-ai.github.io/shetu/) | Interactive project walkthrough |

Render may sleep when idle. Open the API status page and wait for it to respond before trying the web app. All demo records are synthetic.

**Suggested walkthrough**

1. Sign in as Nusrat Jahan (employee) and use the interview to build a Role Map.
2. Review and confirm the duties and their evidence.
3. Sign in as Shirin Akter (manager), propose cover and see the rule findings.
4. Approve a valid plan and read the audit trail.
5. Sign in as Farhana Islam (HR) to inspect the plan with read-only access.

Find demo credentials and the complete account list in [backend/README.md](backend/README.md).

## Screenshots

Captured on 19 December 2026 from the lab build against a fresh synthetic database.

**Sign in** — choose a demo role.

![Shetu lab sign-in page with the crimson bridge illustration and demo accounts](docs/images/sign-in.png)

| Manager's leave list | Role Map and stage bridge |
|---|---|
| ![Manager leave list showing two synthetic cases and status filters](docs/images/case-list.png) | ![Role Map with evidence-backed duties and four-stage bridge](docs/images/role-map.png) |

**API status** — a local snapshot of service health and runtime configuration.

![Branded Shetu API status page with database check and runtime information](docs/images/api-status.png)

| Browser health | Interactive API reference |
|---|---|
| ![Health page with database result and JSON payload](docs/images/api-health.png) | ![Scalar reference listing lab API operations](docs/images/api-reference.png) |

## How Shetu works

```mermaid
flowchart LR
    A["Map · role interview"] --> B["Cover · propose and approve"]
    B --> C["Hold · handle changes"]
    C --> D["Fit · return to work"]
```

| Stage | Purpose | Lab implementation |
|---|---|---|
| Map | Build an evidence-backed Role Map | Working interview, duty confirmation and hours |
| Cover | Give each confirmed duty a suitable cover assignment | Working replay proposal, rules and manager approval |
| Hold | Handle changes during leave | Planned |
| Fit | Protect the role across the return | Planned |

The manager and HR overview, People page, case list, audit log and signed-in permissions also work. See the [current project state](docs/PROJECT-STATE.md) and [team board](docs/TEAM-BOARD.md) for the latest progress and review status.

### AI and deterministic rules

| Responsibility | Implementation |
|---|---|
| Interview | Recorded replies by default, optional live Groq adapter through the AI gateway |
| Cover proposal | Recorded replies for synthetic scenarios |
| Evidence | R1 checks exact quotes. R2 requires confirmation of suggestions |
| Cover rules | R3 checks dates and coverage, R4 weekly capacity, R9 manager approval |
| Decisions | A person approves. The audit trail records actions |

Replay validates the application flow; model quality still needs separate evaluation.

## Architecture

```mermaid
flowchart LR
    UI["React + Vite"] -->|"HTTP /api"| API["FastAPI"]
    API --> RULES["Deterministic rules"]
    API --> GATEWAY["AI gateway"]
    GATEWAY --> REPLAY["Replay fixtures"]
    GATEWAY -->|"Interview only"| GROQ["Groq (optional)"]
    API --> DB["SQLAlchemy"]
    DB --> LOCAL["SQLite · local/test"]
    DB --> HOSTED["PostgreSQL · Neon"]
```

| Layer | Technology |
|---|---|
| Frontend | React 19, TypeScript, Vite, React Router |
| Backend | Python 3.11+, FastAPI, Pydantic, SQLAlchemy |
| Data | SQLite locally, PostgreSQL on Neon when hosted |
| Quality | pytest, Selenium, GitHub Actions |
| Hosting | Vercel (frontend), Render (API), Neon (database) |

## Getting started

Requirements: Python 3.11+, Node.js 22.22+ and Git.

Clone the repository and open two terminals.

**Terminal 1 — backend**

```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m app.seed
python -m uvicorn app.main:app --reload
```

**Terminal 2 — frontend**

```bash
cd frontend
npm ci
npm run dev
```

Open [http://localhost:5173](http://localhost:5173). The local API status is at [http://127.0.0.1:8000](http://127.0.0.1:8000).

To enable live AI, copy `backend/.env.example` to `backend/.env`, set `SHETU_AI_MODE=live` and supply your own Groq key. Replay is the default. Keep credentials out of Git and switch back to replay when you finish presenting.

## Testing

With the backend virtual environment active, run from the repository root.

```bash
python -m pytest -q
npm --prefix frontend run typecheck
npm --prefix frontend run build
```

For browser tests, install `e2e/requirements.txt` and run `python -m pytest e2e -q` with Chrome installed. See [e2e/README.md](e2e/README.md).

## Repository structure

```text
backend/      FastAPI, AI gateway, domain rules and pytest tests
frontend/     React screens and API client
e2e/          Selenium browser flows
eval/         Synthetic scenarios and expected answers
docs/         Project state, contracts, plans, deployment, worklogs
.github/      CI, ownership and pull request templates
AGENTS.md     Shared instructions for coding assistants
AI-USAGE.md   Course-required disclosure of AI assistance
```

## Documentation and contributing

| Start here | Purpose |
|---|---|
| [Documentation index](docs/README.md) | Find the right document by task |
| [Project state](docs/PROJECT-STATE.md) | Current functionality, milestone, gaps |
| [Team board](docs/TEAM-BOARD.md) | Owners, tasks, dependencies and handoffs |
| [API contract](docs/API-CONTRACT.md) | Shared routes and data shapes |
| [Code explanation](docs/CODE-EXPLANATION.md) | How modules work, in plain words |
| [Deployment](docs/DEPLOY.md) | Render, Vercel and Neon setup |
| [Contributing](CONTRIBUTING.md) | Team workflow and review checklist |
| [AGENTS.md](AGENTS.md) | Required briefing for AI coding assistants |

## Team

| Member | Area |
|---|---|
| Ahmad Maruf Hossain | Full stack, backend and deployment |
| Sadia Noman Tonni | Frontend and UI/UX |
| Mohammad Mahadi Hasan | AI gateway |
| Nazha Tarannum Roza | Rules and quality |

The lab build adapts ideas and visuals from [Shetu Congress](https://github.com/team-anomaly-ai/shetu-congress), whose team also included Rowshonur Rahman Rizvy. Its implementation and course milestones are maintained here. The Class 03 GitHub PR homework is in [its own repository](https://github.com/team-anomaly-ai/cse3422-lab03-homework).

## Data and disclosure

The demo uses synthetic people and records. Leave reasons, medical and family information are excluded. AI assistance is documented in [AI-USAGE.md](AI-USAGE.md), with worklog entries describing why changes were made and how they were tested.
