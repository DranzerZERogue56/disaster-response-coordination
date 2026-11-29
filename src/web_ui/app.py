"""Dispatcher Web UI (docs/architecture.md §3/§5) — walking skeleton.

Serves the one real vertical slice this milestone requires: Submit
Incident Report -> Intake Gateway -> SQLite incident_reports -> a
rendered list a human can see. Every other interface in §5 (Classify &
Propose, Decide Proposal, etc.) is a stub — see docs/skeleton-trace.md
for what's real this week and what isn't.
"""
import os
import sqlite3
import sys
import threading
import time
from pathlib import Path

from flask import Flask, jsonify, render_template, request

from src.classify_propose.chain import build_chain
from src.classify_propose.service import ClassifyError, classify_and_propose
from src.config import validate as validate_config
from src.db import connect, ensure_scenario_run
from src.decide_proposal.service import (
    DecideError,
    decide_auto,
    list_pending,
)
from src.heartbeat.service import (
    HeartbeatError,
    check_nodes,
    confirm_recovery,
    heartbeat,
)
from src.intake_gateway.queue import (
    drain_queue,
    is_connected,
    queued_report_ids,
    set_connected,
)
from src.intake_gateway.service import (
    InvalidBody,
    InvalidTimestamp,
    ValidationError,
    list_reports,
    submit_report,
)
from src.negotiation.reconcile import ReconcileError, override_reconciliation
from src.negotiation.service import contest
from src.override_assignment.service import (
    OverrideError,
    add_follow_up,
)
from src.purge.job import run_once
from src.unit_registry.service import (
    RegistryError,
    release_expired,
    reserve_for_proposal,
    unit_clock,
)
from src.web_ui.actions import decide_with_retry, override_with_notice, try_notify
from src.web_ui.auth_gate import current_dispatcher_id, install_gate
from src.web_ui.dispatcher import bp as dispatcher_bp

TEMPLATE_DIR = Path(__file__).resolve().parent / "templates"


def read_json():
    """The request's JSON body, or None if it is missing, malformed or nested so deeply that the parser gives up
    (DEF-033: a body of 100,000 opening brackets raises RecursionError, which silent=True does not catch)."""
    try:
        return request.get_json(silent=True)
    except RecursionError:
        return None


def json_object():
    """The request's JSON body if it is an object, otherwise an empty one (a list or a number is not a body)."""
    body = read_json()
    return body if isinstance(body, dict) else {}


class UnitLostBeforeApproval(Exception):
    """The reserved unit vanished between reserving and auto-approving, and
    one automatic retry did not fix it. Carries the reservation so the
    response can still show it."""

    def __init__(self, reservation, cause):
        self.reservation = reservation
        self.cause = cause
        super().__init__(str(cause))


def reserve_and_decide(conn, proposal_id):
    """Reserve, then auto-decide immediately. If the unit was lost in the
    gap between the two, reserve again once and retry (see decide_auto's
    docstring for how a unit can be lost). Returns
    (reservation, decision, retried_after_loss)."""
    reservation = reserve_for_proposal(conn, proposal_id, on_conflict=contest)
    try:
        return reservation, decide_auto(conn, proposal_id), False
    except RegistryError as first:
        if first.code != "UNIT_NO_LONGER_AVAILABLE":
            raise
    reservation = reserve_for_proposal(conn, proposal_id, on_conflict=contest)
    try:
        return reservation, decide_auto(conn, proposal_id), True
    except RegistryError as second:
        raise UnitLostBeforeApproval(reservation, second) from second


def process_report(conn, result):
    """Everything that happens to a created report: classify, reserve, decide,
    notify. Fills `result` in place and returns the HTTP status (201, or 409
    when no unit could be reserved or the unit was lost)."""
    # Architecture 5: creating a report triggers Classify & Propose.
    # If it cannot classify, the report stays created for a human.
    try:
        result["proposal"] = classify_and_propose(conn, result["report_id"], build_chain())
    except ClassifyError as exc:
        result["proposal"] = None
        result["needs_human"] = {"code": exc.code, "message": str(exc)}
    # Slice 2: reserve the proposed unit the moment it is proposed.
    # Its own call (not inside classify) so it can fail on its own.
    if result["proposal"]:
        try:
            (
                result["reservation"],
                result["decision"],
                retried,
            ) = reserve_and_decide(conn, result["proposal"]["proposal_id"])
            if retried:
                result["retried_after_unit_loss"] = True
            # Slice 5: tell the unit once the assignment is final.
            result["notification"] = try_notify(conn, result["decision"])
        except UnitLostBeforeApproval as exc:
            result["reservation"] = exc.reservation
            result["error"] = {
                "code": "UNIT_LOST_BEFORE_APPROVAL",
                "message": "The unit was reserved, then lost before the "
                "automatic approval could finish, twice. Nothing was "
                f"dispatched. Underlying: {exc.cause}",
                "underlying": exc.cause.code,
            }
            return 409
        except RegistryError as exc:
            result["reservation"] = None
            result["error"] = {
                "code": exc.code,
                "message": str(exc),
                "tried": exc.tried,
            }
            return 409
    return 201


def drain_one(conn, report_id):
    """Process one report released from the offline queue; returns a short
    summary so a reconnection response shows what happened to each."""
    result = {"report_id": report_id, "status": "created"}
    status = process_report(conn, result)
    summary = {"report_id": report_id, "http_status": status}
    if result.get("error"):
        summary["error"] = result["error"]["code"]
    elif result.get("decision"):
        summary["final_status"] = result["decision"].get("final_status")
        summary["held_for_human"] = bool(result["decision"].get("held_for_human"))
    elif result.get("needs_human"):
        summary["error"] = result["needs_human"]["code"]
    return summary


def start_sweeper(interval_seconds):
    """The set clock: every few seconds, free any reservation whose 4-minute
    window has run out, whether or not anyone is using the software."""

    def loop():
        while True:
            time.sleep(interval_seconds)
            try:
                conn = connect()
                try:
                    release_expired(conn)
                finally:
                    conn.close()
            except sqlite3.Error as exc:  # keep the clock alive; say what went wrong
                print(f"reservation sweeper error: {exc}", file=sys.stderr)

    threading.Thread(target=loop, daemon=True, name="reservation-sweeper").start()


def start_node_watcher(interval_seconds):
    """FR-DEGRADE-01: every few seconds, flag any node that has gone quiet. Off unless HEARTBEAT_CHECK_SECONDS is
    set, because nothing in the demo sends heartbeats and the seeded node would be flagged at once."""

    def loop():
        while True:
            time.sleep(interval_seconds)
            try:
                conn = connect()
                try:
                    check_nodes(conn)
                finally:
                    conn.close()
            except sqlite3.Error as exc:
                print(f"node watcher error: {exc}", file=sys.stderr)

    threading.Thread(target=loop, daemon=True, name="node-watcher").start()


def start_purge_job(interval_seconds):
    """NFR-PRIV-01 / DEF-030: every interval, delete incident data older than 24 hours. Off unless PURGE_CHECK_SECONDS is
    set (script/start sets it), so tests and imports start nothing."""

    def loop():
        while True:
            time.sleep(interval_seconds)
            try:
                run_once(connect)
            except sqlite3.Error as exc:  # keep the job alive; say what went wrong
                print(f"purge job error: {exc}", file=sys.stderr)

    threading.Thread(target=loop, daemon=True, name="purge-job").start()


SECURITY_HEADERS = {
    "Content-Security-Policy": "default-src 'self'; frame-ancestors 'none'; form-action 'self'; base-uri 'none'",
    "X-Frame-Options": "DENY",
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
}


def create_app():
    validate_config()  # fail at startup, naming each missing setting, before anything else is built
    app = Flask(__name__, template_folder=str(TEMPLATE_DIR))
    # DEF-036: only localhost and 127.0.0.1 are served (the app binds 127.0.0.1 only; Werkzeug cannot match IPv6 literals).
    # DNS rebinding sends a foreign Host name to 127.0.0.1.
    # ALLOWED_HOSTS (comma separated) adds names for a real deployment.
    extra = [h.strip() for h in os.environ.get("ALLOWED_HOSTS", "").split(",") if h.strip()]
    app.config["TRUSTED_HOSTS"] = ["localhost", "127.0.0.1", *extra]
    # DEF-038: a body over 1 MiB is refused with 413 before it is read; a form may have 100 fields at most.
    app.config["MAX_CONTENT_LENGTH"] = 1024 * 1024
    app.config["MAX_FORM_PARTS"] = 100
    # signs the console banner messages; a new random key per start is fine (a banner lives for two minutes)
    app.config["BANNER_SIGNER"] = app.config.get("BANNER_SIGNER") or os.environ.get("BANNER_SIGNER") or os.urandom(32).hex()

    # script/start sets SWEEP_SECONDS; tests and imports leave it unset, so no
    # background thread starts unless the app is really being run.
    sweep = os.environ.get("SWEEP_SECONDS")
    if sweep:
        start_sweeper(float(sweep))
    purge_every = os.environ.get("PURGE_CHECK_SECONDS")
    if purge_every:
        start_purge_job(float(purge_every))
    watch = os.environ.get("HEARTBEAT_CHECK_SECONDS")
    if watch:
        start_node_watcher(float(watch))

    install_gate(app)  # sessions, two-factor sign-in and the forgery token; off unless AUTH_ENFORCED=1
    app.register_blueprint(dispatcher_bp)

    @app.after_request
    def add_security_headers(response):
        """DEF-031: every response says it must not be framed, sniffed or sent a referrer, and loads only same-origin resources."""
        for name, value in SECURITY_HEADERS.items():
            response.headers.setdefault(name, value)
        if not request.path.startswith("/static/"):
            response.headers.setdefault("Cache-Control", "no-store")  # DEF-037: dispatcher pages and data are never cached
        return response

    @app.errorhandler(UnicodeEncodeError)
    def text_that_cannot_be_stored(_error):
        """DEF-034: a lone surrogate character (JSON escape \\ud800) cannot be encoded as UTF-8 and so cannot be stored."""
        error = {"code": "INVALID_TEXT", "message": "A text field contains characters that cannot be stored."}
        return jsonify({"error": error}), 400

    @app.get("/healthz")
    def healthz():
        conn = connect()
        try:
            conn.execute("SELECT 1").fetchone()
        finally:
            conn.close()
        return jsonify({"status": "ok"})

    @app.get("/reports")
    def reports_index():
        conn = connect()
        try:
            run_id = ensure_scenario_run(conn)
            reports = list_reports(conn, run_id)
            units = unit_clock(conn)
        finally:
            conn.close()
        return render_template("reports.html", reports=reports, units=units)

    @app.get("/units")
    def units_clock():
        """Every unit, and for a reserved one when it will be freed."""
        conn = connect()
        try:
            return jsonify({"units": unit_clock(conn)})
        finally:
            conn.close()

    @app.post("/reports")
    def reports_create():
        conn = connect()
        try:
            run_id = ensure_scenario_run(conn)
            fields = read_json() or request.form
            result = submit_report(conn, run_id, fields, queued=not is_connected())
            if result["status"] == "queued":
                # Slice 6: offline. The report is saved and waits in the queue.
                result["note"] = "offline: queued, will be processed on reconnection"
                return jsonify(result), 202
            status = process_report(conn, result)
            return jsonify(result), status
        except InvalidTimestamp as exc:
            return (
                jsonify({"error": {"code": "INVALID_TIMESTAMP", "message": str(exc)}}),
                400,
            )
        except InvalidBody as exc:
            return jsonify({"error": {"code": "INVALID_BODY", "message": str(exc)}}), 400
        except ValidationError as exc:
            return (
                jsonify(
                    {
                        "error": {
                            "code": exc.code,
                            "message": str(exc),
                            "field": exc.fields,
                        }
                    }
                ),
                400,
            )
        finally:
            conn.close()

    @app.get("/connectivity")
    def connectivity_status():
        conn = connect()
        try:
            waiting = len(queued_report_ids(conn))
        finally:
            conn.close()
        return jsonify({"connected": is_connected(), "queued_reports": waiting})

    @app.post("/connectivity")
    def connectivity_set():
        """Simulated network (the design's connectivity flag). Going back
        online drains the queue, oldest report first (FR-INTAKE-01)."""
        body = json_object()
        if not isinstance(body.get("connected"), bool):
            return (
                jsonify(
                    {
                        "error": {
                            "code": "INVALID_FLAG",
                            "message": 'send {"connected": true} or {"connected": false}',
                        }
                    }
                ),
                400,
            )
        set_connected(body["connected"])
        drained = []
        if body["connected"]:
            conn = connect()
            try:
                drained = drain_queue(conn, drain_one)
            finally:
                conn.close()
        return jsonify(
            {"connected": is_connected(), "drained_count": len(drained), "drained": drained}
        )

    @app.get("/proposals/pending")
    def proposals_pending():
        conn = connect()
        try:
            return jsonify({"pending": list_pending(conn)})
        finally:
            conn.close()

    @app.post("/proposals/<int:proposal_id>/decision")
    def proposals_decide(proposal_id):
        """Slice 4. The dispatcher is the seeded stand-in account; the caller
        cannot name who they are (real login replaces stub_dispatcher_id)."""
        body = json_object()
        conn = connect()
        try:
            result = decide_with_retry(
                conn,
                proposal_id,
                body.get("decision"),
                current_dispatcher_id(conn),
                modified_unit_id=body.get("modified_unit_id"),
            )
        except DecideError as exc:
            status = {
                "PROPOSAL_NOT_FOUND": 404,
                "INVALID_DECISION": 400,
                "MODIFIED_UNIT_REQUIRED": 400,
                "MODIFIED_UNIT_UNCHANGED": 400,
                "NOT_A_DISPATCHER": 403,
            }.get(exc.code, 500)
            return jsonify({"error": {"code": exc.code, "message": str(exc)}}), status
        except RegistryError as exc:
            return jsonify({"error": {"code": exc.code, "message": str(exc)}}), 409
        finally:
            conn.close()
        return jsonify(result)

    @app.post("/assignments/<int:proposal_id>/override")
    def assignment_override(proposal_id):
        """Slice 7. Same stand-in dispatcher as slice 4; the caller cannot name one."""
        body = json_object()
        conn = connect()
        try:
            result = override_with_notice(
                conn,
                proposal_id,
                body.get("new_unit_id"),
                body.get("reason"),
                current_dispatcher_id(conn),
            )
        except OverrideError as exc:
            status = {
                "REASON_REQUIRED": 400,
                "ASSIGNMENT_NOT_FOUND": 404,
                "NOT_A_DISPATCHER": 403,
            }.get(exc.code, 400)
            return jsonify({"error": {"code": exc.code, "message": str(exc)}}), status
        except DecideError as exc:
            return jsonify({"error": {"code": exc.code, "message": str(exc)}}), 500
        except RegistryError as exc:
            return jsonify({"error": {"code": exc.code, "message": str(exc)}}), 409
        finally:
            conn.close()
        return jsonify(result)

    @app.post("/overrides/<int:override_id>/follow-up")
    def override_follow_up(override_id):
        body = json_object()
        conn = connect()
        try:
            result = add_follow_up(conn, override_id, body.get("text"), current_dispatcher_id(conn))
        except OverrideError as exc:
            status = 404 if exc.code == "OVERRIDE_NOT_FOUND" else 400
            return jsonify({"error": {"code": exc.code, "message": str(exc)}}), status
        except DecideError as exc:
            return jsonify({"error": {"code": exc.code, "message": str(exc)}}), 500
        finally:
            conn.close()
        return jsonify(result)

    @app.post("/reconciliations/<int:report_id>/override")
    def reconciliation_override(report_id):
        """FR-COORD-02-AC2. Same stand-in dispatcher as the other human actions; the caller cannot name one."""
        body = json_object()
        version_id = body.get("version_id")
        if not isinstance(version_id, int) or isinstance(version_id, bool):
            error = {"code": "VERSION_REQUIRED", "message": "version_id must be a whole number."}
            return jsonify({"error": error}), 400
        conn = connect()
        try:
            result = override_reconciliation(conn, report_id, version_id, body.get("reason"), current_dispatcher_id(conn))
        except ReconcileError as exc:
            status = {"REASON_REQUIRED": 400, "NOT_A_DISPATCHER": 403, "VERSION_NOT_FOUND": 404}.get(exc.code, 400)
            return jsonify({"error": {"code": exc.code, "message": str(exc)}}), status
        except LookupError as exc:
            return jsonify({"error": {"code": "REPORT_NOT_FOUND", "message": str(exc)}}), 404
        finally:
            conn.close()
        return jsonify(result)

    @app.post("/nodes/<int:node_id>/heartbeat")
    def node_heartbeat(node_id):
        conn = connect()
        try:
            result = heartbeat(conn, node_id)
        except LookupError as exc:
            return jsonify({"error": {"code": "NODE_NOT_FOUND", "message": str(exc)}}), 404
        finally:
            conn.close()
        return jsonify(result)

    @app.post("/nodes/<int:node_id>/confirm-recovery")
    def node_confirm_recovery(node_id):
        """Same stand-in dispatcher as the other human actions; the caller cannot name one."""
        conn = connect()
        try:
            result = confirm_recovery(conn, node_id, current_dispatcher_id(conn))
        except HeartbeatError as exc:
            status = {"NOT_A_DISPATCHER": 403, "NODE_NOT_FLAGGED": 409, "NODE_NOT_RESUMED": 409}.get(exc.code, 400)
            return jsonify({"error": {"code": exc.code, "message": str(exc)}}), status
        except LookupError as exc:
            return jsonify({"error": {"code": "NODE_NOT_FOUND", "message": str(exc)}}), 404
        finally:
            conn.close()
        return jsonify(result)

    @app.get("/alerts")
    def node_alerts():
        conn = connect()
        try:
            alerts = [dict(r) for r in conn.execute("SELECT * FROM node_alerts ORDER BY id DESC")]
            for alert in alerts:
                alert["notices"] = [
                    dict(r) for r in conn.execute("SELECT * FROM node_notices WHERE alert_id = ? ORDER BY id", (alert["id"],))
                ]
        finally:
            conn.close()
        return jsonify({"alerts": alerts})

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8080)
