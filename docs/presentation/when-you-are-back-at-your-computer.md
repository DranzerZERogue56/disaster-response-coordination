# When you are back at your computer

Everything below needs your main computer, your phone or a human. Do them in this order. Each step says what you should see; if you do not see it, stop and tell the assistant what you saw. Milestone 15 is due **Sunday 2026-12-06, 11:59 PM Central**. Replace nothing in angle brackets except where it says so.

## A. Check the repository (2 minutes, Git Bash in the repository folder)

```
git status --short
git log --oneline -3
./script/lint
python tools/check_docs.py
```
Expect: no changed tracked files, `All checks passed!` and `check_docs: 0 problem(s)`. Then ask the assistant to push, or run `git push origin HW-submissions` yourself. Check the build is green on GitHub (Actions tab) before you submit.

## B. Update the hosted site and take the reset snapshot (10 minutes, PythonAnywhere Bash console)

1. Update the code (the demo seed tool is new):
```
cd ~/app && git fetch --all && git checkout HW-submissions && git pull
```
Expect `Already up to date.` or a list of files including `tools/demo_seed.py`. Then on the **Web** tab press **Reload**.
2. Check the hosted database is clean (all units available, no proposals), because the reset snapshot must be taken from a clean state:
```
DB_PATH=$HOME/data/app.sqlite .venv/bin/python tools/dbq.py "SELECT id, unit_type, status FROM units"
DB_PATH=$HOME/data/app.sqlite .venv/bin/python tools/dbq.py "SELECT COUNT(*) FROM agent_proposals"
```
Expect every unit `available` and a proposal count of `0`. If there are leftovers, tell the assistant before continuing (the fix would otherwise need a new phone code).
3. Take the snapshot **once**, before any demo seeding:
```
cp $HOME/data/app.sqlite $HOME/data/demo-clean.sqlite
```
4. Rehearse the seed command, then reset (this is the exact pair you will use on stage):
```
DB_PATH=$HOME/data/app.sqlite .venv/bin/python tools/demo_seed.py
cp $HOME/data/demo-clean.sqlite $HOME/data/app.sqlite
```
Expect `Waiting for a person: proposals 1, 2, 3. Approved automatically: 4.` (the numbers may differ) and no output from the `cp`.
5. From your laptop, not the console:
```
python tools/smoke_remote.py https://drazer886.pythonanywhere.com
```
Expect `PASS all smoke checks`.

## C. Walk the six demo steps once, on your phone hotspot, with a timer (10 minutes)

Follow `demo-script.md` exactly: run the seed command, sign in with your phone code, and do steps 1 to 6. Write down (a) the seconds each step took, (b) the time from the seed command to the end of step 5 (it must be under 4:00, or the held proposals vanish), and (c) anything that did not match the "Expect exactly this" column. Then reset with the `cp` command above.

## D. Record the fallback demo (20 minutes)

Record your screen and your voice while you run the six steps again (Windows: press Win+Alt+R for the Game Bar, or use OBS). Keep it to six minutes. Save the file somewhere, then trim and place it:
```
ffmpeg -i <your-recording.mp4> -t 360 -c copy docs/presentation/demo-fallback.mp4
```
- If the file is over 100 MB GitHub will refuse it: put the file in a place you can reach (Drive or YouTube unlisted) and write its address in `docs/presentation/fallback-link.txt` instead.
- **Test it with the network off:** turn off wifi and mobile data on the laptop, then play the file. It must play.
- Write the time each step starts into the "If it fails" column of `demo-script.md` (replace each `[timestamp]`), for example `0:00`, `0:50`, `1:55`. Tell the assistant the times and it will edit the table.

## E. Three timed, recorded rehearsals (about 100 minutes)

Start the presenter backboard: `python tools/presenter_dashboard.py`, then open http://127.0.0.1:8765 in **Chrome**.
- The page shows your real slides on a stage, with your notes beside it: the key line, what the slide says, what to cover, the talking points and the sources. Space moves to the next slide, Backspace to the previous one.
- Tick "record the stage and my voice", press **Start pass**, choose **This tab** in the share box and allow the microphone. The status line must say "recording the stage only"; if it asks whether to record the whole tab, the browser could not crop, so press Cancel and tell the assistant.
- Give the whole talk out loud. The section clock turns amber over plan and red 25% over, and the cut order appears when you run over. Press Space on slide 14 (or **Finish now**) to end the pass.
- Add a note per section if you want, then press **Save**. That appends to `docs/presentation/rehearsal-log.csv` and saves the recording to `docs/presentation/rehearsals/` and to `C:\Users\mercu\Videos\Capstone Rehearsals\` (the repository copies are git-ignored because they are large; `rehearsals/recordings.md` lists them).
- Do three passes (the dashboard numbers them), then run `python tools/pace.py docs/presentation/rehearsal-log.csv` and write in `rehearsal-notes.md` what you cut between passes and why.
- To upload to YouTube, use the files in the Videos folder. To commit one to the repository, check it is under 100 MB and use `git add -f`.

## F. Say the one-liner to a stranger (5 minutes)

Read the sentence in `one-liner.md` once, aloud, to someone who has never seen the project and write their answers to "what is this for?" and "who would use it?" in the table in that file.

## G. Your own words (30 minutes)

- The ten key lines in `run-sheet.md` (the column is blank; the assistant can offer candidates once you have said which you want).
- The wording of slides 3 and 13 in `deck-src/slides.html`, then `python tools/build_deck.py` to rebuild `deck.pdf`.
- Read each answer in `qa-prep.md` and rewrite it so you can say it.
- Hours: add your Milestone 15 hours to `docs/hours-log.csv`. The assistant logs nothing you have not told it.
- Add the Milestone 15 entry to `docs/ai-usage.md` (what the assistant did: drafted the Q&A answers, built the deck tooling and the demo seed tool; what you changed; what you verified).

## H. Submit

1. `git add docs/presentation docs/hours-log.csv docs/ai-usage.md CHANGELOG.md tools tests script`, then commit with this message exactly:
```
milestone-15: presentation deck, demo script, three rehearsals logged
```
2. `git push origin HW-submissions`, wait for the build to go green.
3. Copy the commit address (for example `https://github.com/DranzerZERogue56/disaster-response-coordination/commit/<sha>`), paste it into the Canvas Milestone 15 dropbox, and add your weekly status block (Shipped / Cut / Hours / Blocked on / Ship confidence) as the submission comment.

## I. The recorded presentation on YouTube (the Capstone Presentation, due Friday 2026-12-11 11:59 PM Central)

The instructor's announcement of 2026-11-29 says: a talk that is not given live is graded from the recorded presentation you submit, as a YouTube link, **Public or Unlisted, never Private**. Do this after the three rehearsals, with the version of the talk you are happy with:

1. Record the whole talk in one take with the dashboard (section E). The recording captures only the slide stage and your voice, never your notes panel, clocks or buttons (checked in Chrome on 2026-12-10 by extracting frames from a test recording). At slide 8 press **D**: the recorded six-step demo plays inside the stage with a yellow highlight box and an arrow to what each step proves, and a side panel naming the requirement. Keys while it plays: Space pause, 1 to 6 jump to a step, **A** arrows on or off, **M** sound on or off (it starts muted, so only your voice is on the recording), D or Esc close. Press Space on slide 14 to finish. The highlight text is in `docs/presentation/demo-annotations.json` (one entry per moment, with the box as a percentage of the video frame). If you would rather show the demo on the live site, use a whole-screen recorder (Game Bar, Win+Alt+R) instead: the dashboard's recorder cannot see another window.
2. Upload it to YouTube. In YouTube Studio, set Visibility to Public or Unlisted.
3. Open the link in a private (incognito) window where you are signed out. If it plays there, it plays for the grader.
4. Paste the link into the Canvas Capstone Presentation dropbox, together with the deck and the demo script, and write the link in `docs/presentation/youtube-link.txt` (the repository copy; a link is not a video file).
5. Keep `demo-fallback.mp4` (the Milestone 15 fallback) separate: it is the recording inside the repository, not the YouTube talk.

`docs/presentation/Demo-Slides/index.html` is an offline copy of the dashboard's slides and notes (open it by double-click); rebuild it with `python tools/build_demo_slides.py` after any change to the slides, talking points, Q&A or demo script.

## What the assistant cannot do for you

The recording, the rehearsals, the stranger test, the PythonAnywhere console steps, the hours and the words you will say. Hard tier (optional): the two-page Credibility Memo is yours alone; the assistant will not write it.
