# FILE:        backend/app/static_site.py
# PURPOSE:     Lets the API also serve the built React app, so a hosted demo is ONE address: the browser loads
#              the page and calls /api on the same origin (no CORS, the session cookie just works).
# OWNER:       Maruf (board row T1)
# DEPENDS ON:  Starlette (comes with FastAPI). The built frontend folder (frontend/dist), set by SHETU_FRONTEND_DIR.
# USED BY:     backend/app/main.py (create_app); the Dockerfile; backend/tests/test_static_site.py
# STATUS:      REAL
# SECURITY:    A request path is resolved inside the frontend folder only; anything that would leave it is
#              answered with the app's index page, never with another file. Paths under /api are never served
#              from here, so an unknown API route still answers a JSON 404.
# AI NOTE:     Used only when SHETU_FRONTEND_DIR is set. Local development still uses Vite on port 5173.

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse, JSONResponse


def mount_frontend(app: FastAPI, dist_dir: Path) -> bool:
    """Serve the built frontend from `dist_dir`. Returns False (and does nothing) if its index.html is missing.

    Register it AFTER the API routers. A file that exists (an asset) is served as is; any other non-API GET path
    gets index.html, so React Router can handle addresses like /cases/case-1 on a refresh.
    """
    root = dist_dir.resolve()
    index = root / "index.html"
    if not index.is_file():
        return False

    @app.get("/{path:path}", include_in_schema=False)
    def frontend(path: str):
        if path == "api" or path.startswith("api/"):
            return JSONResponse({"code": "not_found", "detail": "No such API route."}, status_code=404)
        candidate = (root / path).resolve()
        if path and candidate.is_file() and root in candidate.parents:
            return FileResponse(candidate)
        return FileResponse(index)

    return True
