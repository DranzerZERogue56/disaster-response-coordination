# Clean virtual machine run: setup, test suite and the six demo steps (2026-12-07)

Recorded by the assistant from the commands it ran; the author supplied one phone code. Password, phone setup key and the code are left out on purpose.

## Where this ran, and what it does and does not prove

- **Environment:** a new WSL2 virtual machine named `capstone-vm`, Ubuntu 24.04.5 LTS, kernel 6.18.33.1-microsoft-standard-WSL2, Python 3.12.3, git 2.43.0. Imported from Canonical's WSL image (`noble-wsl-amd64.wsl`, downloaded 2026-12-07; the file's checksum was not verified). It has its own disk and no copy of the author's `.env`, virtual environment or database. Commands ran as a normal user, `tester`.
- **Where it lives:** on the author's own laptop, on the author's own network. It is a clean operating system, **not another person's computer**. It is evidence of a clean-environment run, not an independent clean-machine test (`docs/clean-machine-test.md` run 2 is still to do).
- **Approval:** the author told the assistant on 2026-12-07 that the instructor approved using a virtual machine for this run. There is no written confirmation in the repository; the author should paste it here if one exists.
- **Operator:** the assistant typed every command; the author added the demo account to a phone authenticator app and read out one six-digit code (the sign-in in step 1).
- **Code under test:** two runs. (a) The `v1.0.0` tag (`f680a14`), cloned from GitHub. (b) The local branch `HW-submissions` at `2a6ca3e` (six commits not yet pushed), cloned from the author's disk, because the demo seed tool is not in the tag.

## Run (a): the tag, from GitHub (2026-12-08 00:34 UTC = 2026-12-07 6:34 PM Central)

| Step | Result |
|---|---|
| `git clone --branch v1.0.0 --depth 1` | `v1.0.0`, `f680a14`, 1 s |
| `./script/bootstrap` | exit 0, **23 s**, ended with the "Next:" instructions |
| `./script/start`, then `GET /healthz` | `{"status":"ok"}` HTTP 200 after 1 s |
| `python tools/add_demo_proposal.py` | `Proposal 1 is waiting for a person (unit 1 is held for it).` |
| signed-out `GET /dispatcher` | HTTP 401 |
| `python tools/smoke_remote.py http://127.0.0.1:8080` | `PASS all smoke checks` |

What did not break: the VM image already had git, curl and Python 3.12, so the "no git, no Python" failures of the Debian container run (`docs/evidence/m14-container-proof-and-rollback.md`) did not occur here. The two environments differ and should not be described as the same proof.

## Run (b): the full test suite (branch `HW-submissions`, `2a6ca3e`, started 2026-12-08 00:37 UTC)

`git clone` from the author's disk took 57 s; `./script/bootstrap` took 17 s (exit 0). Then `./script/test`:

```
1 failed, 954 passed in 326.06s (0:05:26)
Required test coverage of 90% reached. Total coverage: 96.26%
FAILED tests/unit/test_exe.py::test_the_python_running_this_test_can_be_found_by_name
```

**The failure is real and is not hidden.** The test asks `tools/exe.py` to find a program named `python` on the PATH. A stock Ubuntu 24.04 provides only `python3`, and `./script/test` runs pytest by the project's virtual environment without putting it on the PATH, so `python` is not found (`ProgramNotFound: 'python' was not found in any absolute PATH entry`). The code under test behaves as designed; the test assumes a machine where `python` exists. It passes on the author's Windows machine and presumably in CI (the CI image's setup step provides `python`). **Logged afterwards as DEF-045** (`docs/defect-log.md`; S4, P3, proposed by the assistant, confirmed by the author on 2026-12-07). The test was fixed so that it puts the running interpreter's folder on the PATH for the test; on the same VM, later on 2026-12-07, the old test failed (1 failed, 5 passed in `tests/unit/test_exe.py`) and the fixed test passed (6 passed). A full suite re-run on the VM after the fix has not been done.

Count check: `pytest --collect-only` on the author's Windows machine at the same commit (`c9a57d5`) also collects 955 tests, so the VM ran every test. The 944 figure in `docs/test-results.md` is from an earlier run (commit `004db90`, 2026-12-06), before the presenter-backboard, rehearsal and deck tests were added; it is not a platform difference.

## Run (c): the six demo steps (app started in the VM with `./script/start`, `ALLOWED_HOSTS` set to the author's tailnet name so the author could watch from a phone)

The steps were driven over HTTP by a throwaway script kept outside the repository (it signs in, posts the same forms the console's buttons post, and prints the page text). The first attempt at step 2 failed because the script called the VM's system Python, which has no Flask; that was the script's mistake, not the app's, and steps 4 to 6 correctly refused ("No proposal with id 1 (PROPOSAL_NOT_FOUND)") because nothing had been seeded. After switching to the documented `./script/demo-seed` the run below worked. All six steps ran in about **22 seconds** from sign-in to the final console (00:52:48Z to 00:53:10Z). A script is much faster than a person, so this says nothing about the four-minute hold under a human's pace.

| # | What was done | Result (copied from the output) | Matches `demo-script.md`? |
|---|---|---|---|
| 1 | `POST /login` with username, password, phone code | HTTP 200 at `/dispatcher`; heading "Dispatcher console" and a **Sign out** button. Signed out, `/dispatcher` answered 401 | yes |
| 2 | `./script/demo-seed`, reload `/dispatcher` | `Waiting for a person: proposals 1, 2, 3. Approved automatically: 4.` Three proposals: Incident 1 Warehouse district (Moderate, confidence 40, unit 1, held 239 s), Incident 2 Station Road (Severe, 95, unit 2), Incident 3 Market Square (Moderate, 40, unit 3) | yes |
| 3 | Read Incident 2 | "▲ Severe", "confidence 95 out of 100", "Approve proposal 2" still waiting for a person | yes |
| 4 | Approve proposal 1 | `Proposal 1 approved; unit 1 notified.` | yes |
| 5 | Modify proposal 3 to unit 1 | `Proposal 3 was not changed: Unit 1 is assigned (UNIT_ALREADY_RESERVED). Choose a different unit.` | yes |
| 6 | Override assignment 1 to unit 4, reason "closest crew was on another call" | `Assignment for proposal 1 moved to unit 4.`; Incident 1 reads "unit 4 is assigned (modified)" | yes |

Not done in this run: step 6's empty-reason check (that one is the browser's own validation, which a script does not exercise); a human clicking through the six steps against the four-minute hold; the hosted PythonAnywhere site.

## Cleanup

The VM and its app were left in place at the author's request for the demo. The app listens on the VM's `127.0.0.1:8080` and is published to the author's tailnet only (`tailscale serve`, port 8446).
