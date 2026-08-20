import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from bountyops.trust.ledger import ReplayLedger


def test_replay_chain_detects_tampering(tmp_path):
    p = tmp_path / "run.jsonl"
    ledger = ReplayLedger(p)
    ledger.append("received", {"order": "42"})
    ledger.append("verified", {"tx": "0xabc"})
    assert ledger.verify_chain()

    rows = p.read_text().splitlines()
    row = json.loads(rows[0])
    row["payload"]["order"] = "tampered"
    rows[0] = json.dumps(row)
    p.write_text("\n".join(rows) + "\n")

    tampered = ReplayLedger(p)
    assert not tampered.verify_chain()
