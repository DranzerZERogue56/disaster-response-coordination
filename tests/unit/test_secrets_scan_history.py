"""secrets_scan.py --history: scans every added line in all of git history, never prints the matched value."""
import os
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SCAN = REPO / "tools" / "secrets_scan.py"
# Assembled at run time so this test file does not itself look like a leaked key to the working-tree scan.
FAKE_KEY = "AKIA" + "ABCDEFGHIJKLMNOP"


def git(cwd, *args):
    env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.org",
           "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.org"}
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True, env=env).stdout.strip()


def scan(cwd):
    return subprocess.run([sys.executable, str(SCAN), "--history"], cwd=cwd, capture_output=True, text=True)


def make_repo(tmp_path):
    git(tmp_path, "init", "-q", "-b", "main")
    (tmp_path / "ok.txt").write_text("hello\nworld\n", encoding="utf-8")
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-q", "-m", "one")
    return tmp_path


def test_clean_history_exits_zero(tmp_path):
    make_repo(tmp_path)
    result = scan(tmp_path)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "history" in result.stdout


def test_planted_key_found_even_after_it_was_deleted(tmp_path):
    make_repo(tmp_path)
    (tmp_path / "conf.txt").write_text(f"a\nb\nkey = {FAKE_KEY}\n", encoding="utf-8")
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-q", "-m", "oops")
    short = git(tmp_path, "rev-parse", "--short", "HEAD")
    (tmp_path / "conf.txt").write_text("a\nb\n", encoding="utf-8")
    git(tmp_path, "commit", "-qam", "removed")
    result = scan(tmp_path)
    out = result.stdout + result.stderr
    assert result.returncode == 1
    assert short in out and "conf.txt" in out and ":3" in out
    assert FAKE_KEY not in out and "key =" not in out


def test_secret_on_another_branch_is_found(tmp_path):
    make_repo(tmp_path)
    git(tmp_path, "checkout", "-q", "-b", "side")
    (tmp_path / "s.txt").write_text(f"{FAKE_KEY}\n", encoding="utf-8")
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-q", "-m", "side")
    git(tmp_path, "checkout", "-q", "main")
    assert scan(tmp_path).returncode == 1


def test_allowlisted_column_names_are_not_hits(tmp_path):
    make_repo(tmp_path)
    (tmp_path / "s.sql").write_text("password_hash TEXT NOT NULL\n", encoding="utf-8")
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-q", "-m", "schema")
    assert scan(tmp_path).returncode == 0


def test_working_tree_mode_unchanged(tmp_path):
    make_repo(tmp_path)
    result = subprocess.run([sys.executable, str(SCAN)], cwd=tmp_path, capture_output=True, text=True)
    assert result.returncode == 0
    assert "secrets check: 0 matches across 1 tracked files" in result.stdout
