# The API for the hosted demo (Render). The React app is hosted separately on Vercel, which forwards /api here;
# this server shows a status page at its root. To serve the app from here too, build frontend/ and set
# SHETU_FRONTEND_DIR (see docs/DEPLOY.md). Local development does not use this image.

FROM python:3.12-slim
WORKDIR /app/backend
COPY backend/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY backend/ ./
# With SHETU_DATABASE_URL set (Neon) the data is kept; without it the data is a SQLite file inside the container.
# Every start adds any missing synthetic demo data first.
CMD ["sh", "-c", "python -m app.seed && uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000} --proxy-headers --forwarded-allow-ips='*'"]
