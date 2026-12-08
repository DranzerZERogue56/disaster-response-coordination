"""CI workflow and shell-script hygiene (docs/pipeline-security-audit.md). Plain-text checks: no YAML library is needed."""
import re
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
WORKFLOWS = sorted((ROOT / ".github" / "workflows").glob("*.yml"))
SCRIPTS = sorted(p for p in (ROOT / "script").iterdir() if p.is_file() and p.name != "common.sh")
UNTRUSTED = re.compile(r"\$\{\{\s*(github\.event\.|github\.head_ref|github\.ref_name|inputs\.|steps\.[\w-]+\.outputs)")


def text(path):
    return path.read_text(encoding="utf-8")


def test_there_is_a_workflow_to_check():
    assert WORKFLOWS


@pytest.mark.parametrize("workflow", WORKFLOWS, ids=lambda p: p.name)
def test_every_action_is_pinned_to_a_full_commit_hash(workflow):
    uses = re.findall(r"^\s*-?\s*uses:\s*(\S+)", text(workflow), re.M)
    assert uses
    for ref in uses:
        assert re.fullmatch(r"[\w./-]+@[0-9a-f]{40}", ref), f"{ref} is not pinned to a 40-character commit hash"


@pytest.mark.parametrize("workflow", WORKFLOWS, ids=lambda p: p.name)
def test_the_privileged_pull_request_trigger_is_never_used(workflow):
    assert "pull_request_target" not in text(workflow)
    assert "workflow_run" not in text(workflow)


@pytest.mark.defect("DEF-041")
@pytest.mark.parametrize("workflow", WORKFLOWS, ids=lambda p: p.name)
def test_the_token_is_limited_to_reading_the_repository(workflow):
    body = text(workflow)
    top = re.search(r"^permissions:\s*\n((?:[ \t]+.*\n)+)", body, re.M)
    assert top, "the workflow has no top-level permissions block, so the token gets the repository default"
    assert re.findall(r"^\s+([\w-]+):\s*(\w+)", top.group(1), re.M) == [("contents", "read")]


def jobs_of(body):
    """Map job name -> the text of that job (a two-space-indented key under `jobs:`)."""
    section = re.split(r"^jobs:\s*\n", body, maxsplit=1, flags=re.M)[1]
    parts = re.split(r"^  ([\w-]+):\s*$", section, flags=re.M)
    return dict(zip(parts[1::2], parts[2::2], strict=True))


def write_permission_problems(filename, body):
    """Every write permission except `contents: write` on the job named `release` in release.yml.

    The top-level block is checked separately (it must be exactly `contents: read`); this looks at job level.
    """
    problems = []
    if re.search(r"^permissions:\s*write-all", body, re.M):
        problems.append("top level: write-all")
    for name, job in jobs_of(body).items():
        for shorthand in re.findall(r"^    permissions:\s*(\S+)\s*$", job, re.M):
            problems.append(f"{name}: permissions shorthand {shorthand}")
        block = re.search(r"^    permissions:\s*\n((?:      .*\n?)+)", job, re.M)
        scopes = re.findall(r"^\s+([\w-]+):\s*(\w+)", block.group(1), re.M) if block else []
        for scope, level in scopes:
            if level == "write" and not (filename == "release.yml" and name == "release" and scope == "contents"):
                problems.append(f"{name}: {scope}: write")
    return problems


@pytest.mark.parametrize("workflow", WORKFLOWS, ids=lambda p: p.name)
def test_a_write_permission_exists_only_on_the_release_job_of_the_release_workflow(workflow):
    assert write_permission_problems(workflow.name, text(workflow)) == []


RELEASE_SHAPE = """name: R
permissions:
  contents: read
jobs:
  verify:
    runs-on: ubuntu-latest
    steps:
      - run: echo hi
  release:
    needs: verify
    permissions:
      contents: write
    runs-on: ubuntu-latest
    steps:
      - run: echo hi
"""


def test_the_exception_allows_contents_write_on_the_release_job_of_release_yml():
    assert write_permission_problems("release.yml", RELEASE_SHAPE) == []


def test_the_exception_does_not_apply_to_ci_yml():
    assert write_permission_problems("ci.yml", RELEASE_SHAPE) == ["release: contents: write"]


def test_the_exception_does_not_apply_to_another_job_in_release_yml():
    body = RELEASE_SHAPE.replace("  verify:\n    runs-on", "  verify:\n    permissions:\n      contents: write\n    runs-on")
    assert write_permission_problems("release.yml", body) == ["verify: contents: write"]


def test_the_exception_does_not_cover_other_scopes_on_the_release_job():
    body = RELEASE_SHAPE.replace("      contents: write\n", "      contents: write\n      packages: write\n")
    assert write_permission_problems("release.yml", body) == ["release: packages: write"]
    body = RELEASE_SHAPE.replace("      contents: write\n", "      contents: write\n      id-token: write\n")
    assert write_permission_problems("release.yml", body) == ["release: id-token: write"]


def test_a_permissions_shorthand_on_a_job_is_refused_even_on_the_release_job():
    body = RELEASE_SHAPE.replace("    permissions:\n      contents: write\n", "    permissions: write-all\n")
    assert write_permission_problems("release.yml", body) == ["release: permissions shorthand write-all"]


def test_a_top_level_write_all_is_refused():
    assert write_permission_problems("release.yml", "permissions: write-all\n" + RELEASE_SHAPE) == ["top level: write-all"]


# --- release.yml: continuous delivery on a tag (docs/release-checklist.md) ---
RELEASE = ROOT / ".github" / "workflows" / "release.yml"


def test_the_release_workflow_runs_only_for_pushed_version_tags():
    body = text(RELEASE)
    on = re.search(r"^on:\s*\n((?:[ \t]+.*\n)+)", body, re.M).group(1)
    assert re.findall(r"^  ([\w_]+):", on, re.M) == ["push"]
    assert re.findall(r"^\s+-\s*[\"']?(\S+?)[\"']?\s*$", on, re.M) == ["v*"]
    assert "branches" not in on


def test_the_release_workflow_has_a_verify_job_and_a_release_job_that_needs_it():
    jobs = jobs_of(text(RELEASE))
    assert list(jobs) == ["verify", "release", "smoke-deployed"]
    assert re.search(r"^    needs:\s*verify\s*$", jobs["release"], re.M)


def test_the_release_smoke_tests_the_deployed_system_after_the_release_is_published():
    jobs = jobs_of(text(RELEASE))
    assert re.search(r"^    needs:\s*release\s*$", jobs["smoke-deployed"], re.M)
    assert 'tools/smoke_remote.py "$DEPLOYED_URL"' in jobs["smoke-deployed"]
    assert "127.0.0.1" not in jobs["smoke-deployed"] and "localhost" not in jobs["smoke-deployed"]
    assert "write" not in jobs["smoke-deployed"]


MONITOR = ROOT / ".github" / "workflows" / "monitor.yml"


def test_the_monitor_workflow_runs_on_a_schedule_and_on_demand_and_only_reads_the_repository():
    body = text(MONITOR)
    on = re.search(r"^on:\s*\n((?:[ \t]+.*\n)+)", body, re.M).group(1)
    assert re.findall(r"^  ([\w_]+):", on, re.M) == ["schedule", "workflow_dispatch"]
    assert re.search(r"cron:\s*\"[^\"]+\"", on)
    assert 'tools/smoke_remote.py "$DEPLOYED_URL"' in body
    assert "pull_request" not in body and "contents: write" not in body


def test_the_deployed_url_reaches_the_shell_only_through_an_environment_variable():
    for workflow in (RELEASE, MONITOR):
        for line in text(workflow).splitlines():
            if "smoke_remote.py" in line and line.strip().startswith("run:"):
                assert "${{" not in line, (workflow.name, line)


def test_the_release_workflow_runs_the_same_gates_as_ci_and_requires_hashes():
    verify = jobs_of(text(RELEASE))["verify"]
    assert "--require-hashes -r requirements-dev.txt" in verify
    for gate in ("script/lint", "script/test", "script/build"):
        assert gate in verify


def test_the_release_workflow_refuses_a_tag_that_is_not_annotated():
    verify = jobs_of(text(RELEASE))["verify"]
    assert "git cat-file -t" in verify
    assert '"tag"' in verify


def test_the_release_workflow_refetches_the_real_tag_object_before_checking_its_type():
    # actions/checkout on a tag push fetches +<sha>:refs/tags/<tag>, which turns an annotated tag into a ref to the commit
    # (actions/checkout#290), so the type check would say "commit". The real tag object must be fetched first.
    verify = jobs_of(text(RELEASE))["verify"]
    fetch = verify.find(' fetch --force origin')
    assert fetch != -1 and 'refs/tags/$TAG:refs/tags/$TAG' in verify
    assert fetch < verify.find("$(git cat-file -t")


def test_every_job_of_every_workflow_has_a_time_limit():
    for workflow in WORKFLOWS:
        for name, job in jobs_of(text(workflow)).items():
            assert re.search(r"^    timeout-minutes:\s*\d+", job, re.M), f"{workflow.name}: job {name} has no time limit"


def test_the_release_notes_come_from_a_file_and_are_never_generated():
    body = text(RELEASE)
    assert "gh release create" in body
    assert "--notes-file" in body
    assert "--generate-notes" not in body


def test_the_release_job_refuses_missing_or_draft_notes_and_attaches_archive_and_checksum():
    release = jobs_of(text(RELEASE))["release"]
    assert "DRAFT - NOT YET HUMAN-REVIEWED" in release
    assert "docs/release-notes/" in release
    assert "git archive" in release and "sha256sum" in release


def test_the_tag_name_reaches_the_shell_only_through_an_environment_variable():
    for name, job in jobs_of(text(RELEASE)).items():
        uses = re.findall(r"^(.*)\$\{\{\s*github\.ref_name\s*\}\}", job, re.M)
        assert all(re.fullmatch(r"\s+TAG:\s*", line) for line in uses), name


@pytest.mark.defect("DEF-041")
@pytest.mark.parametrize("workflow", WORKFLOWS, ids=lambda p: p.name)
def test_checkout_does_not_leave_the_token_in_the_git_config(workflow):
    body = text(workflow)
    for block in re.split(r"(?=^\s*-\s*uses:\s*actions/checkout)", body, flags=re.M)[1:]:
        assert re.search(r"persist-credentials:\s*false", block.split("\n      - ")[0])


@pytest.mark.parametrize("workflow", WORKFLOWS, ids=lambda p: p.name)
def test_no_run_step_places_untrusted_text_into_a_shell_command(workflow):
    runs = re.findall(r"^\s*run:\s*(?:\|\s*\n((?:[ \t]+.*\n)+)|(.*)\n)", text(workflow), re.M)
    for block, line in runs:
        assert not UNTRUSTED.search(block or line)


@pytest.mark.parametrize("script", SCRIPTS, ids=lambda p: p.name)
def test_every_script_stops_on_the_first_error_and_never_traces_commands(script):
    body = text(script)
    assert re.search(r"^set -euo pipefail$", body, re.M), "a failing command must stop the script"
    assert not re.search(r"^\s*set\s+-\w*x|\bxtrace\b", body, re.M), "tracing would print secrets into the log"


@pytest.mark.parametrize("script", SCRIPTS, ids=lambda p: p.name)
def test_no_script_evaluates_text_or_downloads_and_runs_code(script):
    body = text(script)
    assert not re.search(r"\beval\b|\bcurl\b|\bwget\b|\bsh -c\b|\bbash -c\b", body)


@pytest.mark.parametrize("script", SCRIPTS, ids=lambda p: p.name)
def test_shell_variables_that_hold_paths_are_quoted(script):
    for number, line in enumerate(text(script).splitlines(), 1):
        code = line.split("#")[0]
        for match in re.finditer(r"(?<![\"\w{])\$(DB_PATH|PYTHON|PY)\b(?!\")", code):
            raise AssertionError(f"{script.name}:{number}: unquoted ${match.group(1)}")


@pytest.mark.parametrize("script", SCRIPTS + [ROOT / "script" / "common.sh"], ids=lambda p: p.name)
def test_every_script_parses(script):
    assert subprocess.run(["bash", "-n", str(script)], capture_output=True, check=False).returncode == 0  # noqa: S607


def test_fresh_install_job_clones_a_commit_that_a_plain_clone_can_fetch():
    # On pull_request, github.sha is a synthetic merge commit that a plain clone never fetches; the PR head is
    # reachable (from the head repository for a fork).
    job = text(ROOT / ".github" / "workflows" / "ci.yml").split("  fresh-install:", 1)[1]
    env = job.split("steps:", 1)[0]
    assert re.search(r"SHA:\s*\$\{\{\s*github\.event\.pull_request\.head\.sha\s*\|\|\s*github\.sha\s*\}\}", env)
    assert re.search(
        r"REPO:\s*\$\{\{\s*github\.event\.pull_request\.head\.repo\.full_name\s*\|\|\s*github\.repository\s*\}\}", env
    )


@pytest.mark.defect("DEF-043")
def test_every_script_is_executable_in_git():
    """A script that is not executable in the git index fails with 'Permission denied' on a Linux checkout."""
    listing = subprocess.run(["git", "ls-files", "-s", "script"], cwd=ROOT, capture_output=True, text=True, check=False)  # noqa: S607
    if listing.returncode != 0 or not listing.stdout.strip():
        pytest.skip("not a git checkout")
    not_executable = [line.split("\t")[1] for line in listing.stdout.splitlines() if not line.startswith("100755")]
    assert not_executable == []
