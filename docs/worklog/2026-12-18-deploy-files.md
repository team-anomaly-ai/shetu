# 2026-12-18: files for a hosted demo

**Who:** Maruf, with an AI assistant.

`backend/app/static_site.py` lets the API serve the built React app (set `SHETU_FRONTEND_DIR`); `create_app` mounts it last, so `/api` and `/healthz` are unchanged and unknown `/api` paths still answer JSON 404. A `Dockerfile` (node build stage, python run stage), `render.yaml` and `.dockerignore` at the root describe one Render web service. `docs/DEPLOY.md` is the how-to. 5 new tests. Tried locally with the real build: the page, a React Router path, `/healthz` and a login all answered 200. **Not tried:** the Docker image build (no Docker on this machine) and Render itself.
