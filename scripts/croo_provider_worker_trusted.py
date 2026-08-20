#!/usr/bin/env python3
# ruff: noqa: E402
"""
Drop-in reference for the existing CROO provider worker.

The important change is the placement of the trust gate:
ORDER_PAID -> resolve requirements -> cryptographic gate -> orchestrator -> deliver.

Until evidence is verified, the order remains unexecuted rather than silently
falling back to unverified data.
"""
import asyncio
import dataclasses
import json
import os
import sys

src_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src"))
if src_path not in sys.path:
    sys.path.insert(0, src_path)

from bountyops.cap_adapter import (
    check_live_dependencies,
    resolve_live_order_requirements,
    LiveCapAdapter,
)
from bountyops.orchestrator import run_bountyops
from bountyops.trust.croo_gate import execute_croo_order_with_trust


def serialize(x):
    if x is None:
        return None
    if isinstance(x, dict):
        return x
    if dataclasses.is_dataclass(x):
        return dataclasses.asdict(x)
    if hasattr(x, "model_dump"):
        return x.model_dump()
    return x


async def handle_order_paid(event, adapter):
    order_id = (
        event.get("order_id") or event.get("id")
        if isinstance(event, dict)
        else getattr(event, "order_id", None) or getattr(event, "id", None)
    )
    if not order_id:
        print("TRUST ERROR: paid event lacks order id", file=sys.stderr)
        return

    try:
        run_request, source, _ = await resolve_live_order_requirements(adapter, order_id)
    except Exception as exc:
        print(f"ORDER {order_id}: requirement parsing failed: {exc}", file=sys.stderr)
        return

    decision, result = execute_croo_order_with_trust(
        order_id,
        lambda: run_bountyops(run_request, order_id=order_id),
    )

    if not decision.may_execute:
        print(
            f"ORDER {order_id}: BLOCKED — waiting for Attestcoin evidence. "
            f"{json.dumps(decision.to_dict())}"
        )
        return

    payload = serialize(result)
    submission_pack = payload.get("submission_pack") or {}
    flat_payload = {
        "go_no_go": str(submission_pack.get("go_no_go") or "MAYBE"),
        "expected_value_score": float(submission_pack.get("expected_value_score") or 0),
        "recommended_project": str(submission_pack.get("recommended_project") or ""),
        "proof_hash": str(payload.get("proof_hash") or ""),
        "trust_state": decision.state.value,
        "trust_policy": decision.policy_id,
        "attestcoin_verification_txs": json.dumps([
            r.verification_tx_hash for r in decision.results if r.verification_tx_hash
        ]),
        "submission_pack": json.dumps(payload),
    }

    req = adapter.sdk.DeliverOrderRequest(
        deliverable_type=adapter.sdk.DeliverableType.SCHEMA,
        deliverable_schema=json.dumps(flat_payload),
        deliverable_text="",
    )
    await adapter.client.deliver_order(order_id, req)
    print(f"ORDER {order_id}: TRUST VERIFIED -> DELIVERED")


async def main():
    sdk, sdk_key, agent_id = check_live_dependencies()
    adapter = LiveCapAdapter(sdk, sdk_key, agent_id)
    client = adapter.client

    def safe_schedule(coro, name):
        task = asyncio.create_task(coro)
        task.add_done_callback(
            lambda t: print(f"{name} task error: {t.exception()}", file=sys.stderr)
            if not t.cancelled() and t.exception()
            else None
        )

    stream = await client.connect_websocket()
    stream.on(
        sdk.EventType.ORDER_PAID,
        lambda event: safe_schedule(handle_order_paid(event, adapter), "ORDER_PAID"),
    )
    print("Trusted CROO worker listening. Paid orders fail closed until evidence is attested.")
    while True:
        await asyncio.sleep(3600)


if __name__ == "__main__":
    asyncio.run(main())
