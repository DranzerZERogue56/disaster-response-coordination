# Secret scanning and rotation procedure

Every credential this project uses, who owns it, how it is checked for leaks, and how to replace it. Written 2026-11-29. A step marked **UNVERIFIED** has not been run by anyone yet.

**Owner of every item below: Ben (Dranzer Rogue), the author.** After handoff, the owner is whoever `docs/handoff.md` section 3 names.

## What is scanned, and when

| Check | What it covers | When it runs | Result (2026-11-29, updated 2026-12-07 where noted) |
|---|---|---|---|
| `script/secrets-check` (`tools/secrets_scan.py`) | every tracked file | every push and pull request in CI, and in `./script/test` | 0 matches across 357 tracked files |
| `python tools/secrets_scan.py --history` | every added line in the whole git history, all refs; never prints a matched value | every push and pull request in CI | 0 unreviewed matches; 5 reviewed false positives (listed in `HISTORY_ACCEPTED` in the tool, each a variable name or prose, no value) |
| GitHub secret scanning and push protection | what GitHub's own pattern service knows | repository setting | Secret scanning was **disabled** on 2026-11-29 and is **enabled** (checked with the GitHub API on 2026-12-07). Push protection was switched on by the author on 2026-12-07 and shows **enabled** in the same check. Both are repository settings (free on a public repository); a person with admin rights must turn them on again if a repository is transferred or recreated |
| Dependabot security updates | vulnerable dependencies | repository setting | Disabled as a setting; the weekly Dependabot version updates and the CI `pip-audit` job do run |

## The credentials

| Credential | Where it lives | Who holds it | Rotate when | How to rotate | How to verify |
|---|---|---|---|---|---|
| Dispatcher password and phone setup key | the `dispatcher_accounts` table: password as an Argon2id hash, phone key as the TOTP secret. Shown once at enrolment, never stored in a file | the dispatcher, on their own phone | a phone is lost, a person leaves, or exposure is suspected | `./script/enrol <username> dispatcher` creates a new password and phone key; the old ones stop working. Recorded run: `docs/evidence/m14-container-proof-and-rollback.md` (an account re-enrolled and signed in again) | sign in with the new password and code; the old password is refused |
| `SESSION_SIGNER` (production setting) | an environment variable on the host; `.env` is git-ignored | the host's owner | on suspicion, when a person with host access leaves, or every 90 days (proposed, the owner decides) | generate a new value with `python -c "import secrets;print(secrets.token_urlsafe(48))"`, set it on the host, restart the app. Every signed-in session ends | the app starts (it refuses a signer under 32 characters); everyone signs in again. **UNVERIFIED** on a hosted deployment |
| `BANNER_SIGNER` (optional setting) | an environment variable, optional; random at every start if unset | n/a | never needs a rotation when left unset | leave it unset | n/a |
| GitHub release publishing | the workflow's built-in `GITHUB_TOKEN`: short-lived, created per run, nothing stored | GitHub | automatic | none to do | `docs/release-checklist.md` |
| The author's GitHub account (push access) | the author's own machine and GitHub account; not in this repository | the author | per GitHub's guidance, and on any suspicion | GitHub Settings; revoke and re-issue tokens and keys | **UNVERIFIED**: not part of this project's tests |
| Hosting account (if a hosted deployment is made) | the host's own settings (for example a PythonAnywhere account) | the author | on suspicion | the host's account settings; also rotate `SESSION_SIGNER` | **UNVERIFIED** |
| The model server (Ollama) | none: it needs no key and listens only on this machine | n/a | n/a | n/a | n/a |

## If a credential may have been exposed

1. Rotate it first (the row above), investigate second.
2. For a dispatcher account, read that person's rows in the `auth_events` table (`python tools/dbq.py "SELECT * FROM auth_events WHERE username = 'NAME'"`) for sign-ins you do not recognise. **UNVERIFIED**: the exact query has not been run against a real incident.
3. If a secret was committed to git, rotating it is the fix; rewriting history is not (the commit may already be copied elsewhere). Record it in the rotation log below.
4. Run `python tools/secrets_scan.py --history` and expect the new finding; do not add it to `HISTORY_ACCEPTED` unless the line is read and is not a credential.

## Rotation log

| Date | What | Why | Who | Result |
|---|---|---|---|---|
| 2026-11-29 | history and tree scans (see above) | Milestone 14 | assistant, at the author's request | no credential found in the tree or in history; nothing needed rotating |

A real rotation gets a row here with its date and owner; none has been needed so far.
