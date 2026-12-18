# 2026-12-18: Neon and Vercel

**Who:** Maruf, with an AI assistant.

The hosted demo now follows Shetu Congress: API on Render, app on Vercel, database on Neon (decision 36). `backend/app/db.py` turns a `postgresql://` address into `postgresql+psycopg://`, turns on connection pre-ping and disables prepared statements (Neon's pooled address does not allow them); SQLite is unchanged, so local runs and tests are as before. `psycopg[binary]` is added to `backend/requirements.txt` and is used only for Postgres. `frontend/vercel.json` forwards `/api` to the Render service and sends every other path to `index.html`. `docs/DEPLOY.md` is the how-to. 4 new tests for the address handling. **Not tried:** a real Neon database, Vercel, or the Docker image.
