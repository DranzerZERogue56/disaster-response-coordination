#!/usr/bin/env python3
"""CI secrets check (Milestone 9 Medium tier: "automate the boring check").

Scans every tracked file for the same secret-shape patterns used in the
one-time full-history audit (docs/skeleton-trace.md). Fails the build if
a tracked file matches — this is the check that never gets tired.
"""
import re
import subprocess
import sys
from exe import path_of

PATTERN = re.compile(
    r"(api[_-]?key|secret[_-]?key|password\s*=|AKIA[0-9A-Z]{16}"
    r"|-----BEGIN (RSA|OPENSSH|PGP) PRIVATE KEY-----"
    r"|token\s*=\s*['\"][A-Za-z0-9_\-]{10,}"
    r"|ghp_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9]{20,})",
    re.IGNORECASE,
)

# The same shapes, one name each, so --history can say which rule fired without printing the match.
RULES = (
    ("api-key-name", re.compile(r"api[_-]?key", re.IGNORECASE)),
    ("secret-key-name", re.compile(r"secret[_-]?key", re.IGNORECASE)),
    ("password-assignment", re.compile(r"password\s*=", re.IGNORECASE)),
    ("aws-access-key", re.compile(r"AKIA[0-9A-Z]{16}", re.IGNORECASE)),
    ("private-key-block", re.compile(r"-----BEGIN (RSA|OPENSSH|PGP) PRIVATE KEY-----", re.IGNORECASE)),
    ("token-assignment", re.compile(r"token\s*=\s*['\"][A-Za-z0-9_\-]{10,}", re.IGNORECASE)),
    ("github-token", re.compile(r"ghp_[A-Za-z0-9]{20,}", re.IGNORECASE)),
    ("sk-key", re.compile(r"sk-[A-Za-z0-9]{20,}", re.IGNORECASE)),
)

# Known-safe matches: column names, not secrets.
ALLOWLIST = ("password_hash", "password_salt")


# Reviewed false positives in the git history, by (commit prefix, file, line): each is a variable or setting NAME in
# code or prose, not a value (checked 2026-11-29 by reading the line, with any value masked). History is not rewritten,
# so these stay in the log; a new match anywhere else still fails.
HISTORY_ACCEPTED = (
    ("43b3b79", "docs/flask-template-audit.md", 19),   # prose naming Flask SECRET_KEY_FALLBACKS
    ("666cde8", "src/auth/passwords.py", 20),          # `password == ""` check
    ("666cde8", "src/auth/service.py", 47),            # `password = new_one_time_password()`
    ("feeb29e", "docs/security-review-facts.md", 106), # prose: "SECRET_KEY is not set"
    ("cda1105", "tools/container_proof.sh", 46),      # a curl option that names the shell variable holding a throwaway password; the value is never in the file
)


def tracked_files():
    out = subprocess.run(
        [path_of("git"), "ls-files"], capture_output=True, text=True, check=True
    )
    return [line for line in out.stdout.splitlines() if line]


def rule_name(line):
    for name, rule in RULES:
        if rule.search(line):
            return name
    return "secret-pattern"


def history_hits(cwd=None):
    """Every ADDED line in every commit reachable from any ref, as (short hash, file, line number, rule name).
    The matched text is never returned, so it cannot be printed."""
    proc = subprocess.Popen(
        [path_of("git"), "-c", "core.quotepath=off", "log", "-p", "--all", "--no-color", "--unified=0",
         "--format=%x01%h"],
        cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, encoding="utf-8", errors="replace",
    )
    hits, seen = [], set()
    commit = path = ""
    lineno = 0
    for raw in proc.stdout:
        line = raw.rstrip("\n")
        if line.startswith("\x01"):
            commit, path = line[1:], ""
        elif line.startswith("+++ "):
            path = line[6:] if line.startswith("+++ b/") else ""
        elif line.startswith("@@"):
            match = re.search(r"\+(\d+)", line)
            lineno = int(match.group(1)) if match else 0
        elif line.startswith("+") and path:
            if path != "tools/secrets_scan.py" and not any(a in line for a in ALLOWLIST) and PATTERN.search(line):
                key = (commit, path, lineno, rule_name(line))
                if key not in seen:
                    seen.add(key)
                    hits.append(key)
            lineno += 1
    error = proc.stderr.read()
    if proc.wait() != 0:
        sys.exit("secrets history scan could not read the git history: " + error.strip())
    return hits


def main_history():
    found = history_hits()
    hits = [h for h in found if not any(h[0].startswith(c[:7]) and h[1] == f and h[2] == n for c, f, n in HISTORY_ACCEPTED)]
    if hits:
        print("SECRETS HISTORY CHECK FAILED: %d added line(s) match a secret pattern (values are never printed):" % len(hits))
        for commit, path, lineno, rule in hits:
            print(f"  commit {commit}  {path}:{lineno}  rule {rule}")
        sys.exit(1)
    print("secrets check: 0 unreviewed matches in the added lines of the full git history (all refs); "
          "%d reviewed false positive(s) skipped" % (len(found) - len(hits)))


def main():
    if "--history" in sys.argv[1:]:
        main_history()
        return
    hits = []
    for path in tracked_files():
        if path == "tools/secrets_scan.py":
            continue  # this file necessarily contains the pattern itself
        try:
            with open(path, encoding="utf-8") as f:
                for lineno, line in enumerate(f, start=1):
                    if any(allowed in line for allowed in ALLOWLIST):
                        continue
                    if PATTERN.search(line):
                        hits.append(f"{path}:{lineno}: {line.strip()}")
        except (UnicodeDecodeError, IsADirectoryError, FileNotFoundError):
            continue

    if hits:
        print("SECRETS CHECK FAILED:")
        for hit in hits:
            print(" ", hit)
        sys.exit(1)

    print("secrets check: 0 matches across %d tracked files" % len(tracked_files()))


if __name__ == "__main__":
    main()
