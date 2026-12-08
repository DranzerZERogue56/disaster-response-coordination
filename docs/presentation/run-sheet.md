# Run sheet: 30-minute capstone talk

The contract with the clock. Planned total **29:00**, one minute under the 30:00 ceiling. Questions get **3:00**, the live demo gets **6:00** (cap 7:00), the deck has **18 slides** (cap 22). Every section has a KEEP or CUT marker; when behind, cut in the order given at the bottom.

Decisions behind these numbers were made by the author on 2026-12-02 (total 29:00; questions 3:00; demo 6:00; evidence 4:00; template cut order; 18 slides). Nothing below has been rehearsed yet; actual times go in `rehearsal-log.csv`.

| # | Section | Min | Cum | Slides | Key line (say this even if behind) | Behind? |
|---|---|---:|---:|---|---|---|
| 1 | Hook + what it is | 1.5 | 1:30 | 1-2 | This helps a dispatcher choose which crew to send, and nothing goes out until the dispatcher says yes. | KEEP |
| 2 | Problem + user | 3.0 | 4:30 | 3 | A dispatcher has to match crews to reports fast, and one double-booked crew costs minutes. | KEEP |
| 3 | Scope: committed vs. cut | 2.5 | 7:00 | 4 | Thirty-one Musts, twenty-nine verified, and the two I could not verify are on slide 12. | KEEP |
| 4 | Architecture picture | 3.0 | 10:00 | 5 | The database enforces the rules too, so even a bug in my code cannot double-book a crew. | KEEP |
| 5 | The two decisions that mattered | 3.0 | 13:00 | 6-7 | I chose SQLite for a quick install and phone codes for a sign-in that works offline, and each one had a cost. | CUT one |
| 6 | Live demo | 6.0 | 19:00 | 8 | In six steps you will see a sign-in, a held proposal, an approval, and the system refusing to double-book. | KEEP |
| 7 | Evidence: tests, defects, measured number | 4.0 | 23:00 | 9-11 | Forty-five defects found, forty-one fixed, and the worst one still open is that nothing is sent to a responder. | KEEP |
| 8 | What did not get done | 1.5 | 24:30 | 12 | I did not verify the GPU targets, build real notifications, or give field callers a key. | KEEP |
| 9 | Lessons / next 240 hours | 1.5 | 26:00 | 13 | With 240 more hours I would put more rules where code cannot skip them. | CUT |
| 10 | Questions | 3.0 | 29:00 | 14 (+ back-pocket 15-18) | I will take questions now, and where I do not know, I will say so. | KEEP |
| | **Total** | **29.0** | **29:00** | 18 | | |

## Slide plan (18 slides)

1. Title (with the one-sentence description under it, if it fits)
2. What it does, in 25 words or fewer
3. The user and the problem
4. Scope: the number of Must requirements, what was committed, what was cut
5. Architecture: one diagram from `docs/architecture.md`
6. Decision 1 (an ADR, the rejected alternative, the deciding constraint, the cost)
7. Decision 2 (same four parts)
8. Demo slide (black or a still frame; the demo runs in a browser or terminal opened beforehand)
9. Evidence 1: tests
10. Evidence 2: defects
11. Evidence 3: one measured non-functional number, with method and date
12. What did not get done (up to three items)
13. Lessons / next 240 hours
14. Questions
15-18. Back-pocket slides, not shown unless asked (their numbers go in `qa-prep.md`)

The first three content slides after the title (2, 3, 4) are the problem, the users and the scope, as the milestone rubric requires.

## Rules for this sheet

- Ten sections. Do not add an eleventh; cut instead.
- Every section gets a key line: the one sentence to say even if behind. These are the author's own sentences.
- Questions get at least 3:00. The demo is at most 7:00. The total is at most 30:00.

## If running behind, cut in this order

1. Section 9, Lessons / next 240 hours (marked CUT).
2. One of the two decisions in section 5 (the author picks which one in advance; **not yet chosen**).
3. Nothing else is cut. Everything else is KEEP.

## Status

Written 2026-12-02 from the author's answers; the ten key lines were chosen by the author on 2026-12-06 from three candidates each (he may edit any of them). Open items: which decision is cut first (default: slide 7, the sign-in), and the slide numbers if the deck outline changes.
