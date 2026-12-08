"""The configuration contract (.env.example) matches the code, checked by the course's tools/check_config.py (Milestone 14).

The checker itself is a copied course file; one test proves it was not edited (its SHA-256 is recorded in
THIRD-PARTY-NOTICES.md), one proves the real contract passes, and one proves it would catch a variable the code reads
that the contract does not list.
"""
import hashlib
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CHECKER = ROOT / "tools" / "check_config.py"
RECORDED_SHA256 = "98822530306f2de89c5170e3a626cfe5e850fcaff1b66a5cd8e1760aa6f33a2b"


def run(*args, cwd=ROOT):
    return subprocess.run([sys.executable, str(CHECKER), *args], cwd=cwd, capture_output=True, text=True, check=False)


def test_the_copied_course_checker_is_unmodified():
    # compared with Windows line endings normalised, because git may convert them on checkout
    assert hashlib.sha256(CHECKER.read_bytes().replace(b"\r\n", b"\n")).hexdigest() == RECORDED_SHA256
    assert RECORDED_SHA256 in (ROOT / "THIRD-PARTY-NOTICES.md").read_text(encoding="utf-8")


def test_every_variable_the_source_reads_is_in_the_contract():
    result = run(".env.example", ".env.example", "--scan", "src")
    assert result.returncode == 0, result.stdout + result.stderr
    assert "0 undocumented" in result.stdout


def test_a_variable_the_code_reads_but_the_contract_omits_is_reported(tmp_path):
    (tmp_path / "app.py").write_text('import os\nvalue = os.environ.get("NOT_IN_THE_CONTRACT_XYZ")\n', encoding="utf-8")
    (tmp_path / ".env.example").write_text("# SOME_SETTING: a documented setting. OPTIONAL.\nSOME_SETTING=1\n", encoding="utf-8")
    result = run(str(tmp_path / ".env.example"), str(tmp_path / ".env.example"), "--scan", str(tmp_path))
    assert "NOT_IN_THE_CONTRACT_XYZ" in result.stdout
    assert "1 undocumented" in result.stdout
