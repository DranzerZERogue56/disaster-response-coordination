"""In production the session cookie is always Secure, even when a proxy hides that the request was HTTPS."""
import glob
import sqlite3
import time
from pathlib import Path

import pytest

from src.auth.service import enrol
from src.auth.totp import code_at, step_for


def make_app(tmp_path, monkeypatch, production):
    db = tmp_path / "cookie.sqlite"
    monkeypatch.setenv("DB_PATH", str(db))
    monkeypatch.setenv("AUTH_ENFORCED", "1")
    if production:
        monkeypatch.setenv("APP_ENV", "production")
        monkeypatch.setenv("SESSION_SIGNER", "x" * 40)
        monkeypatch.setenv("ALLOWED_HOSTS", "localhost")
    else:
        monkeypatch.delenv("APP_ENV", raising=False)
    conn = sqlite3.connect(db)
    conn.row_factory = sqlite3.Row
    for path in sorted(glob.glob("migrations/*.sql")):
        conn.executescript(Path(path).read_text(encoding="utf-8"))
    conn.executescript(Path("seed/iteration-1.sql").read_text(encoding="utf-8"))
    account = enrol(conn, "demo-dispatcher", "dispatcher")
    conn.close()
    from src.web_ui.app import create_app

    return create_app(), account


def sign_in(app, account):
    code = code_at(account["totp_secret"], step_for(time.time()))
    with app.test_client() as client:
        return client.post("/login", data={"username": "demo-dispatcher", "password": account["password"], "code": code})


@pytest.mark.defect("DEF-042")
def test_production_sets_the_secure_flag_on_the_session_cookie_over_plain_http(tmp_path, monkeypatch):
    app, account = make_app(tmp_path, monkeypatch, production=True)
    cookie = sign_in(app, account).headers.get("Set-Cookie", "")
    assert "session=" in cookie and "Secure" in cookie


def test_development_over_plain_http_still_works_without_the_secure_flag(tmp_path, monkeypatch):
    app, account = make_app(tmp_path, monkeypatch, production=False)
    cookie = sign_in(app, account).headers.get("Set-Cookie", "")
    assert "session=" in cookie and "Secure" not in cookie
