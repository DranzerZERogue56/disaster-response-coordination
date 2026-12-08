# Demo script

**Status: updated 2026-12-06.** The "Expect exactly this" column is copied from a real run of these six steps against a local copy of the app with the same seed command. The fallback recording now exists: `docs/presentation/demo-fallback.mp4` (5:52, with a narrated voice track and `demo-fallback.srt` captions), recorded on 2026-12-06 by a script (`tools/record_fallback.py`) that drives a **local copy of the same software** through the six steps in a real browser. It is a recording of a local run, not of the hosted site, and the voice is a computer voice, not the author's. The step times in the "If it fails" column below are real positions in that file. On 2026-12-07 the same six steps were also run, by a script over HTTP, in a clean Ubuntu virtual machine with the seed command `./script/demo-seed`; every step produced the output in the "Expect exactly this" column (record: `docs/evidence/m15-clean-vm-run.md`; it took 22 seconds, so it says nothing about timing for a person). **Not yet done by the author:** playing the file with the network off, and one run of the steps against the hosted site. Choices behind this script were made by the author on 2026-12-03: demo on the deployed site over the author's phone hotspot; the real two-factor sign-in done live with the author's phone; the safety story; a seed command run as the demo starts; six steps; one retry, then the recording.

## Header

```
Demo target:      deployed  ->  URL: https://drazer886.pythonanywhere.com   (PythonAnywhere free account, user Drazer886)
Account used:     demo-dispatcher  /  a throwaway password and a phone code from the author's own phone.
                  Fictional account on a demo database. The password and phone key are never in the repository.
Seed command:     cd ~/app && DB_PATH=$HOME/data/app.sqlite .venv/bin/python tools/demo_seed.py
                  (run in the PythonAnywhere Bash console as step 2 begins; the same tool locally: ./script/demo-seed)
Reset command:    cp $HOME/data/demo-clean.sqlite $HOME/data/app.sqlite
                  (restores a snapshot taken once after ./script/seed and ./script/enrol, before any demo seeding,
                   so the same account and phone key keep working; the snapshot stays on the host, not in git)
Network needed:   yes (the author's phone hotspot)   Third-party calls during demo: none (no model; the rules stand-in classifies)
Time budget:      6 minutes (5:40 scripted, 0:20 slack)   Fallback recording: docs/presentation/demo-fallback.mp4
```

Rules for this demo:
- Seeded, deterministic data: nothing is typed on stage except the six-digit code and one short override reason.
- Placeholder credentials only. No real key anywhere.
- Every step names the requirement it satisfies.
- Before the talk: pull the demo commit on the host, take the snapshot, open the site in a tab, open the PythonAnywhere console in a second tab with the seed command ready, put the laptop and phone in do-not-disturb.

## Step table

| # | Do exactly this | Expect exactly this | Sec | Satisfies | If it fails |
|---|---|---|---:|---|---|
| 1 | Open `https://drazer886.pythonanywhere.com/login`, type the username, the password and the six-digit code from the phone, press **Sign in** | The page titled **Dispatcher console** loads with the heading "Dispatcher console" and a **Sign out** button. Signed out, the same address answers HTTP 401 | 50 | FR-AUTH-01 | One retry with the next code. Then cut to the recording at **0:12** and say "that is a clock or typing slip, here is the sign-in" |
| 2 | In the console tab of the host, run the **seed command**; reload `/dispatcher` | Under "Proposals waiting for a decision" there are **three**: Incident 1, Warehouse district (Moderate, confidence 40, unit 1, held for about 239 seconds); Incident 2, Station Road (**Severe**, confidence 95, unit 2); Incident 3, Market Square (Moderate, confidence 40, unit 3). Under "Assignments in force" there is **one** already: Incident 4, Riverside gym (Moderate), approved with no person | 70 | FR-AGENT-03 | Say the numbers (three waiting, one automatic), cut to **1:02** |
| 3 | Point at Incident 2 and read its confidence | "Severe", "confidence 95 out of 100" and an **Approve proposal 2** button: a 95-percent answer still waits for a person because the incident is Severe | 50 | FR-AGENT-03 | Say it from the slide, cut to **2:12** |
| 4 | Press **Approve proposal 1** | Banner: "**Proposal 1 approved; unit 1 notified.**" Incident 1 moves to "Assignments in force", "unit 1 is assigned (approved)" | 50 | FR-RES-01 | One retry. Then cut to **3:02** |
| 5 | In Incident 3's box type **1** in "Unit number to send instead" and press **Modify proposal 3** | Banner: "**Proposal 3 was not changed: Unit 1 is assigned (UNIT_ALREADY_RESERVED). Choose a different unit.**" The system refuses to give out a unit that is already committed (the rule is in the database as well as the code) | 60 | FR-RES-03, FR-RES-01 | Say the sentence, cut to **3:52** |
| 6 | Under "Assignments in force", Incident 1: type **4** as the new unit and the reason **closest crew was on another call**, press **Override assignment 1** | Banner: "**Assignment for proposal 1 moved to unit 4.**" Incident 1 now reads "unit 4 is assigned (modified)". (With the reason box empty the browser refuses to send the form: "Please fill out this field.") | 60 | FR-RES-02, FR-AUDIT-02 | Say that every override needs a reason and is logged, cut to **4:52** |

**Total: 5:40 of a 6:00 slot.** The 20 seconds of slack is the only thing standing between one slow page load and running over.

## The failure protocol

Decided in writing, now, while calm.

1. **One retry, maximum.** If a step fails twice, stop improvising.
2. **Say the sentence out loud:** "That is a defect, I will name it in my log. Here is the recording."
3. **Cut to the fallback recording** at the timestamp written next to that step, and keep talking over it.
4. **Never debug on stage.** Never open a terminal to "just check something."
5. **Never apologise twice.** Name it once, show the evidence, move on.

If the site itself does not load (host down or hotspot dead): do not retry; play the recording from step 1 and say why.

## Known risks specific to this demo

- **The four-minute clock.** The seed command makes each held proposal reserve its unit for four minutes. If steps 2 to 5 take longer than that after the seed, the held proposals disappear. The scripted time from the seed command to the end of step 5 is 70 + 50 + 50 + 60 = 230 seconds (3:50), which leaves only about 10 seconds before the four minutes end. Rehearsals must show the real time from the seed to step 5; if it is tight, shorten steps 2 and 3 or move step 5 up, and note the change in `rehearsal-notes.md`.
- **The free host.** The hosted site is a free account that can be slow, and a free app expires after about a month unless extended.
- **The phone code.** The code changes every 30 seconds and a used code is refused; the next code works. The phone clock must be correct.
- **Not yet verified on the host:** the seed tool on the PythonAnywhere site, the snapshot reset, and the timing of all of it. These are rehearsal items.
