# 2026-12-18: The API shows a status page

**Who:** Maruf, with an AI assistant.

The Render address showed the whole app, because the Docker image bundled the built frontend. Now the app lives only on Vercel (as in Shetu Congress) and the Render address shows a short status page with links to the health check and the API reference. `backend/app/status_page.py` adds it when `SHETU_FRONTEND_DIR` is not set; the old behaviour stays available by setting that variable. The `Dockerfile` no longer builds the frontend, so the Render build is shorter. 1 new test. **Not tried:** the Docker build (no Docker on this machine); Render rebuilds on merge.
