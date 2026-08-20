#!/usr/bin/env python3
"""
Bridge a confirmed BountyOpsTrustGate EvidenceAccepted event into the local
CROO worker receipt store.

Private deployments can replace the JSON CLI payload with a web3.py event
subscriber on the currently supported Creditcoin USC testnet endpoint.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from bountyops.trust.models import EvidenceReceipt  # noqa: E402


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--order-id", required=True)
    p.add_argument("--requirement", default="buyer_authorization")
    p.add_argument("--chain-key", type=int, required=True)
    p.add_argument("--source-tx", required=True)
    p.add_argument("--source-block", type=int, required=True)
    p.add_argument("--verification-tx", required=True)
    p.add_argument("--verifier-contract", required=True)
    p.add_argument("--transaction-index", type=int, default=0)
    p.add_argument("--proof-digest", required=True)
    p.add_argument("--claims-json", default="{}")
    p.add_argument("--out", default="data/trust_receipts")
    args = p.parse_args()

    receipt = EvidenceReceipt(
        requirement_name=args.requirement,
        chain_key=args.chain_key,
        source_tx_hash=args.source_tx,
        source_block=args.source_block,
        verification_tx_hash=args.verification_tx,
        verifier_contract=args.verifier_contract,
        verified_at_unix=int(time.time()),
        transaction_index=args.transaction_index,
        receipt_status=1,
        decoded_claims=json.loads(args.claims_json),
        proof_digest=args.proof_digest,
    )
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"{args.order_id}.json"
    path.write_text(json.dumps({"receipts": [receipt.to_dict()]}, indent=2))
    print(path)


if __name__ == "__main__":
    main()
