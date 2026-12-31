"""Phase 0 smoke tests. They need no database, so they run in CI without secrets."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_python_matches_pin():
    """CI and laptop must run the Python version pinned in .python-version."""
    major, minor = (int(x) for x in (ROOT / ".python-version").read_text().strip().split(".")[:2])
    assert sys.version_info[:2] == (major, minor)


def test_env_file_is_gitignored():
    """.gitignore must list .env so a secret file can never be committed by accident."""
    lines = [line.strip() for line in (ROOT / ".gitignore").read_text().splitlines()]
    assert ".env" in lines
