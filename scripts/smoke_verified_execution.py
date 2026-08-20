#!/usr/bin/env python3
"""Judge-friendly replay using the completed real public receipt."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from bountyops.trust.engine import TrustEngine
from bountyops.trust.ledger import ReplayLedger
from bountyops.trust.models import EvidenceReceipt, EvidenceRequirement, TrustPolicy

ROOT = Path(__file__).resolve().parents[1]
ORDER_ID = "309537b9-d304-4ccb-ad41-b096b55f81af"
RECEIPT_PATH = ROOT / f"data/trust_receipts/{ORDER_ID}.json"
NOW = 1_787_242_187

requirement = EvidenceRequirement(
    name="buyer_authorization",
    chain_key=1,
    source_contract="0x43997EB2cB18910D4985DCd838543ba788286659",
    event_signature="BountyAuthorized(bytes32,address,bytes32)",
    max_age_seconds=1800,
    expected={"order_id": ORDER_ID},
)
policy = TrustPolicy("croo-attested-execution-v1", (requirement,), fail_closed=True)
ledger = ReplayLedger()
engine = TrustEngine(ledger=ledger)

print("1. CROO ORDER_PAID")
blocked, result = engine.execute_if_verified(
    policy, [], lambda: "SHOULD_NOT_RUN", now=NOW
)
print("2.", blocked.state.value.upper(), "-", blocked.reason)
assert result is None

receipt_data = json.loads(RECEIPT_PATH.read_text(encoding="utf-8"))["receipts"][0]
receipt = EvidenceReceipt(**receipt_data)

verified, result = engine.execute_if_verified(
    policy, [receipt], lambda: "BOUNTYOPS_DELIVERABLE", now=NOW
)
print("3.", verified.state.value.upper(), "-", verified.reason)
print("4. EXECUTED ->", result)
print("5. REPLAY CHAIN VALID ->", ledger.verify_chain())
print("6. CREDITCOIN RECEIPT ->", receipt.verification_tx_hash)
