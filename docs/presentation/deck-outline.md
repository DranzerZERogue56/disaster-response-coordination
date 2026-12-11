# Deck outline

Slide-by-slide plan for `deck.pdf` (18 slides; the cap is 22). The editable source is `deck-src/slides.html` and `deck-src/style.css`; every figure comes from `deck-src/numbers.json` or from the file named in the Source column. Rebuild with `python tools/build_deck.py` (it fails if a slide has text under 24 pt, overflows its page, or the deck passes 22 slides). Screenshots: `python tools/make_deck_screens.py`. Choices behind the deck were made by the author on 2026-12-05 and 2026-12-06: HTML slides, dark theme, ADR 0002 and ADR 0008 as the two decisions, the dispatcher as the user, the 8-box component diagram, the Must count as the scope numbers, about 25 words per slide, screenshots from the seeded app.

| # | Run-sheet section | What the slide says | Source artifact | Words to say (the idea, not a script) |
|---|---|---|---|---|
| 1 | 1 Hook | Title, name, course, release | `LICENSE`, git tag `v1.0.0` | Introduce the project in one breath |
| 2 | 1 Hook | The one-liner (22 words) | `docs/presentation/one-liner.md` | Read it once, then say it again in your own words |
| 3 | 2 Problem + user | Who: a dispatcher at a small emergency desk. Problem: reports pile up and crews get double-booked. Real users so far: me, my tester, the committee | `docs/charter.md` (unfilled scaffold, so the wording is the author's); `docs/clean-machine-test.md` | The honest version of "who uses it" |
| 4 | 3 Scope | 31 Must requirements, 29 verified, 2 not verified (both need a GPU) | `docs/test-results.md` (the four coverage numbers), `docs/requirements.md` | Point forward: the two are on slide 12 |
| 5 | 4 Architecture | Browser, Web UI, Intake, Classify, Decide, Unit registry, Notify, and SQLite that stores everything and enforces the rules | `docs/architecture.md` section 0 | Walk the arrows: a report enters, is classified, the Decide step applies the safety rule, the Unit registry reserves a unit for four minutes, Notify records a row, SQLite also refuses unsafe states |
| 6 | 5 Decisions | ADR 0002: chose SQLite, rejected PostgreSQL; constraint: install with no server in under five minutes; cost: one writer, 11 triggers to rebuild | `docs/adr/0002-choose-the-data-store.md`; the 11 triggers in `migrations/*.sql` | Name the cost out loud |
| 7 | 5 Decisions | ADR 0008: chose a password plus a phone code, rejected a password alone and texted or emailed codes; constraint: no outside services; cost: a phone, a setup, no HTTPS of its own yet | `docs/adr/0008-two-factor-sign-in-with-time-based-codes.md`; `CHANGELOG.md` (CR-013) | Cut this slide first if behind (the run sheet) |
| 8 | 6 Live demo | A still of the console; the address of the hosted site | `docs/presentation/demo-script.md`, `deck-src/img/console-waiting.png` | Switch to the browser opened beforehand |
| 9 | 7 Evidence | 980 tests, 96.26% coverage, 29 of 31 Musts verified, green CI, and what is not tested | `docs/test-results.md` (2026-12-10, commit `2fe2f7f`); CI at the `v1.0.0` tag | Say what is NOT tested before anyone asks |
| 10 | 7 Evidence | 45 defects: 41 fixed, 3 open, 1 will not fix; S2 11, S3 21, S4 13; worst open DEF-017 | `docs/defect-log.md` | The worst open defect is the one that matters |
| 11 | 7 Evidence | A dead node is detected in 21 s against a 30 s target; 20 real processes, p95 20.99 s | `docs/performance.md` row 2; `docs/evidence/m12-rel01-20-trials.txt`; measured 2026-11-15 | Name the method and the date |
| 12 | 8 Not done | Three items with ID, blocker, hours | `docs/presentation/not-done.md` | Blockers, not excuses; the hours are estimates |
| 13 | 9 Lessons | A hard rule beats a promise: the database refuses an unsafe assignment even if the code is wrong | `migrations/*.sql`; the author's lesson (his words to confirm) | One lesson, one sentence |
| 14 | 10 Questions | Questions; the repository address and the demo address | `README.md` | Leave this up during Q&A |
| 15 | Back-pocket | The safety rule: a person decides under 75 (85 for a real model) or at Severe/Critical | `src/decide_proposal/service.py`, FR-AGENT-03, DEF-029 | For Q&A questions 1, 2 and 5 |
| 16 | Back-pocket | Rules the database enforces, with the refusal banner | `migrations/*.sql`, `deck-src/img/console-refused.png` | For Q&A question 4 |
| 17 | Back-pocket | Security work: audits, Argon2id, history secret scan, tests that failed first | `docs/security-review.md`, `docs/regression-proof.md` | For Q&A questions 8 and 9 |
| 18 | Back-pocket | Proven elsewhere: bare container 15 s, GitHub runner 7 s, rollback 6 s | `docs/deployment.md`, `docs/evidence/m14-container-proof-and-rollback.md` | For a question on reproducibility |

## Items the author must still decide or confirm

- The wording of slides 3 and 13 (they are drafts of the author's own claims).
- Which decision slide is cut first if the talk runs behind (the run sheet says "cut one"; slide 7 is the default).
- Whether the "real users so far" line on slide 3 says what you want it to say.
