#!/usr/bin/env python3
"""smoke_remote.py - post-deploy smoke test for a RUNNING system (any http/https URL). Standard library only.

    python tools/smoke_remote.py BASE_URL [--check-host] [--timeout SECONDS]

Checks, one line per failure, exit 1 if any fails (exit 0 and a PASS line otherwise):
  GET /healthz     200 with {"status": "ok"}
  GET /login       200
  GET /dispatcher  401 when signed out (200 means the sign-in is OFF, which is a failure)
  headers          Content-Security-Policy, X-Frame-Options, Cache-Control: no-store
  --check-host     a request with Host: evil.example is refused with 400. Only runs against 127.0.0.1 or
                   localhost; a real deployment's allowed hosts differ, so elsewhere it is skipped with a notice.
No redirects are followed: a redirect is reported as the status it is.
"""
import argparse
import http.client
import json
import socket
import sys
from urllib.parse import urlsplit

LOCAL_HOSTS = ("127.0.0.1", "localhost")
REQUIRED_HEADERS = ("Content-Security-Policy", "X-Frame-Options")


def fetch(base, path, host_header=None, timeout=10):
    """Return (status, headers, body bytes). Never follows redirects."""
    parts = urlsplit(base)
    cls = http.client.HTTPSConnection if parts.scheme == "https" else http.client.HTTPConnection
    conn = cls(parts.hostname, parts.port, timeout=timeout)
    try:
        conn.putrequest("GET", path, skip_host=host_header is not None)
        if host_header is not None:
            conn.putheader("Host", host_header)
        conn.endheaders()
        response = conn.getresponse()
        return response.status, response, response.read()
    finally:
        conn.close()


def run_checks(base, check_host=False, timeout=10):
    """Run every check against base; return a list of failure lines (empty when all pass)."""
    failures = []
    base = base.rstrip("/")

    def get(path, host_header=None):
        try:
            return fetch(base, path, host_header, timeout)
        except (OSError, http.client.HTTPException, socket.timeout) as error:
            failures.append(f"{path}: could not connect to {base}: {error}")
            return None

    result = get("/healthz")
    if result:
        status, response, body = result
        try:
            payload = json.loads(body)
        except ValueError:
            payload = None
        if status != 200:
            failures.append(f"/healthz: expected 200, got {status}")
        elif not isinstance(payload, dict) or payload.get("status") != "ok":
            failures.append(f"/healthz: expected body {{\"status\":\"ok\"}}, got {body[:80]!r}")
        header_source = response
        for name in REQUIRED_HEADERS:
            if not header_source.getheader(name):
                failures.append(f"/healthz: response header {name} is missing")
        cache = header_source.getheader("Cache-Control") or ""
        if "no-store" not in cache.lower():
            failures.append(f"/healthz: Cache-Control must contain no-store, got {cache!r}")

    result = get("/login")
    if result and result[0] != 200:
        failures.append(f"/login: expected 200, got {result[0]}")

    result = get("/dispatcher")
    if result:
        if result[0] == 200:
            failures.append("/dispatcher: answered 200 while signed out, so the sign-in is OFF (expected 401)")
        elif result[0] != 401:
            failures.append(f"/dispatcher: expected 401 while signed out, got {result[0]}")

    host = urlsplit(base).hostname
    if not check_host:
        print("Host-name check skipped (pass --check-host to run it against 127.0.0.1 or localhost)")
    elif host not in LOCAL_HOSTS:
        print(f"Host-name check skipped: {host} is not 127.0.0.1 or localhost, and a real deployment's allowed hosts differ")
    else:
        result = get("/healthz", host_header="evil.example")
        if result and result[0] != 400:
            failures.append(f"Host: evil.example was answered {result[0]}; expected 400 (a foreign host name must be refused)")
    return failures


def main(argv=None):
    parser = argparse.ArgumentParser(description="Post-deploy smoke test against a running system.")
    parser.add_argument("base_url")
    parser.add_argument("--check-host", action="store_true", help="also check that Host: evil.example is refused (local URLs only)")
    parser.add_argument("--timeout", type=float, default=10.0)
    args = parser.parse_args(argv)
    parts = urlsplit(args.base_url)
    if parts.scheme not in ("http", "https") or not parts.hostname:
        parser.error("BASE_URL must look like http://host:port or https://host")
    failures = run_checks(args.base_url, args.check_host, args.timeout)
    for line in failures:
        print(f"FAIL {line}")
    if failures:
        print(f"{len(failures)} check(s) failed against {args.base_url}")
        return 1
    print(f"PASS all smoke checks against {args.base_url}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
