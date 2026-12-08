# Talking points, one entry per slide

**Drafts written by the assistant on 2026-12-06 from facts in the repository; the author edits every line into his own voice and confirms each claim.** The presenter dashboard (`python tools/presenter_dashboard.py`) shows the entry for the slide on screen. Each bullet that carries a fact names where it came from in brackets. The assistant may not be consulted during the talk.

## Slide 1: Title
- Say your name, the course (CSC 4950 Capstone) and that this is release v1.0.0, the tag on GitHub.
- Open with the first key line: what it helps a dispatcher do and that nothing is sent until the dispatcher says yes.

## Slide 2: What it does
- Read the sentence once, slowly, then say it again in your own words.
- Land the idea: the software suggests, a person decides. [`one-liner.md`]
- If you have tested it on a stranger by now, say what they told you it was for. [`one-liner.md` table]

## Slide 3: The user and the problem
- The designed-for user is a dispatcher at a small emergency desk. [your wording; `docs/charter.md` was never filled in]
- The problem is simple to say: reports pile up and a crew gets sent twice. Point forward: the database prevents that (slide 5).
- Be straight about users: the only real users so far are you, your tester Luke and the committee. [`docs/clean-machine-test.md`]

## Slide 4: Scope
- 44 requirements in all; 31 are Must; 29 of those 31 are verified. [`docs/test-results.md`]
- "Verified" means every written acceptance criterion has a passing test, not just that something runs.
- The two not verified are the GPU-target latency requirements (FR-INFER-02, NFR-PERF-01). Say they come back on slide 12.

## Slide 5: Architecture
- Walk the arrows in order: a report enters through the web page or intake; Intake validates it and stamps it in UTC (and queues it if the connection is down); Classify asks the model chain (a local model if enabled, then a smaller one, then the rules stand-in); Decide applies the safety rule; the Unit registry reserves a unit for four minutes; Notify records a row. [`docs/architecture.md` section 0]
- The safety rule: a person decides if confidence is under 75 (85 for a real model) or the incident is Severe or Critical. [FR-AGENT-03, DEF-029]
- SQLite is not just storage: 11 triggers refuse unsafe states, for example a unit cannot be assigned unless its proposal is approved. [`migrations/*.sql`]

## Slide 6: Decision 1, the data store (ADR 0002)
- SQLite scored 4.40, PostgreSQL 3.30; PostgreSQL scored higher on concurrent writes at the reservation moment. [`docs/adr/0002-choose-the-data-store.md`]
- What decided it: no server to install, so a clean clone runs in minutes (NFR-MNT-01).
- The cost, said out loud: one writer at a time, and the 11 triggers would have to be rebuilt if the store moves. A move to MongoDB is decided in ADR 0010 but not built.

## Slide 7: Decision 2, the sign-in (ADR 0008)
- Options weighed: password alone, a time-based phone code (chosen), hardware keys, texted or emailed codes. [`docs/adr/0008-two-factor-sign-in-with-time-based-codes.md`]
- What decided it: no outside services (NFR-SEC-01), so it works offline. A code is accepted only once; five failures lock the account for 300 seconds.
- The cost: a phone and a one-time setup, and the app has no HTTPS design of its own; the host ends HTTPS and the production cookie is Secure-only. [CR-013, DEF-042]

## Slide 8: Live demo
- Switch to the browser you opened before the talk. The seed command runs first: the held proposals only live four minutes, so steps 2 to 5 must finish inside that. [`demo-script.md`]
- One retry per step, then the recording. Recording cut points: step 1 at 0:12, step 2 at 1:02, step 3 at 2:12, step 4 at 3:02, step 5 at 3:52, step 6 at 4:52.
- Name each requirement as it appears: FR-AUTH-01, FR-AGENT-03, FR-RES-01, FR-RES-03, FR-RES-02 and FR-AUDIT-02.

## Slide 9: Evidence 1, the tests
- 958 tests pass at 96.26% line coverage (the gate is 90%); 29 of 31 Musts verified. [`docs/test-results.md`, 2026-12-07]
- Every fixed defect has a test that failed before the fix: 44 of 44 by the automated proof, and the 45th (DEF-045) by hand on a clean machine. [`docs/regression-proof.md`, `docs/defect-log.md`]
- Say what is NOT tested before anyone asks: the two GPU Musts, real notifications, and the keyboard check was self-reported.

## Slide 10: Evidence 2, the defects
- 45 logged, 41 fixed, 3 open, 1 will-not-fix; by severity S2 11, S3 21, S4 13; no S1. [`docs/defect-log.md`]
- No S1 or S2 defect is still open. The worst open one is DEF-017: nothing is sent to a responder.

## Slide 11: Evidence 3, a measured number
- NFR-REL-01: a dead node is detected within 30 seconds of its missed heartbeat. Measured p50 20.74 s and p95 20.99 s over 20 trials, with 20 real processes killed together. [`docs/performance.md` row 2, measured 2026-11-15]
- Be exact about the margin: kill-to-alert was 29.06 s in every trial, under 30 by only 0.94 s; that figure includes up to one heartbeat interval before the miss.
- Name the method and the date; the target asked for 5 trials and 20 were run.

## Slide 12: What did not get done
- Three items, each with an ID, a blocker and an hour estimate. [`not-done.md`]
- FR-ALERT-01 / DEF-017: no channel chosen, no acknowledgement design (8 to 16 h). FR-INFER-02 and NFR-PERF-01: needed a 24 GB GPU you did not have (4 to 8 h once it exists). DEF-032: field callers cannot sign in, no key design (4 to 8 h).
- Say the hours are your estimates, not measurements.

## Slide 13: Lesson
- A hard rule beats a promise: the database refuses an unsafe assignment even if the code is wrong.
- One real example: a real model once scored an almost empty report 75, exactly the auto-dispatch bar (DEF-029), so the bar for a real model is now 85. [`docs/defect-log.md`]
- Next 240 hours: put more rules where code cannot skip them. (First thing to cut if you are behind.)

## Slide 14: Questions
- Say the closing sentence: you will take questions now, and where you do not know, you will say so.
- Leave this slide up. Use the back-pocket slides (15 to 18) only when asked. The ten prepared questions are in `qa-prep.md`.

## Slide 15: Back-pocket, the safety rule
- Confidence under 75 (85 for a real model) or Severe/Critical: a person decides. Only a proposal that clears both can go out without a person. [`src/decide_proposal/service.py`]
- For Q&A questions 1, 2 and 5. Be ready to say you have not measured how often the classifier mislabels severity.

## Slide 16: Back-pocket, rules the database enforces
- A unit is assigned only if its proposal is approved (checked on insert and on update); a proposal stays approved while its unit is assigned. [`migrations/*.sql`]
- The override, tiebreak, reconciliation and sign-in logs cannot be edited or deleted. Show the refusal banner: "Unit 1 is assigned (UNIT_ALREADY_RESERVED)".
- For Q&A question 4.

## Slide 17: Back-pocket, security work
- Audits of Python, Flask, passwords and CI: DEF-033 to DEF-044, each fixed with a test that failed first. [`docs/security-review.md`, `docs/regression-proof.md`]
- Argon2id passwords (DEF-040); production always enforces the sign-in (DEF-044, found by the smoke test on the live site); a secret scan of the whole git history in CI.
- For Q&A questions 8 and 9.

## Slide 18: Back-pocket, proven elsewhere
- A bare container reached a healthy app about 15 seconds after cloning (after installing git and Python); the GitHub runner's bootstrap took 7 seconds; the rollback to the older tag took 6 seconds. [`docs/deployment.md`, `docs/evidence/m14-container-proof-and-rollback.md`]
- The first runs found real faults (no git or Python in the image, `script/bootstrap` not executable: DEF-043), which is the point of running them.
