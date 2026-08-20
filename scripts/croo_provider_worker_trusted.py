#!/usr/bin/env python3
"""
Public reference for where Verified Execution sits in a CROO worker.

This file intentionally avoids importing external CROO application modules or
credentials. It documents the integration boundary used in the completed E2E:
ORDER_PAID is evaluated by the trust gate before the worker's normal operation
is allowed to run.
"""

from __future__ import annotations

import json
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from bountyops.trust.croo_gate import execute_croo_order_with_trust


def handle_paid_order(
    order_id: str,
    run_bountyops_operation: Callable[[], dict[str, Any]],
    deliver_to_croo: Callable[[str, dict[str, Any]], None],
) -> str:
    """
    Gate the existing worker operation.

    In a live CROO worker, callers provide the real operation and delivery
    callbacks from their own runtime. This public reference keeps those
    callbacks abstract so no SDK keys or external source modules are required.
    """

    decision, result = execute_croo_order_with_trust(order_id, run_bountyops_operation)

    if not decision.may_execute:
        print(
            f"ORDER {order_id}: BLOCKED - waiting for Attestcoin evidence. "
            f"{json.dumps(decision.to_dict())}"
        )
        return "WAITING_FOR_EVIDENCE"

    payload = {
        "trust_state": decision.state.value,
        "trust_policy": decision.policy_id,
        "attestcoin_verification_txs": [
            r.verification_tx_hash for r in decision.results if r.verification_tx_hash
        ],
        "result": result,
    }
    deliver_to_croo(order_id, payload)
    print(f"ORDER {order_id}: TRUST VERIFIED -> DELIVERED")
    return "DELIVERED"


def main() -> None:
    print(
        "Reference only: inject your CROO ORDER_PAID event, worker operation "
        "and delivery callback into handle_paid_order(...)."
    )


if __name__ == "__main__":
    main()
