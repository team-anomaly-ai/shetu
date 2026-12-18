# Hosting the demo (Render)

One web service serves both the React app and the API, so there is one address and no CORS. Everything here is synthetic data.

## Deploy

1. Sign in at render.com (GitHub works).
2. **New, Blueprint** (or **New, Web Service**), then paste the public repository URL `https://github.com/tonni19/shetu` and connect it. Render reads `render.yaml` and the `Dockerfile`.
3. When it asks for `GROQ_API_KEY`, leave it empty for a replay-only demo, or paste your own key to use live AI (then set `SHETU_AI_MODE` to `live` in the service's Environment tab).
4. Deploy. Wait for "Live". Open the address, sign in with a demo account (password `shetu-demo`, listed in `backend/README.md`).

## Know before you show it

- The free instance sleeps after about 15 minutes without visits and takes up to a minute to wake. Open the address a few minutes before you present.
- The database is a SQLite file inside the container. It is recreated and re-seeded on every start, so changes made in the demo disappear when the service restarts or redeploys.
- Anyone with the link can sign in with the demo accounts. Do not put real data in it. With live AI on, strangers can spend your free Groq quota, so keep it on replay unless you are presenting.
- Keys go only into Render's Environment tab. Never commit them.
