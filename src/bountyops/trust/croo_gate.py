from __future__ import annotations

import json
import os
from collections.abc import Callable
from pathlib import Path
from typing import Any

from .engine import TrustEngine
from .ledger import ReplayLedger
from .models import EvidenceReceipt, EvidenceRequirement, TrustPolicy


def default_croo_policy() -> TrustPolicy:
    """
    Demo constitution:
    A paid CROO order may execute only when the requested source-chain evidence
    has been verified through the Creditcoin USC path.
    """
    return TrustPolicy(
        policy_id="croo-attested-execution-v1",
        requirements=(
            EvidenceRequirement(
                name="buyer_authorization",
                chain_key=int(os.getenv("ATTESTCOIN_SOURCE_CHAIN_KEY", "1")),
                source_contract=os.getenv(
                    "ATTESTCOIN_SOURCE_CONTRACT",
                    "0x0000000000000000000000000000000000000000",
                ),
                event_signature="BountyAuthorized(bytes32,address,bytes32)",
                max_age_seconds=int(os.getenv("ATTESTCOIN_MAX_EVIDENCE_AGE", "1800")),
                expected={},
            ),
        ),
        fail_closed=True,
    )


def load_receipts(order_id: str, directory: str | Path = "data/trust_receipts") -> list[EvidenceReceipt]:
    path = Path(directory) / f"{order_id}.json"
    if not path.exists():
        return []
    payload = json.loads(path.read_text())
    rows = payload if isinstance(payload, list) else payload.get("receipts", [])
    return [EvidenceReceipt(**row) for row in rows]


def execute_croo_order_with_trust(
    order_id: str,
    operation: Callable[[], Any],
    *,
    policy: TrustPolicy | None = None,
    receipts: list[EvidenceReceipt] | None = None,
    replay_dir: str | Path = "data/trust_replay",
):
    policy = policy or default_croo_policy()
    receipts = receipts if receipts is not None else load_receipts(order_id)
    ledger = ReplayLedger(Path(replay_dir) / f"{order_id}.jsonl")
    engine = TrustEngine(ledger=ledger)
    return engine.execute_if_verified(policy, receipts, operation)
