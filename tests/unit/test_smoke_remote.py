"""M14: the post-deploy smoke test hits a running system and fails loudly, one line per failed check."""
import json
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import smoke_remote

GOOD_HEADERS = {
    "Content-Security-Policy": "default-src 'self'",
    "X-Frame-Options": "DENY",
    "Cache-Control": "no-store",
}


def make_handler(behaviour):
    """behaviour: dict overriding the healthy defaults of the stub."""

    class Stub(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_GET(self):
            host = self.headers.get("Host", "")
            if behaviour.get("check_host", True) and host.startswith("evil.example"):
                return self.reply(behaviour.get("evil_status", 400), b"bad host")
            if self.path == "/healthz":
                return self.reply(behaviour.get("health_status", 200), behaviour.get("health_body", b'{"status":"ok"}'))
            if self.path == "/login":
                return self.reply(behaviour.get("login_status", 200), b"login")
            if self.path == "/dispatcher":
                return self.reply(behaviour.get("dispatcher_status", 401), b"no")
            return self.reply(404, b"")

        def reply(self, status, body):
            self.send_response(status)
            headers = dict(GOOD_HEADERS)
            for name in behaviour.get("drop_headers", []):
                headers.pop(name, None)
            headers.update(behaviour.get("set_headers", {}))
            for name, value in headers.items():
                self.send_header(name, value)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    return Stub


@pytest.fixture
def stub():
    servers = []

    def start(**behaviour):
        server = HTTPServer(("127.0.0.1", 0), make_handler(behaviour))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        servers.append(server)
        return f"http://127.0.0.1:{server.server_address[1]}"

    yield start
    for server in servers:
        server.shutdown()
        server.server_close()


def test_a_healthy_system_passes_every_check(stub):
    assert smoke_remote.run_checks(stub(), check_host=True) == []


def test_a_wrong_health_body_fails(stub):
    failures = smoke_remote.run_checks(stub(health_body=json.dumps({"status": "degraded"}).encode()))
    assert len(failures) == 1 and "/healthz" in failures[0]


def test_health_that_is_not_200_fails(stub):
    failures = smoke_remote.run_checks(stub(health_status=503))
    assert len(failures) == 1 and "/healthz" in failures[0] and "503" in failures[0]


def test_health_that_is_not_json_fails(stub):
    failures = smoke_remote.run_checks(stub(health_body=b"ok"))
    assert len(failures) == 1 and "/healthz" in failures[0]


def test_a_missing_login_page_fails(stub):
    failures = smoke_remote.run_checks(stub(login_status=404))
    assert len(failures) == 1 and "/login" in failures[0]


def test_an_open_dispatcher_means_the_sign_in_is_off(stub):
    failures = smoke_remote.run_checks(stub(dispatcher_status=200))
    assert len(failures) == 1 and "/dispatcher" in failures[0] and "sign-in" in failures[0]


@pytest.mark.parametrize("header", list(GOOD_HEADERS))
def test_each_missing_security_header_is_named(stub, header):
    failures = smoke_remote.run_checks(stub(drop_headers=[header]))
    assert failures and all(header in line for line in failures)


def test_cache_control_must_be_no_store(stub):
    failures = smoke_remote.run_checks(stub(set_headers={"Cache-Control": "public, max-age=60"}))
    assert failures and all("Cache-Control" in line for line in failures)


def test_a_foreign_host_name_that_is_served_fails_when_checked(stub):
    failures = smoke_remote.run_checks(stub(check_host=False), check_host=True)
    assert len(failures) == 1 and "evil.example" in failures[0]


def test_the_host_check_is_off_unless_asked_for(stub, capsys):
    assert smoke_remote.run_checks(stub(check_host=False), check_host=False) == []
    assert "skipped" in capsys.readouterr().out.lower()


def test_a_system_that_is_not_listening_fails_clearly():
    failures = smoke_remote.run_checks("http://127.0.0.1:9", timeout=2)
    assert failures and all("could not connect" in line.lower() or "/" in line for line in failures)


def test_several_problems_give_several_lines(stub):
    failures = smoke_remote.run_checks(stub(login_status=500, dispatcher_status=200))
    assert len(failures) == 2


@pytest.mark.parametrize("url", ["ftp://example.org", "example.org", "http://"])
def test_a_url_that_is_not_http_is_refused(url):
    with pytest.raises(SystemExit):
        smoke_remote.main([url])


def test_main_exits_0_when_healthy_and_1_when_not(stub, capsys):
    assert smoke_remote.main([stub(), "--check-host"]) == 0
    assert "PASS" in capsys.readouterr().out
    assert smoke_remote.main([stub(dispatcher_status=200)]) == 1
    out = capsys.readouterr().out
    assert "FAIL" in out and "/dispatcher" in out
