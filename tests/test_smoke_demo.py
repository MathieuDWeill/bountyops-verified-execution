import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_smoke_transition():
    p = subprocess.run(
        [sys.executable, "scripts/smoke_verified_execution.py"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    assert "WAITING_FOR_EVIDENCE" in p.stdout
    assert "VERIFIED" in p.stdout
    assert "EXECUTED -> BOUNTYOPS_DELIVERABLE" in p.stdout
    assert "REPLAY CHAIN VALID -> True" in p.stdout
