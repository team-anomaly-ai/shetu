# FILE:        backend/app/routes/health.py
# PURPOSE:     GET /healthz checks the API and database. Browsers get a page; scripts get JSON.
# OWNER:       Maruf (board row T1)
# DEPENDS ON:  app/db.py, app/status_page.py
# USED BY:     people, Render monitors and scripts; no login needed
# STATUS:      REAL
# CONTRACT:    docs/API-CONTRACT.md section 2, "Health"; JSON shape and HTTP status stay unchanged.

from typing import Literal

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse, JSONResponse, Response
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.db import database_reachable, get_db
from app.status_page import render_health

router = APIRouter(tags=["health"])


class HealthPayload(BaseModel):
    status: Literal["ok", "degraded"]
    database: Literal["ok", "unreachable"]


def wants_html(accept: str) -> bool:
    """Only an explicit preference for HTML selects the browser presentation."""
    priorities = {}
    for entry in accept.lower().split(","):
        media, *parameters = entry.strip().split(";")
        quality = 1.0
        for parameter in parameters:
            key, _, value = parameter.strip().partition("=")
            if key == "q":
                try:
                    quality = float(value)
                except ValueError:
                    quality = 0.0
        media = media.strip()
        if 0 <= quality <= 1:
            priorities[media] = max(quality, priorities.get(media, 0.0))
    html = priorities.get("text/html", 0.0)
    return html > 0 and html > priorities.get("application/json", 0.0)


@router.get(
    "/healthz",
    response_model=HealthPayload,
    responses={
        200: {"content": {"text/html": {}}},
        503: {"model": HealthPayload, "description": "Database unreachable", "content": {"text/html": {}}},
    },
)
def healthz(request: Request, db: Session = Depends(get_db)) -> Response:
    """Return live health. Default to JSON; explicitly HTML-preferring browsers get a page."""
    healthy = database_reachable(db)
    payload = {"status": "ok", "database": "ok"} if healthy else {"status": "degraded", "database": "unreachable"}
    status_code = 200 if healthy else 503
    headers = {"Cache-Control": "no-store", "Vary": "Accept"}
    if wants_html(request.headers.get("accept", "")):
        return HTMLResponse(render_health(payload), status_code=status_code, headers=headers)
    return JSONResponse(payload, status_code=status_code, headers=headers)
