# FILE:        backend/app/status_page.py
# PURPOSE:     A small page at the API's root address, so opening the API in a browser says what it is instead of
#              answering "Not Found". Used when the API runs on its own (Render); the app itself is on Vercel.
# OWNER:       Maruf (board row T1)
# DEPENDS ON:  FastAPI only. No database, no login.
# USED BY:     backend/app/main.py (create_app), only when SHETU_FRONTEND_DIR is not set
# STATUS:      REAL
# DATA:        No data. It shows no user information.

from fastapi import FastAPI
from fastapi.responses import HTMLResponse

PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Status - Shetu API</title>
<style>
  body{margin:0;min-height:100vh;display:grid;place-items:center;background:#f7f2ea;color:#241a1a;
       font:16px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif}
  main{max-width:34rem;padding:2rem}
  h1{margin:0 0 .25rem;font-size:1.6rem}
  p{margin:.4rem 0;color:#5b4d4d}
  .ok{display:inline-block;margin:.9rem 0;padding:.2rem .7rem;border-radius:999px;background:#e3f1e6;color:#1f6b36;
      font-size:.85rem;font-weight:600}
  a{color:#bf092f}
  ul{padding-left:1.1rem;color:#5b4d4d}
</style></head>
<body><main>
  <h1>Shetu API</h1>
  <span class="ok">Running</span>
  <p>This address is the server behind Shetu, which keeps a job intact through a long leave. It has no screens of its own.</p>
  <ul>
    <li><a href="/healthz">Health check</a> (is the server up, and can it reach the database)</li>
    <li><a href="/docs">API reference</a></li>
  </ul>
  <p>All data is synthetic. Software Engineering Lab, CSE 3422, Team Anomaly.</p>
</main></body></html>
"""


def add_status_page(app: FastAPI) -> None:
    """Answer GET / with a short status page."""

    @app.get("/", include_in_schema=False, response_class=HTMLResponse)
    def status() -> str:
        return PAGE
