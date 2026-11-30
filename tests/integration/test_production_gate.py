"""APP_ENV=production always enforces the sign-in, even if AUTH_ENFORCED was left out of the host's settings (DEF-044)."""
import glob
import sqlite3
from pathlib import Path

import pytest


def make_app(tmp_path, monkeypatch, production, auth_enforced=None):
    db = tmp_path / "gate.sqlite"
    monkeypatch.setenv("DB_PATH", str(db))
    monkeypatch.delenv("AUTH_ENFORCED", raising=False)
    if auth_enforced is not None:
        monkeypatch.setenv("AUTH_ENFORCED", auth_enforced)
    if production:
        monkeypatch.setenv("APP_ENV", "production")
        monkeypatch.setenv("SESSION_SIGNER", "x" * 40)
        monkeypatch.setenv("ALLOWED_HOSTS", "localhost")
    else:
        monkeypatch.delenv("APP_ENV", raising=False)
    conn = sqlite3.connect(db)
    for path in sorted(glob.glob("migrations/*.sql")):
        conn.executescript(Path(path).read_text(encoding="utf-8"))
    conn.executescript(Path("seed/iteration-1.sql").read_text(encoding="utf-8"))
    conn.close()
    from src.web_ui.app import create_app

    return create_app()


@pytest.mark.defect("DEF-044")
@pytest.mark.parametrize("path", ["/dispatcher", "/reports", "/units", "/proposals/pending"])
def test_production_without_auth_enforced_set_still_refuses_a_signed_out_caller(tmp_path, monkeypatch, path):
    app = make_app(tmp_path, monkeypatch, production=True)
    assert app.test_client().get(path).status_code == 401


@pytest.mark.defect("DEF-044")
def test_production_without_auth_enforced_set_refuses_a_signed_out_decision_and_changes_nothing(tmp_path, monkeypatch):
    app = make_app(tmp_path, monkeypatch, production=True)
    assert app.test_client().post("/dispatcher/proposals/1/approve").status_code == 401


def test_health_and_login_stay_open_in_production(tmp_path, monkeypatch):
    app = make_app(tmp_path, monkeypatch, production=True)
    client = app.test_client()
    assert client.get("/healthz").status_code == 200
    assert client.get("/login").status_code == 200


def test_development_without_auth_enforced_is_unchanged(tmp_path, monkeypatch):
    app = make_app(tmp_path, monkeypatch, production=False)
    assert app.test_client().get("/dispatcher").status_code == 200
