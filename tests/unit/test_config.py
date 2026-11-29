"""Startup configuration contract (Milestone 14): production needs explicit values and refuses unsafe ones."""
import pytest

from src.config import ConfigError, validate

GOOD = {
    "APP_ENV": "production",
    "DB_PATH": "/var/lib/drc/app.sqlite",
    "SESSION_SIGNER": "x" * 40,
    "ALLOWED_HOSTS": "dispatch.example.org",
}


def test_development_needs_nothing():
    validate({})
    validate({"APP_ENV": "development"})


def test_good_production_passes():
    validate(GOOD)


@pytest.mark.parametrize("missing", ["DB_PATH", "SESSION_SIGNER", "ALLOWED_HOSTS"])
def test_production_names_the_missing_variable(missing):
    env = {k: v for k, v in GOOD.items() if k != missing}
    with pytest.raises(ConfigError) as caught:
        validate(env)
    assert missing in str(caught.value)


def test_production_names_every_missing_variable_at_once():
    with pytest.raises(ConfigError) as caught:
        validate({"APP_ENV": "production"})
    for name in ("DB_PATH", "SESSION_SIGNER", "ALLOWED_HOSTS"):
        assert name in str(caught.value)


def test_blank_counts_as_missing():
    with pytest.raises(ConfigError, match="DB_PATH"):
        validate({**GOOD, "DB_PATH": "   "})


def test_production_refuses_auth_off():
    with pytest.raises(ConfigError, match="AUTH_ENFORCED"):
        validate({**GOOD, "AUTH_ENFORCED": "0"})


def test_production_auth_on_or_unset_is_fine():
    validate({**GOOD, "AUTH_ENFORCED": "1"})


def test_session_signer_boundary_32():
    validate({**GOOD, "SESSION_SIGNER": "y" * 32})
    with pytest.raises(ConfigError, match="SESSION_SIGNER"):
        validate({**GOOD, "SESSION_SIGNER": "y" * 31})


def test_error_never_prints_the_signer_value():
    with pytest.raises(ConfigError) as caught:
        validate({**GOOD, "SESSION_SIGNER": "shortvalue"})
    assert "shortvalue" not in str(caught.value)


def test_unknown_app_env_is_refused():
    with pytest.raises(ConfigError, match="APP_ENV"):
        validate({"APP_ENV": "prod"})


def test_create_app_fails_at_startup(monkeypatch):
    from src.web_ui.app import create_app

    for name in ("DB_PATH", "SESSION_SIGNER", "ALLOWED_HOSTS"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("APP_ENV", "production")
    with pytest.raises(ConfigError, match="SESSION_SIGNER"):
        create_app()


def test_env_example_documents_every_variable_the_code_reads():
    import re
    from pathlib import Path

    root = Path(__file__).resolve().parents[2]
    read = set()
    for path in (root / "src").rglob("*.py"):
        read |= set(re.findall(r'environ(?:\.get)?[\[(]\s*"([A-Z][A-Z0-9_]+)"', path.read_text(encoding="utf-8")))
    documented = set(re.findall(r"^#?\s*([A-Z][A-Z0-9_]+)=", (root / ".env.example").read_text(encoding="utf-8"), re.M))
    assert read, "the scan found no variables"
    assert read <= documented, f"not in .env.example: {sorted(read - documented)}"
