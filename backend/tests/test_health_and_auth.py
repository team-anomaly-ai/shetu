# FILE:        backend/tests/test_health_and_auth.py
# PURPOSE:     Proves the health check, signing in and out, and the error format work.
# OWNER:       Maruf (board row T1)
# DEPENDS ON:  tests/conftest.py (client, login)
# STATUS:      REAL

from app.models import User
from app.security import hash_password, verify_password
from tests.conftest import login


def test_health_reports_database_ok(client):
    r = client.get("/healthz")
    assert r.status_code == 200
    assert r.json() == {"status": "ok", "database": "ok"}


def test_login_with_seeded_account_returns_the_user_without_password(client):
    r = login(client, "u-nusrat")
    assert r.status_code == 200
    assert r.json() == {"id": "u-nusrat", "name": "Nusrat Jahan", "role": "employee"}
    assert "password" not in r.text and "hash" not in r.text


def test_wrong_password_and_unknown_user_give_the_same_error(client):
    # SECURITY: the same answer for both, so nobody can find out which user ids exist.
    wrong_password = login(client, "u-nusrat", "nope")
    unknown_user = login(client, "u-nobody", "nope")
    assert wrong_password.status_code == unknown_user.status_code == 401
    assert wrong_password.json() == unknown_user.json() == {
        "code": "invalid_credentials",
        "detail": "The user id or password is wrong.",
    }


def test_me_needs_a_signed_in_user(client):
    r = client.get("/api/me")
    assert r.status_code == 401
    assert r.json()["code"] == "not_signed_in"


def test_me_after_login_and_logout(client):
    login(client, "u-shirin")
    assert client.get("/api/me").json()["role"] == "manager"
    assert client.post("/api/logout").status_code == 204
    assert client.get("/api/me").status_code == 401


def test_bad_request_body_uses_the_contract_error_shape(client):
    r = client.post("/api/login", json={"user_id": "u-nusrat"})  # password missing
    assert r.status_code == 422
    assert r.json()["code"] == "invalid_request"
    assert "password" in r.json()["detail"]


def test_passwords_are_stored_only_as_salted_hashes(client):
    from app import db as db_module

    with db_module.SessionLocal() as session:
        stored = session.get(User, "u-nusrat").password_hash
    assert "shetu-demo" not in stored
    assert verify_password("shetu-demo", stored)
    # The same password hashed twice gives different results because of the random salt.
    assert hash_password("same") != hash_password("same")


def test_health_content_negotiation(client):
    for accept in ("*/*", "application/json", "text/html;q=0", "application/json;q=1,text/html;q=0.5"):
        response = client.get("/healthz", headers={"Accept": accept})
        assert response.status_code == 200
        assert response.json() == {"status": "ok", "database": "ok"}
        assert "accept" in {item.strip().lower() for item in response.headers["vary"].split(",")}
    response = client.get("/healthz", headers={"Accept": "text/html,application/xhtml+xml,*/*;q=0.8"})
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")
    assert "API and database operational" in response.text
    assert "JSON response" in response.text
    assert response.headers["cache-control"] == "no-store"


def test_health_html_keeps_degraded_status_and_hides_details(client):
    from app.db import get_db

    class UnreachableDatabase:
        def execute(self, statement):
            raise RuntimeError("private connection details")

    client.app.dependency_overrides[get_db] = lambda: UnreachableDatabase()
    response = client.get("/healthz", headers={"Accept": "text/html"})
    assert response.status_code == 503
    assert "Database unavailable" in response.text
    assert "unreachable" in response.text
    assert "private connection details" not in response.text
    assert client.get("/healthz").json() == {"status": "degraded", "database": "unreachable"}


def test_api_reference_uses_openapi_and_keeps_swagger(client):
    reference = client.get("/docs")
    assert reference.status_code == 200
    assert "Scalar.createApiReference" in reference.text
    assert "integrity=" in reference.text
    assert '"/openapi.json"' in reference.text
    assert '"agent": {"disabled": true}' in reference.text
    assert "/swagger" in reference.text
    assert client.get("/swagger").status_code == 200
    schema = client.get("/openapi.json").json()
    assert "/api/login" in schema["paths"]
    responses = schema["paths"]["/healthz"]["get"]["responses"]
    assert "application/json" in responses["200"]["content"]
    assert "text/html" in responses["200"]["content"]
    assert "503" in responses


def test_all_api_browser_pages_use_the_shetu_favicon(client):
    from pathlib import Path

    logo = client.get("/favicon.svg")
    assert logo.status_code == 200
    assert logo.headers["content-type"].startswith("image/svg+xml")
    root = Path(__file__).resolve().parents[2]
    assert logo.content == (root / "frontend/public/shetu-mark.svg").read_bytes()
    assert logo.content == (root / "docs/learn/shetu-mark.svg").read_bytes()
    assert client.get("/favicon.ico").content == logo.content

    for path in ("/", "/healthz", "/docs", "/swagger", "/redoc", "/docs/oauth2-redirect"):
        page = client.get(path, headers={"Accept": "text/html"})
        assert page.status_code == 200, path
        assert 'href="/favicon.svg"' in page.text, path

    assert 'href="/shetu-mark.svg"' in (root / "frontend/index.html").read_text(encoding="utf-8")
    assert 'href="./shetu-mark.svg"' in (root / "docs/learn/index.html").read_text(encoding="utf-8")
