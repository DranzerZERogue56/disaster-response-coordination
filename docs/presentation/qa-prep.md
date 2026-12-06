# Q&A preparation

Ten questions the committee is likely to ask, a one-sentence answer to each, and the slide or file that backs it. **The questions were chosen with the author (emphasis: safety and limits; tone: adversarial; three required topics included).** **The answers are drafts written by the assistant from facts in the repository; the author edits each into his own voice and confirms every claim before the talk.** The assistant may not be consulted during the talk or the Q&A. Back-pocket slides are 15 to 18 of `deck.pdf`.

| # | Question (as asked) | One-sentence answer (draft, to be confirmed by the author) | Evidence pointer |
|---|---|---|---|
| 1 | Why should we trust a life-safety tool with no real users and a small local model? | You should not trust it as a real dispatch system yet: it is a design where a person decides and the database refuses unsafe assignments, with evidence that it behaves safely, and real users and a larger model would be the next test. | Slides 13, 15; `docs/architecture.md` section 0 |
| 2 | A real model scored an almost empty report at exactly 75, the auto-dispatch bar. Why would we believe any confidence number you show? | I do not trust it by itself: I logged and fixed that as DEF-029, real-model answers now need 85 before a unit goes out without a person, and a Severe report always waits. | Slide 15; `docs/defect-log.md` DEF-029; `src/decide_proposal/service.py` |
| 3 | Your 94 percent verified is padded: two of 31 Must requirements are unverified. | The two are the latency targets written for a 24 GB GPU I did not have; I measured a small model on a laptop (p95 1.2 s) but report them as unverified and list them as not done. | Slides 4, 12; `docs/test-results.md`; `docs/performance.md` |
| 4 | SQLite allows one writer. What happens with twenty dispatchers? | This release is a single-station tool: one SQLite file allows one writer at a time, and the move to a server database (ADR 0010, MongoDB) is decided but not built. | Slides 6, 16; `docs/adr/0002-choose-the-data-store.md`, `docs/adr/0010-move-to-mongodb-behind-a-data-access-layer.md` |
| 5 | If the classifier calls a Severe report Moderate at confidence 80, a unit goes out with no person. How is that safe? | That is a real gap: the safety rule trusts the classifier's severity label, and I have not measured how often it is wrong, so today the protection is that anything unsure or labelled Severe goes to a person. | Slide 15; `docs/requirements.md` FR-AGENT-03 |
| 6 | Isn't this just a demo, since nothing is actually sent to a responder? | Yes, approving only records a notification row: that is DEF-017, the worst open defect, and a real channel is an estimated 8 to 16 hours of work. | Slide 12; `docs/presentation/not-done.md` |
| 7 | What did an AI assistant actually contribute to this project? | An assistant drafted code, tests and documents under my direction, and I decided, reviewed and verified them; every use is logged in `docs/ai-usage.md`. | `docs/ai-usage.md` |
| 8 | Your hosted demo has a login but no HTTPS design of your own. Is that acceptable? | The host ends HTTPS in front of the app and my production cookie is Secure-only, but my own HTTPS design is deferred (CR-013), which I list as a known issue. | Slide 17; `docs/deployment.md`; `CHANGELOG.md` |
| 9 | A count of 936 tests proves nothing. What do they prove? | The count matters less than the rule: every fixed defect has a test that failed before the fix (44 of 44), and 29 of the 31 Must requirements are verified through their written acceptance criteria. | Slide 9; `docs/regression-proof.md`; `docs/test-results.md` |
| 10 | If you had 240 more hours, what would you do first? | Build the real notification channel and a service key for field callers, because those are the two open S3 defects. | Slide 12; `docs/presentation/not-done.md` |

## Notes for the author

- Each answer is one sentence so it can be said in about ten seconds; the second sentence, if asked, comes from the file in the last column.
- Questions 2, 4 and 3 are the three topics you required. Question 1 is the hardest one, with the stance you chose: concede and scope it.
- Numbers to re-check before the talk: the p95 of 1.2 s (`docs/performance.md`, row 1), 44 of 44 (`docs/regression-proof.md`), 936 (replaced by the final count in `docs/test-results.md`).
- Question 5 states a gap the repository does not measure. If you would rather not say "I have not measured how often it is wrong", say what you did measure instead and name the file.
