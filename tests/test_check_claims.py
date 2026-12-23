"""The claims checker must catch stale self-describing counts in the README."""

from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("check_claims", ROOT / "scripts" / "check_claims.py")
check_claims = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(check_claims)

README = (
    '<img src="https://img.shields.io/badge/tests-12%20passing-1f4e79">\n'
    '<img src="https://img.shields.io/badge/pinned%20numbers-57-1f4e79">\n'
    '<img src="https://img.shields.io/badge/claims%20retracted-7-c0504d">\n'
    "67 published numbers are bound to results files\n"
    "tests/                 12 tests: behaviour\n"
)


def test_stale_pinned_badge_is_caught():
    errs = check_claims.check_readme_counts(README, {"claims": 67, "retractions": 7, "tests": 12})
    assert errs == ["STALE COUNT      README pinned-numbers badge says 57, actual is 67"]


def test_matching_counts_pass_and_unknown_counts_are_skipped():
    fixed = README.replace("numbers-57-", "numbers-67-")
    assert check_claims.check_readme_counts(fixed, {"claims": 67, "retractions": 7, "tests": 12}) == []
    assert check_claims.check_readme_counts(fixed, {"claims": 67, "retractions": 7, "tests": None}) == []


def test_retraction_rows_are_counted():
    text = "## Retractions\n\n| # | a |\n|---|---|\n| 1 | x |\n| 2 | y |\n\n## Next\n| 3 | z |\n"
    assert check_claims.count_retractions(text) == 2
