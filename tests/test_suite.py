"""Tests for the test suite: every planted defect is caught, and clean files stay clean."""

import json
import sys
from pathlib import Path

import pytest

from cmqa.checks import CHECKS
from cmqa.generate_assets import main as generate

ASSETS = Path(__file__).resolve().parent.parent / "assets"


def cases():
    manifest = ASSETS / "manifest.json"
    if not manifest.exists():
        sys.argv = ["generate_assets", "--out", str(ASSETS)]
        generate()
    return json.loads(manifest.read_text())["cases"]


@pytest.mark.parametrize("case", cases(), ids=lambda c: c["file"])
def test_detects_exactly_the_planted_defects(case):
    findings = CHECKS[case["kind"]](ASSETS / case["file"])
    assert sorted(f.id for f in findings) == sorted(case["expected_defects"]), case["note"]
