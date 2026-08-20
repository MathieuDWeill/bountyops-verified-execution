from __future__ import annotations

import hmac
import time
from dataclasses import dataclass
from typing import Any

from .models import EvidenceReceipt, EvidenceRequirement, TrustPolicy


@dataclass(frozen=True)
class RequirementResult:
    requirement: str
    ok: bool
    reason: str
    verification_tx_hash: str | None = None


class PolicyEvaluator:
    """Pure deterministic trust-policy evaluation. No LLM is in the trust path."""

    @staticmethod
    def _eq(expected: Any, actual: Any) -> bool:
        # Constant-time compare strings where practical; normal equality for typed values.
        if isinstance(expected, str) and isinstance(actual, str):
            return hmac.compare_digest(expected.lower(), actual.lower())
        return expected == actual

    def evaluate_requirement(
        self,
        requirement: EvidenceRequirement,
        receipt: EvidenceReceipt | None,
        *,
        now: int | None = None,
    ) -> RequirementResult:
        now = int(time.time()) if now is None else now

        if receipt is None:
            return RequirementResult(requirement.name, False, "missing_attested_receipt")

        if receipt.requirement_name != requirement.name:
            return RequirementResult(requirement.name, False, "receipt_requirement_mismatch")

        if receipt.chain_key != requirement.chain_key:
            return RequirementResult(requirement.name, False, "wrong_source_chain")

        if not receipt.verification_tx_hash:
            return RequirementResult(requirement.name, False, "missing_creditcoin_verification_tx")

        if not receipt.verifier_contract:
            return RequirementResult(requirement.name, False, "missing_verifier_contract")

        if receipt.receipt_status != 1:
            return RequirementResult(requirement.name, False, "source_transaction_failed")

        age = max(0, now - receipt.verified_at_unix)
        if age > requirement.max_age_seconds:
            return RequirementResult(
                requirement.name, False, f"evidence_stale:{age}s",
                receipt.verification_tx_hash
            )

        for key, expected in requirement.expected.items():
            if key not in receipt.decoded_claims:
                return RequirementResult(
                    requirement.name, False, f"missing_claim:{key}",
                    receipt.verification_tx_hash
                )
            if not self._eq(expected, receipt.decoded_claims[key]):
                return RequirementResult(
                    requirement.name, False, f"claim_mismatch:{key}",
                    receipt.verification_tx_hash
                )

        return RequirementResult(
            requirement.name, True, "verified_on_creditcoin",
            receipt.verification_tx_hash
        )

    def evaluate(
        self,
        policy: TrustPolicy,
        receipts: list[EvidenceReceipt],
        *,
        now: int | None = None,
    ) -> list[RequirementResult]:
        by_name = {r.requirement_name: r for r in receipts}
        return [
            self.evaluate_requirement(req, by_name.get(req.name), now=now)
            for req in policy.requirements
        ]
