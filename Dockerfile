# One image for a hosted demo: builds the React app, then serves it and the API from one FastAPI process.
# Used by render.yaml. Local development does not use this (see README: Vite on 5173 plus uvicorn on 8000).

FROM node:22-slim AS web
WORKDIR /web
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM python:3.12-slim
WORKDIR /app/backend
COPY backend/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY backend/ ./
COPY --from=web /web/dist /app/frontend_dist
ENV SHETU_FRONTEND_DIR=/app/frontend_dist
# The database is a SQLite file inside the container. It is recreated and seeded with the synthetic demo data on
# every start, so a redeploy resets the demo.
CMD ["sh", "-c", "python -m app.seed && uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000} --proxy-headers --forwarded-allow-ips='*'"]
