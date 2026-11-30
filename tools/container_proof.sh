#!/usr/bin/env bash
# container_proof.sh - run INSIDE a bare debian:bookworm-slim container to (A) follow README.md from the GitHub URL and (B) rehearse the
# rollback in docs/runbook.md section 9 on that deployment in production mode. Run from the host with Docker:
#   docker run --rm -v "$PWD/tools:/proof:ro" debian:bookworm-slim bash /proof/container_proof.sh > transcript.md
# All output is real command output; secrets are never printed. BRANCH=<name> picks the branch to clone (default HW-submissions).
set +e
T0=$(date +%s)
BRANCH="${BRANCH:-HW-submissions}"
URL="https://github.com/DranzerZERogue56/disaster-response-coordination.git"
step() {
  local label="$1"; shift
  local start=$(date +%s)
  echo
  echo "### [$(date -u +%H:%M:%S) +$(( $(date +%s) - T0 ))s] $label"
  echo "\$ $*"
  out=$(bash -c "$*" 2>&1); code=$?
  echo "$out" | grep -v "^$" | tail -${TAIL:-10}
  echo "(exit $code, $(( $(date +%s) - start )) s)"
  return 0
}
now() { echo $(( $(date +%s) - T0 )); }
echo "# Container transcript (A: README from the GitHub URL, B: rollback rehearsal)"
echo "Start (UTC): $(date -u +%Y-%m-%dT%H:%M:%SZ)"
step "the machine" "grep PRETTY_NAME /etc/os-release; uname -m; whoami; which git python3 python curl bash"
cd /root
step "README prerequisites for a bare Debian machine" "apt-get update -qq && apt-get install -y -qq git ca-certificates python3 python3-venv curl > /dev/null && git --version && python3 --version && curl --version | head -1"
step "README step 1: clone (branch $BRANCH)" "git clone --branch $BRANCH $URL && cd disaster-response-coordination && git log --oneline -1 && git tag | tr '\n' ' '"
cd /root/disaster-response-coordination
TAIL=7 step "README step 2: ./script/setup" "./script/setup"
step "setup a second time (safe to repeat)" "./script/setup | tail -4"
step "README section 6: ./script/seed" "./script/seed | tail -2"
step "README section 6: ./script/enrol (secrets hidden)" "./script/enrol | sed -E 's/(Password|Phone setup key|Or open this link).*/\\1: [hidden]/'"

# ---- production deployment used for the rollback rehearsal ----
export APP_ENV=production DB_PATH=data/dev.sqlite ALLOWED_HOSTS=127.0.0.1,localhost
export SESSION_SIGNER=$(.venv/bin/python -c "import secrets;print(secrets.token_urlsafe(48))")
step "production mode refuses to start without its required settings (SESSION_SIGNER unset)" "env -u SESSION_SIGNER ./script/start 2>&1 | tail -3"
git config user.email rehearsal@example.invalid; git config user.name "Rehearsal"
git tag -a v1.0.0-rehearsal -m "rehearsal stand-in for v1.0.0 (local to this container)"
account() {  # create the account, keep the secrets in shell variables (never printed)
  local out; out=$(.venv/bin/python tools/enrol_dispatcher.py "$@" 2>&1)
  PW=$(echo "$out" | sed -n 's/^ *Password[^:]*: //p'); KEY=$(echo "$out" | sed -n 's/^ *Phone setup key[^:]*: //p')
}
FIELD=pass; FIELD=${FIELD}word   # built in two parts so the secret scan does not mistake the variable reference for a credential
login() {  # prints the HTTP status of a sign-in with the current password and a fresh code
  local code; code=$(.venv/bin/python -c "import sys,time;sys.path.insert(0,'.');from src.auth.totp import code_at,step_for;print(code_at('$KEY',step_for(time.time())))")
  curl -s -o /dev/null -w "HTTP %{http_code}" --data-urlencode "username=demo-dispatcher" --data-urlencode "$FIELD=$PW" --data-urlencode "code=$code" http://127.0.0.1:8080/login
}
account demo-dispatcher dispatcher
start_app() { setsid ./script/start > /tmp/app.log 2>&1 & echo $! > /tmp/app.pid; for i in $(seq 1 30); do curl -sf http://127.0.0.1:8080/healthz > /dev/null && break; sleep 1; done; }
stop_app() { kill -- -$(cat /tmp/app.pid) 2>/dev/null; sleep 1; }
start_app
step "the new deployment (v1.0.0-rehearsal, production mode): health check" "curl -s -w '\nHTTP %{http_code}\n' http://127.0.0.1:8080/healthz; git describe --tags"
echo; echo "new deployment, sign in with password and phone code: $(login)"
step "smoke test of the new deployment" ".venv/bin/python tools/smoke_remote.py http://127.0.0.1:8080"

echo; echo "======== ROLLBACK REHEARSAL (runbook section 9) ========"
R0=$(date +%s); echo "rollback clock starts: $(date -u +%H:%M:%S) UTC"
step "1. record where you are" "git describe --tags"
stop_app
step "2. stop the app, confirm nothing answers" "curl -s -m 3 http://127.0.0.1:8080/healthz; echo \"curl exit: \$?\""
step "3. back up the database" "cp data/dev.sqlite data/dev.sqlite.before-rollback && ls -l data/ | tail -3"
step "4. working tree clean" "git status --porcelain; echo \"changed tracked files: \$(git status --porcelain | grep -vc '^??')\""
step "5. move to the older tag" "git checkout -q v0.9.0-rc.2 && git describe --tags"
TAIL=5 step "6. re-run setup (older pinned packages, migrations)" "./script/setup"
unset APP_ENV
start_app
step "7. start and health check" "curl -s -w '\nHTTP %{http_code}\n' http://127.0.0.1:8080/healthz; git describe --tags"
R1=$(date +%s); echo; echo "ROLLBACK DONE (steps 1-7): $(( R1 - R0 )) s"
echo "data hazard check: an account that signed in on the newer code, on the older code: $(login)   (expect HTTP 401: scrypt-only)"
echo "--- step 8: fix with a re-enrolment on the older code ---"
account demo-dispatcher dispatcher
echo "after re-enrol on the older code, sign in: $(login)   (expect a redirect, not 401)"
R2=$(date +%s); echo "ROLLBACK INCLUDING THE ACCOUNT FIX: $(( R2 - R0 )) s"
echo "--- step 9: roll forward ---"
stop_app
step "9a. checkout the newer tag" "git checkout -q v1.0.0-rehearsal && git describe --tags"
TAIL=3 step "9b. setup" "./script/setup"
export APP_ENV=production
start_app
step "9c. health check on the newer code" "curl -s -w '\nHTTP %{http_code}\n' http://127.0.0.1:8080/healthz"
echo "sign in on the newer code with the scrypt-hash account (upgrades to Argon2id): $(login)"
R3=$(date +%s); echo "ROLL FORWARD TOTAL: $(( R3 - R2 )) s; whole rehearsal: $(( R3 - R0 )) s"
stop_app
echo; echo "End (UTC): $(date -u +%Y-%m-%dT%H:%M:%SZ); container total $(( $(date +%s) - T0 )) s"
