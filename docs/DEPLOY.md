# Hosting the demo: Render (API), Vercel (app), Neon (database)

The same three services as Shetu Congress. Everything is synthetic data. Keys and connection strings go only into each service's settings, never into git or a chat.

| Part | Service | Why |
|---|---|---|
| Database | Neon (PostgreSQL) | keeps the demo data when the API sleeps or redeploys |
| API | Render (Docker, free) | runs FastAPI from the `Dockerfile` at the repository root; its root address shows a status page, not the app |
| App | Vercel | serves the React app and forwards `/api` to Render, so the browser sees one address |

## 1. Database: Neon

1. At neon.tech sign in, create a project `shetu-lab`, region Singapore.
2. Open **Connect**, keep the **pooled** connection on, choose **Show password**, copy the full connection string (starts with `postgresql://`).

## 2. API: Render

In the `shetu` web service, open **Environment** and set:

| Name | Value |
|---|---|
| `SHETU_DATABASE_URL` | the Neon connection string |
| `SHETU_SECRET_KEY` | any long random text (Render can generate it) |
| `SHETU_AI_MODE` | `replay`, or `live` to use Groq |
| `GROQ_API_KEY` | your own Groq key (only for `live`) |

Save. Render restarts. A healthy start creates the tables and the demo data in Neon. Check the branded status page at the service root, and `https://<your-service>.onrender.com/healthz` for browser health or JSON monitoring (send Accept: application/json). Scalar is available at /docs and Swagger UI at /swagger. The status page checks the database and reports configured AI mode without making a model call.

## 3. App: Vercel

1. At vercel.com choose **Add New, Project** and import `team-anomaly-ai/shetu`.
2. **Root Directory:** `frontend`. Framework: Vite (it detects it). Build command `npm run build`, output `dist`.
3. Deploy. `frontend/vercel.json` forwards `/api` to the Render address written in it. If your Render address is different, change `destination` in that file.

## Know before you show it

- Render's free instance sleeps after about 15 minutes without visits and takes up to a minute to wake. Open the app a few minutes early.
- Anyone with the link can sign in with the demo accounts (password `shetu-demo`). Never put real data in it.
- With `live`, strangers can spend your free Groq quota. Keep `replay` unless you are presenting.
- If the database is unreachable, check the root status page and Render logs. Share sanitized diagnostics with Maruf.

## Serving the app from the API too (optional)

The API can also serve the built React app from one address: run `npm run build` in `frontend/`, and set `SHETU_FRONTEND_DIR` to the `dist` folder. The hosted demo does not do this; the app is on Vercel.
