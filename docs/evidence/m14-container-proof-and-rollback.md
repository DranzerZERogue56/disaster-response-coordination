# Container proof of reproduction and rollback rehearsal (Milestone 14)

**What this is.** A real run, in a bare `debian:bookworm-slim` container (Debian 12, x86_64, Docker Desktop on the author's laptop), of (A) the README's install and run steps from the GitHub URL and (B) the rollback in `docs/runbook.md` section 9. The container image has no git, no Python and no curl, which is what a stranger's machine looks like. Nothing from the author's development environment is inside it. The script is `tools/container_proof.sh`; re-run it to reproduce.

**Honest limits.**
- The commands were typed by a script run by the assistant at the author's request, not by the author at a keyboard. The author can reproduce the run with the one `docker run` command in the script's header.
- The rollback moved from a local annotated tag `v1.0.0-rehearsal` (a stand-in created inside the container, because `v1.0.0` does not exist yet) to the real tag `v0.9.0-rc.2`, and back. The wall-clock times are only a few seconds; I did not investigate why they are so short, so treat them as this container's numbers, not a promise for a slow machine.
- This is a container on the author's own machine, so it counts as a bare-base-image environment, not as a second physical machine. The CI "fresh-install" job (a GitHub-hosted runner) is the second environment; its summary is linked in `docs/deployment.md` once it has run.

## What broke the first time (attempt 1, run on 2026-11-29 with the earlier README)

Attempt 1 used the same image with the repository mounted read-only and cloned from that mount (the Milestone 14 code was not yet on GitHub). The failures, in order:

1. `git clone ...` failed with `bash: line 1: git: command not found`. The bare image has no git. Fix: the README now lists the Debian/Ubuntu install command in its prerequisites.
2. `./script/setup` stopped with `setup stopped: no Python 3.11 or newer was found (looked for python3 and python)` and a `fix:` line. The new prerequisite check did its job; the fix was `apt-get install -y python3 python3-venv`.
3. The README told the reader to run `python tools/enrol_dispatcher.py ...`, which failed with `python: command not found` (Debian has only `python3` until a virtual environment is active). Fix: new `script/enrol` and `script/demo-proposal` wrappers that use the project's own Python; the README, runbook and handoff now use them.

Attempt 1 otherwise reached a healthy `/healthz`, a waiting proposal, a 401 for the signed-out console and a passing smoke test in 81 seconds in total.

## Attempt 2 and the rollback rehearsal (from the GitHub URL, commit 9fb6db0)

Below is the transcript, unedited.

# Container transcript (A: README from the GitHub URL, B: rollback rehearsal)
Start (UTC): 2026-11-30T01:26:47Z

### [01:26:47 +0s] the machine
$ grep PRETTY_NAME /etc/os-release; uname -m; whoami; which git python3 python curl bash
PRETTY_NAME="Debian GNU/Linux 12 (bookworm)"
x86_64
root
/usr/bin/bash
(exit 1, 0 s)

### [01:26:47 +0s] README prerequisites for a bare Debian machine
$ apt-get update -qq && apt-get install -y -qq git ca-certificates python3 python3-venv curl > /dev/null && git --version && python3 --version && curl --version | head -1
debconf: delaying package configuration, since apt-utils is not installed
git version 2.39.5
Python 3.11.2
curl 7.88.1 (x86_64-pc-linux-gnu) libcurl/7.88.1 OpenSSL/3.0.22 zlib/1.2.13 brotli/1.0.9 zstd/1.5.4 libidn2/2.3.3 libpsl/0.21.2 (+libidn2/2.3.3) libssh2/1.10.0 nghttp2/1.52.0 librtmp/2.3 OpenLDAP/2.5.13
(exit 0, 16 s)

### [01:27:03 +16s] README step 1: clone (branch HW-submissions)
$ git clone --branch HW-submissions https://github.com/DranzerZERogue56/disaster-response-coordination.git && cd disaster-response-coordination && git log --oneline -1 && git tag | tr '\n' ' '
Cloning into 'disaster-response-coordination'...
9fb6db0 Log DEF-042 fix hash and register its regression test
iteration-1 milestone-3 v0.1.0-skeleton v0.9.0-rc.1 v0.9.0-rc.2 
(exit 0, 1 s)

### [01:27:04 +17s] README step 2: ./script/setup
$ ./script/setup
  apply 0007  0007-incident-versions.sql
  apply 0008  0008-unit-status-broadcast.sql
  apply 0009  0009-two-factor-login.sql
migrate.py: 9 migration(s) applied, database at data/dev.sqlite
setup complete
Next: run ./script/start, then open http://127.0.0.1:8080/healthz - it should answer {"status":"ok"}.
(For demo data and a dispatcher account instead, run ./script/bootstrap.)
(exit 0, 11 s)

### [01:27:15 +28s] setup a second time (safe to repeat)
$ ./script/setup | tail -4
[notice] A new release of pip is available: 26.2.2 -> 26.3
[notice] To update, run: /root/disaster-response-coordination/.venv/bin/python -m pip install --upgrade pip
migrate.py: 0 migration(s) applied, database at data/dev.sqlite
setup complete
Next: run ./script/start, then open http://127.0.0.1:8080/healthz - it should answer {"status":"ok"}.
(For demo data and a dispatcher account instead, run ./script/bootstrap.)
(exit 0, 3 s)

### [01:27:18 +31s] README section 6: ./script/seed
$ ./script/seed | tail -2
migrate.py: 0 migration(s) applied, database at data/dev.sqlite
seed complete
(exit 0, 0 s)

### [01:27:18 +31s] README section 6: ./script/enrol (secrets hidden)
$ ./script/enrol | sed -E 's/(Password|Phone setup key|Or open this link).*/\1: [hidden]/'
Account ready: demo-dispatcher (dispatcher) in data/dev.sqlite
  Password: [hidden]
  Phone setup key: [hidden]
  Or open this link: [hidden]
Then start the app with ./script/start and sign in at http://127.0.0.1:8080/login
(exit 0, 0 s)

### [01:27:18 +31s] production mode refuses to start without its required settings (SESSION_SIGNER unset)
$ env -u SESSION_SIGNER ./script/start 2>&1 | tail -3
  File "/root/disaster-response-coordination/src/config.py", line 39, in validate
    raise ConfigError("Configuration error: " + "; ".join(problems) + ". See .env.example for each setting.")
src.config.ConfigError: Configuration error: missing required setting(s) with APP_ENV=production: SESSION_SIGNER. See .env.example for each setting.
(exit 0, 0 s)

### [01:27:19 +32s] the new deployment (v1.0.0-rehearsal, production mode): health check
$ curl -s -w '\nHTTP %{http_code}\n' http://127.0.0.1:8080/healthz; git describe --tags
{"status":"ok"}
HTTP 200
v1.0.0-rehearsal
(exit 0, 0 s)

new deployment, sign in with password and phone code: HTTP 303

### [01:27:19 +32s] smoke test of the new deployment
$ .venv/bin/python tools/smoke_remote.py http://127.0.0.1:8080
Host-name check skipped (pass --check-host to run it against 127.0.0.1 or localhost)
PASS all smoke checks against http://127.0.0.1:8080
(exit 0, 0 s)

======== ROLLBACK REHEARSAL (runbook section 9) ========
rollback clock starts: 01:27:19 UTC

### [01:27:19 +32s] 1. record where you are
$ git describe --tags
v1.0.0-rehearsal
(exit 0, 0 s)

### [01:27:20 +33s] 2. stop the app, confirm nothing answers
$ curl -s -m 3 http://127.0.0.1:8080/healthz; echo "curl exit: $?"
curl exit: 7
(exit 0, 0 s)

### [01:27:20 +33s] 3. back up the database
$ cp data/dev.sqlite data/dev.sqlite.before-rollback && ls -l data/ | tail -3
total 372
-rw-r--r-- 1 root root 188416 Nov 30 01:27 dev.sqlite
-rw-r--r-- 1 root root 188416 Nov 30 01:27 dev.sqlite.before-rollback
(exit 0, 0 s)

### [01:27:20 +33s] 4. working tree clean
$ git status --porcelain; echo "changed tracked files: $(git status --porcelain | grep -vc '^??')"
?? data/
changed tracked files: 0
(exit 0, 1 s)

### [01:27:21 +34s] 5. move to the older tag
$ git checkout -q v0.9.0-rc.2 && git describe --tags
v0.9.0-rc.2
(exit 0, 0 s)

### [01:27:21 +34s] 6. re-run setup (older pinned packages, migrations)
$ ./script/setup
  skip  0007  0007-incident-versions.sql (already applied)
  skip  0008  0008-unit-status-broadcast.sql (already applied)
  skip  0009  0009-two-factor-login.sql (already applied)
migrate.py: 0 migration(s) applied, database at data/dev.sqlite
setup complete
(exit 0, 3 s)

### [01:27:25 +38s] 7. start and health check
$ curl -s -w '\nHTTP %{http_code}\n' http://127.0.0.1:8080/healthz; git describe --tags
{"status":"ok"}
HTTP 200
v0.9.0-rc.2
(exit 0, 0 s)

ROLLBACK DONE (steps 1-7): 6 s
data hazard check: an account that signed in on the newer code, on the older code: HTTP 401   (expect HTTP 401: scrypt-only)
--- step 8: fix with a re-enrolment on the older code ---
after re-enrol on the older code, sign in: HTTP 303   (expect a redirect, not 401)
ROLLBACK INCLUDING THE ACCOUNT FIX: 6 s
--- step 9: roll forward ---

### [01:27:26 +39s] 9a. checkout the newer tag
$ git checkout -q v1.0.0-rehearsal && git describe --tags
v1.0.0-rehearsal
(exit 0, 0 s)

### [01:27:26 +39s] 9b. setup
$ ./script/setup
setup complete
Next: run ./script/start, then open http://127.0.0.1:8080/healthz - it should answer {"status":"ok"}.
(For demo data and a dispatcher account instead, run ./script/bootstrap.)
(exit 0, 4 s)

### [01:27:31 +44s] 9c. health check on the newer code
$ curl -s -w '\nHTTP %{http_code}\n' http://127.0.0.1:8080/healthz
{"status":"ok"}
HTTP 200
(exit 0, 0 s)
sign in on the newer code with the scrypt-hash account (upgrades to Argon2id): HTTP 303
ROLL FORWARD TOTAL: 6 s; whole rehearsal: 12 s

End (UTC): 2026-11-30T01:27:32Z; container total 45 s
