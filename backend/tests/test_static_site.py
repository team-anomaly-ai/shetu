# FILE:        backend/tests/test_static_site.py
# PURPOSE:     Tests for serving the built frontend from the API (hosted demo): assets, the index fallback for
#              React Router addresses, JSON 404 under /api, and no escape from the folder.
# OWNER:       Maruf (board row T1)
# DEPENDS ON:  app/static_site.py, app/main.py
# USED BY:     CI
# STATUS:      REAL
# DATA:        Synthetic only.

from fastapi.testclient import TestClient

from app.main import create_app


def site(tmp_path, monkeypatch):
    dist = tmp_path / "dist"
    (dist / "assets").mkdir(parents=True)
    (dist / "index.html").write_text("<html>INDEX</html>", encoding="utf-8")
    (dist / "assets" / "app.js").write_text("console.log(1)", encoding="utf-8")
    (tmp_path / "secret.txt").write_text("SECRET", encoding="utf-8")
    monkeypatch.setenv("SHETU_FRONTEND_DIR", str(dist))
    return TestClient(create_app(database_url=f"sqlite:///{tmp_path / 'x.db'}"))


def test_root_and_react_router_paths_get_the_index(tmp_path, monkeypatch):
    client = site(tmp_path, monkeypatch)
    assert "INDEX" in client.get("/").text
    assert "INDEX" in client.get("/cases/case-1").text


def test_assets_are_served_as_files(tmp_path, monkeypatch):
    assert site(tmp_path, monkeypatch).get("/assets/app.js").text == "console.log(1)"


def test_api_routes_still_work_and_unknown_api_paths_are_json_404(tmp_path, monkeypatch):
    client = site(tmp_path, monkeypatch)
    assert client.get("/healthz").status_code == 200
    r = client.get("/api/nope")
    assert r.status_code == 404 and r.json()["code"] == "not_found"


def test_paths_cannot_leave_the_folder(tmp_path, monkeypatch):
    client = site(tmp_path, monkeypatch)
    for path in ("/../secret.txt", "/%2e%2e/secret.txt", "/assets/../../secret.txt"):
        assert "SECRET" not in client.get(path).text


def test_without_the_setting_no_app_is_served(tmp_path, monkeypatch):
    monkeypatch.delenv("SHETU_FRONTEND_DIR", raising=False)
    client = TestClient(create_app(database_url=f"sqlite:///{tmp_path / 'y.db'}"))
    assert client.get("/cases/case-1").status_code == 404  # no React fallback; only the status page at "/"


def test_api_alone_shows_a_status_page_at_the_root(tmp_path, monkeypatch):
    monkeypatch.delenv("SHETU_FRONTEND_DIR", raising=False)
    client = TestClient(create_app(database_url=f"sqlite:///{tmp_path / 'y.db'}"))
    r = client.get("/")
    assert r.status_code == 200 and "Shetu API" in r.text and "text/html" in r.headers["content-type"]
    assert client.get("/nope").status_code == 404

def test_status_page_reports_configuration_without_calling_model(tmp_path, monkeypatch):
    monkeypatch.delenv("SHETU_FRONTEND_DIR", raising=False)
    monkeypatch.setenv("SHETU_AI_MODE", "live")
    monkeypatch.setenv("GROQ_API_KEY", "synthetic-test-token")
    client = TestClient(create_app(database_url=f"sqlite:///{tmp_path / 'status.db'}"))
    response = client.get("/")
    assert response.status_code == 200
    assert "API and database operational" in response.text
    assert "Groq configured" in response.text
    assert "synthetic-test-token" not in response.text
    assert response.headers["cache-control"] == "no-store"
    assert client.get("/healthz").json() == {"status": "ok", "database": "ok"}


def test_status_page_reports_degraded_database(tmp_path, monkeypatch):
    from app.db import get_db

    class UnreachableDatabase:
        def execute(self, statement):
            raise RuntimeError("private connection details")

    monkeypatch.delenv("SHETU_FRONTEND_DIR", raising=False)
    app = create_app(database_url=f"sqlite:///{tmp_path / 'status.db'}")
    app.dependency_overrides[get_db] = lambda: UnreachableDatabase()
    client = TestClient(app)
    response = client.get("/")
    assert response.status_code == 503
    assert "Database unavailable" in response.text
    assert "private connection details" not in response.text
    assert client.get("/healthz").json() == {"status": "degraded", "database": "unreachable"}


def test_reference_routes_are_not_swallowed_by_frontend(tmp_path, monkeypatch):
    client = site(tmp_path, monkeypatch)
    assert "Scalar.createApiReference" in client.get("/docs").text
    assert "swagger" in client.get("/swagger").text.lower()
    health = client.get("/healthz", headers={"Accept": "text/html"})
    assert "API and database operational" in health.text
    assert "INDEX" not in health.text
