from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any

from .models import EvidenceReceipt, EvidenceRequirement


@dataclass
class AttestcoinConfig:
    # Public endpoint used for the completed real E2E run.
    creditcoin_rpc: str = "https://rpc.cc3-testnet.creditcoin.network"
    chain_id: int = 102031
    verifier_precompile: str = "0x0000000000000000000000000000000000000FD2"
    proof_api_url: str = os.getenv("ATTESTCOIN_PROOF_API_URL", "http://localhost:3100")
    trust_gate_contract: str = os.getenv("ATTESTCOIN_TRUST_GATE_CONTRACT", "")


class AttestcoinProofClient:
    """
    Thin proof-worker client.

    It intentionally does NOT declare a source fact verified from an HTTP response.
    HTTP obtains proof material; the canonical receipt is created only after a
    Creditcoin verification transaction has succeeded.
    """

    def __init__(self, config: AttestcoinConfig | None = None):
        self.config = config or AttestcoinConfig()

    def health(self, timeout: float = 3.0) -> dict[str, Any]:
        url = self.config.proof_api_url.rstrip("/") + "/api/v1/health"
        with urllib.request.urlopen(url, timeout=timeout) as response:
            return json.loads(response.read().decode())

    def proof_by_position(
        self,
        chain_key: int,
        block_height: int,
        tx_index: int,
        *,
        timeout: float = 20.0,
    ) -> dict[str, Any]:
        url = (
            self.config.proof_api_url.rstrip("/")
            + f"/api/v1/proof/{chain_key}/{block_height}/{tx_index}"
        )
        with urllib.request.urlopen(url, timeout=timeout) as response:
            return json.loads(response.read().decode())


class OnChainReceiptAdapter:
    """
    Converts a *confirmed* TrustGate contract event into a BountyOps receipt.
    Web3 transport is deliberately kept outside the trust model, making this
    adapter easy to wire to ethers/web3.py/CROO infrastructure.
    """

    @staticmethod
    def from_verified_event(
        requirement: EvidenceRequirement,
        *,
        source_tx_hash: str,
        source_block: int,
        verification_tx_hash: str,
        verifier_contract: str,
        transaction_index: int,
        decoded_claims: dict[str, Any],
        proof_digest: str,
        verified_at_unix: int | None = None,
    ) -> EvidenceReceipt:
        return EvidenceReceipt(
            requirement_name=requirement.name,
            chain_key=requirement.chain_key,
            source_tx_hash=source_tx_hash,
            source_block=source_block,
            verification_tx_hash=verification_tx_hash,
            verifier_contract=verifier_contract,
            transaction_index=transaction_index,
            verified_at_unix=int(time.time()) if verified_at_unix is None else verified_at_unix,
            receipt_status=1,
            decoded_claims=decoded_claims,
            proof_digest=proof_digest,
        )
