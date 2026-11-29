"""Startup configuration check (Milestone 14). Development keeps its defaults; production must say everything.

validate() collects every problem and raises one ConfigError that names each variable, so an operator fixes the
whole list in one go. It never puts a value into a message (a signer is a credential).
"""
import os

ENVIRONMENTS = ("development", "production")
PRODUCTION_REQUIRED = ("DB_PATH", "SESSION_SIGNER", "ALLOWED_HOSTS")
MIN_SIGNER_LENGTH = 32


class ConfigError(Exception):
    """The environment is not a valid configuration. The message names the variables; it never shows their values."""


def app_env(env=None) -> str:
    env = os.environ if env is None else env
    return (env.get("APP_ENV") or "development").strip()


def validate(env=None) -> None:
    env = os.environ if env is None else env
    mode = app_env(env)
    if mode not in ENVIRONMENTS:
        raise ConfigError(f"APP_ENV must be one of {', '.join(ENVIRONMENTS)} (see .env.example); it is set to something else.")
    if mode != "production":
        return
    problems = []
    missing = [name for name in PRODUCTION_REQUIRED if not (env.get(name) or "").strip()]
    if missing:
        problems.append("missing required setting(s) with APP_ENV=production: " + ", ".join(missing))
    signer = env.get("SESSION_SIGNER") or ""
    if signer.strip() and len(signer) < MIN_SIGNER_LENGTH:
        problems.append(f"SESSION_SIGNER is shorter than {MIN_SIGNER_LENGTH} characters")
    if (env.get("AUTH_ENFORCED") or "").strip() == "0":
        problems.append("AUTH_ENFORCED=0 is not allowed with APP_ENV=production (sign-in cannot be switched off)")
    if problems:
        raise ConfigError("Configuration error: " + "; ".join(problems) + ". See .env.example for each setting.")
