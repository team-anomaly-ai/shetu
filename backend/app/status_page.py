# FILE:        backend/app/status_page.py
# PURPOSE:     Branded public status, health and API reference pages for the lab deployment.
# OWNER:       Maruf (T1)
# DEPENDS ON:  app/db.py, app/ai/gateway.py
# USED BY:     app/main.py and app/routes/health.py
# STATUS:      REAL
# SECURITY:    Synthetic demo only. No credentials, provider calls or database details are exposed.
# AI NOTE:     Layout adapted from Shetu Congress apps/api/src/shetu_api/status_page.py.
#              The health endpoint defaults to JSON; AI configuration is not a provider availability check.

from datetime import datetime, timezone
from html import escape
import json
from pathlib import Path
import os
from time import monotonic

from fastapi import Depends, FastAPI
from fastapi.openapi.docs import get_redoc_html, get_swagger_ui_html, get_swagger_ui_oauth2_redirect_html
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session

from app.ai.gateway import MODE_ENV_VAR
from app.db import database_reachable, get_db


LOGO = """<svg width="44" height="44" viewBox="0 0 64 64" aria-hidden="true">
<rect width="64" height="64" rx="14" fill="#BF092F"/>
<g transform="translate(0 -4)">
<path d="M24 31.5V40M32 29V40M40 31.5V40" stroke="#E58C9D" stroke-width="2.6"/>
<path d="M13 40 Q32 10 51 40" fill="none" stroke="#fff" stroke-width="5.5" stroke-linecap="round"/>
<path d="M9 42.5H49" stroke="#F9DFE4" stroke-width="5" stroke-linecap="round"/>
<circle cx="52" cy="42.5" r="4.6" fill="#fff"/>
</g></svg>"""

FAVICON = "/favicon.svg"

CSS = """
:root{color-scheme:light;--paper:#f8f4ec;--ink:#262125;--muted:#6c6065;--line:#e5ddd1;
--red:#bf092f;--green:#1e7043;--green-bg:#e5f3e9;--amber:#805410;--amber-bg:#fff1d6}
*{box-sizing:border-box}
body{margin:0;background:var(--paper);color:var(--ink);font:15px/1.6 system-ui,-apple-system,"Segoe UI",sans-serif}
a{color:inherit;text-decoration:none}
a:focus-visible{outline:3px solid var(--red);outline-offset:4px}
header{border-bottom:1px solid var(--line);background:#fffaf5}
.bar,main,footer{max-width:960px;margin:auto;padding:0 28px}
.bar{display:flex;align-items:center;gap:12px;min-height:80px}
.brand{font-weight:750;font-size:18px;line-height:1.3}.brand small{display:block;font-size:12px;color:var(--muted);font-weight:500}
nav{margin-left:auto;display:flex;align-items:center;gap:18px;font-size:14px;font-weight:600}
nav a[aria-current]{color:var(--red)}nav a:hover{text-decoration:underline}
main{padding-top:42px;padding-bottom:44px}
.eyebrow{font-size:12px;letter-spacing:.11em;text-transform:uppercase;font-weight:700;color:var(--red)}
h1{font-size:clamp(30px,5vw,42px);line-height:1.12;letter-spacing:-.04em;margin:8px 0}
p{margin:0}.muted{color:var(--muted)}
.banner{margin:26px 0 20px;padding:18px 20px;display:flex;align-items:center;gap:14px;background:var(--green-bg);border:1px solid #bcdcc8;border-radius:12px;color:var(--green)}
.banner.bad{background:var(--amber-bg);border-color:#edcf90;color:var(--amber)}
.dot{width:10px;height:10px;flex:none;background:currentColor;border-radius:50%}
.banner strong{font-size:17px}.banner small{margin-left:auto;color:inherit}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.card{background:white;border:1px solid var(--line);border-radius:12px;overflow:hidden}
.card h2{font-size:15px;margin:0;padding:15px 18px;background:#f3eee6;border-bottom:1px solid var(--line)}
dl{margin:0}.row{display:flex;justify-content:space-between;align-items:center;gap:14px;padding:13px 18px;border-bottom:1px solid var(--line)}
.row:last-child{border-bottom:0}dt{color:var(--muted)}dd{margin:0;text-align:right;font-weight:650}
.pill{display:inline-block;border-radius:5px;padding:2px 8px;font-size:12px;background:var(--green-bg);color:var(--green)}
.pill.bad{background:var(--amber-bg);color:var(--amber)}
.explain{padding:12px 18px;font-size:12px;color:var(--muted);border-top:1px solid var(--line)}
h2.resources{font-size:19px;margin:30px 0 12px}
.links{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}
.links a{background:#fff;border:1px solid var(--line);padding:16px;border-radius:10px}
.links a:hover{border-color:var(--red)}.links strong{display:block}
.links span{font-size:12px;display:block;margin-top:3px;color:var(--muted)}
.links .primary{background:var(--red);color:#fff;border-color:var(--red)}.links .primary span{color:#fbe6ea}
pre{margin:0;padding:18px;font:13px/1.6 ui-monospace,Consolas,monospace;overflow:auto;background:#fff;white-space:pre-wrap}code{font-family:ui-monospace,Consolas,monospace;overflow-wrap:anywhere}.health-tip{margin-top:16px;color:var(--muted);font-size:13px}footer{border-top:1px solid var(--line);padding-top:18px;padding-bottom:24px;color:var(--muted);font-size:12px}
@media(max-width:620px){.bar,main,footer{padding-left:18px;padding-right:18px}.bar{flex-wrap:wrap;padding-top:14px;padding-bottom:14px;gap:10px}nav{width:100%;margin-left:0}.grid,.links{grid-template-columns:1fr}.banner{flex-wrap:wrap}.banner small{margin-left:24px}main{padding-top:28px}}
"""


def _ai_mode() -> str:
    """Show a safe configuration summary; never test a model or print a key."""
    mode = os.environ.get(MODE_ENV_VAR, "replay").strip().lower()
    if mode == "replay":
        return "Replay"
    if mode == "live":
        return "Groq configured" if os.environ.get("GROQ_API_KEY", "").strip() else "Live key missing"
    return "Invalid configuration"


def add_status_page(app: FastAPI) -> None:
    """Serve a browser status page using the same database check as /healthz."""
    started = monotonic()

    @app.get("/", include_in_schema=False, response_class=HTMLResponse)
    def status(db: Session = Depends(get_db)) -> HTMLResponse:
        healthy = database_reachable(db)
        state = "API and database operational" if healthy else "Database unavailable"
        variant = "" if healthy else " bad"
        elapsed = int(monotonic() - started)
        hours, minutes = divmod(elapsed // 60, 60)
        uptime = f"{hours}h {minutes}m" if hours else f"{minutes}m {elapsed % 60}s"
        checked = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        ai = escape(_ai_mode())
        body = f"""<div class="eyebrow">Service status · CSE 3422</div><h1>API status</h1>
<p class="muted">The backend behind Shetu, the role continuity project by Team Anomaly.</p>
<div class="banner{variant}"><span class="dot" aria-hidden="true"></span><strong>{state}</strong><small>Checked {checked}</small></div>
<div class="grid"><section class="card"><h2>Service health</h2><dl>
<div class="row"><dt>API</dt><dd><span class="pill">Responding</span></dd></div>
<div class="row"><dt>Database</dt><dd><span class="pill{variant}">{'Connected' if healthy else 'Unreachable'}</span></dd></div>
<div class="row"><dt>Process uptime</dt><dd>{uptime}</dd></div></dl>
<p class="explain">Snapshot at page load. Refresh to check again.</p></section>
<section class="card"><h2>Runtime</h2><dl>
<div class="row"><dt>API version</dt><dd>{escape(app.version)}</dd></div>
<div class="row"><dt>Interview AI</dt><dd>{ai}</dd></div>
<div class="row"><dt>Cover proposal</dt><dd>Replay</dd></div></dl>
<p class="explain">AI mode describes configuration only. This page does not call a model or verify provider availability.</p></section></div>
<h2 class="resources">Explore Shetu</h2><div class="links">
<a class="primary" href="https://shetu-lab.vercel.app"><strong>Open the app →</strong><span>Try the synthetic demo</span></a>
<a href="/docs"><strong>API reference →</strong><span>Interactive OpenAPI documentation</span></a>
<a href="https://github.com/team-anomaly-ai/shetu"><strong>Repository →</strong><span>Source code and project documentation</span></a>
</div>"""
        return HTMLResponse(_shell("Status", "status", body), status_code=200 if healthy else 503, headers={"Cache-Control": "no-store"})


def _shell(title: str, active: str, body: str) -> str:
    nav = "".join(
        f'<a href="{href}"{" aria-current=page" if key == active else ""}>{label}</a>'
        for key, href, label in (
            ("status", "/", "Status"),
            ("health", "/healthz", "Health"),
            ("docs", "/docs", "API reference"),
        )
    )
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)} · Shetu API</title><link rel="icon" type="image/svg+xml" href="{FAVICON}"><style>{CSS}</style></head>
<body><header><div class="bar">{LOGO}<div class="brand">Shetu API <span lang="bn">সেতু</span><small>Software Engineering Lab</small></div>
<nav aria-label="API navigation">{nav}</nav></div></header>
<main>{body}</main><footer>Team Anomaly · United International University · All demo data is synthetic.</footer></body></html>"""


def render_health(payload: dict[str, str]) -> str:
    """Render the exact same payload as the monitoring endpoint."""
    healthy = payload["status"] == "ok"
    variant = "" if healthy else " bad"
    state = "API and database operational" if healthy else "Database unavailable"
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    body = f"""<div class="eyebrow">Health check · CSE 3422</div><h1>Health</h1>
<p class="muted">Live database checks run on every request. Monitoring tools receive the same result as JSON.</p>
<div class="banner{variant}"><span class="dot" aria-hidden="true"></span><strong>{state}</strong><small>Checked {timestamp}</small></div>
<div class="grid"><section class="card"><h2>Service checks</h2><dl>
<div class="row"><dt>API</dt><dd><span class="pill">Responding</span></dd></div>
<div class="row"><dt>Database</dt><dd><span class="pill{variant}">{'Connected' if healthy else 'Unreachable'}</span></dd></div></dl>
<p class="explain">HTTP {200 if healthy else 503} · Snapshot at page load.</p></section>
<section class="card"><h2>JSON response</h2><pre>{escape(json.dumps(payload, indent=2))}</pre></section></div>
<p class="health-tip">For machine-readable output, send <code>Accept: application/json</code> to <code>/healthz</code>.</p>"""
    return _shell("Health", "health", body)

# Pin the browser bundle and verify it with SRI. The lab adds no Python or Node runtime dependency.
SCALAR_JS = "https://cdn.jsdelivr.net/npm/@scalar/api-reference@1.89.0"
SCALAR_INTEGRITY = "sha384-xe2T/vWpnA8/GyHv6E94/qAF/Ajwj9UzVI2Q5fRon0voFzu5RRIIc+3+XDsFp5zB"
DOCS_CSS = """
.light-mode {
  --scalar-color-accent:#BF092F; --scalar-background-1:#FFFFFF;
  --scalar-background-2:#F8F4EC; --scalar-background-3:#F1E9DC;
  --scalar-border-color:#E7DFD2; --scalar-color-1:#222023;
  --scalar-color-2:#4A4448; --scalar-color-3:#6F676A;
  --scalar-font:system-ui,-apple-system,"Segoe UI",sans-serif;
}
.light-mode .t-doc__sidebar {
  --scalar-sidebar-background-1:#FBF8F2;
  --scalar-sidebar-item-active-background:#F1E9DC;
  --scalar-sidebar-color-active:#BF092F;
}
"""


def add_reference_page(app: FastAPI) -> None:
    """Render the lab's OpenAPI document in Scalar; Swagger remains at /swagger."""
    logo_path = Path(__file__).parent / "assets" / "shetu-mark.svg"

    @app.get(FAVICON, include_in_schema=False)
    def favicon() -> FileResponse:
        return FileResponse(logo_path, media_type="image/svg+xml")

    @app.get("/favicon.ico", include_in_schema=False)
    def legacy_favicon() -> RedirectResponse:
        return RedirectResponse(FAVICON, status_code=307)

    @app.get("/swagger", include_in_schema=False)
    def swagger() -> HTMLResponse:
        return get_swagger_ui_html(
            openapi_url=app.openapi_url,
            title="Shetu API · Swagger UI",
            swagger_favicon_url=FAVICON,
            oauth2_redirect_url="/docs/oauth2-redirect",
        )

    @app.get("/docs/oauth2-redirect", include_in_schema=False)
    def swagger_redirect() -> HTMLResponse:
        response = get_swagger_ui_oauth2_redirect_html()
        page = response.body.decode("utf-8").replace("</head>", f'<link rel="icon" type="image/svg+xml" href="{FAVICON}"></head>')
        return HTMLResponse(page)

    @app.get("/redoc", include_in_schema=False)
    def redoc() -> HTMLResponse:
        return get_redoc_html(
            openapi_url=app.openapi_url,
            title="Shetu API · ReDoc",
            redoc_favicon_url=FAVICON,
        )

    @app.get("/docs", include_in_schema=False, response_class=HTMLResponse)
    def api_reference() -> HTMLResponse:
        config = json.dumps({
            "url": app.openapi_url,
            "forceDarkModeState": "light",
            "hideDarkModeToggle": True,
            "customCss": DOCS_CSS,
            "telemetry": False,
            "withDefaultFonts": False,
            "showDeveloperTools": "never",
            "agent": {"disabled": True},
        })
        return HTMLResponse(f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Shetu API reference</title><link rel="icon" type="image/svg+xml" href="{FAVICON}">
<style>body{{margin:0;background:#f8f4ec;color:#262125;font:14px/1.5 system-ui,sans-serif}}
.fallback{{padding:24px;text-align:center}}.fallback a{{color:#bf092f;margin:0 8px}}
.reference-nav{{display:flex;align-items:center;gap:16px;padding:12px 20px;background:#fffaf5;border-bottom:1px solid #e5ddd1;flex-wrap:wrap}}.reference-nav b{{margin-right:auto}}.reference-nav a{{color:#a10727;text-decoration:none}}.reference-nav a:hover{{text-decoration:underline}}
</style></head><body>
<div class="reference-nav"><b>Shetu API · Reference</b><a href="/">Status</a><a href="/healthz">Health</a><a href="/swagger">Swagger UI</a></div>
<div id="api-reference"><div class="fallback">Loading the API reference… <a href="/swagger">Open Swagger UI</a><a href="{escape(app.openapi_url or '/openapi.json')}">OpenAPI JSON</a></div></div>
<script src="{SCALAR_JS}" integrity="{SCALAR_INTEGRITY}" crossorigin="anonymous"></script>
<script>
if (window.Scalar) {{
  document.getElementById("api-reference").replaceChildren();
  Scalar.createApiReference("#api-reference", {{...{config}, servers: [{{url: window.location.origin, description: "Current API"}}]}});
}} else {{
  document.querySelector(".fallback").firstChild.textContent = "Scalar could not load. ";
}}
</script></body></html>""")
