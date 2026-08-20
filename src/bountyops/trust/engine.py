from __future__ import annotations

from collections.abc import Callable
from dataclasses import asdict, dataclass
from typing import TypeVar

from .ledger import ReplayLedger
from .models import EvidenceReceipt, TrustPolicy, TrustState
from .policy import PolicyEvaluator, RequirementResult

T = TypeVar("T")


@dataclass(frozen=True)
class TrustDecision:
    state: TrustState
    policy_id: str
    results: tuple[RequirementResult, ...]
    reason: str

    @property
    def may_execute(self) -> bool:
        return self.state == TrustState.VERIFIED

    def to_dict(self) -> dict:
        return {
            "state": self.state.value,
            "policy_id": self.policy_id,
            "reason": self.reason,
            "may_execute": self.may_execute,
            "results": [asdict(r) for r in self.results],
        }


class TrustEngine:
    """
    Fail-closed gate between CROO ORDER_PAID and BountyOps execution.

    Important architectural property:
    the LLM/orchestrator cannot override this class. The gate is deterministic.
    """

    def __init__(
        self,
        *,
        evaluator: PolicyEvaluator | None = None,
        ledger: ReplayLedger | None = None,
    ):
        self.evaluator = evaluator or PolicyEvaluator()
        self.ledger = ledger or ReplayLedger()

    def decide(
        self,
        policy: TrustPolicy,
        receipts: list[EvidenceReceipt],
        *,
        now: int | None = None,
    ) -> TrustDecision:
        self.ledger.append("trust_check_started", {
            "policy_id": policy.policy_id,
            "receipt_count": len(receipts),
        })

        results = self.evaluator.evaluate(policy, receipts, now=now)
        passed = [r.ok for r in results]

        if not results:
            state = TrustState.VERIFIED
            reason = "policy_has_no_requirements"
        elif policy.require_all and all(passed):
            state = TrustState.VERIFIED
            reason = "all_attested_requirements_satisfied"
        elif not policy.require_all and any(passed):
            state = TrustState.VERIFIED
            reason = "minimum_attested_requirements_satisfied"
        else:
            state = TrustState.WAITING if policy.fail_closed else TrustState.REJECTED
            reason = "cryptographic_evidence_incomplete"

        decision = TrustDecision(state, policy.policy_id, tuple(results), reason)
        self.ledger.append("trust_decision", decision.to_dict())
        return decision

    def execute_if_verified(
        self,
        policy: TrustPolicy,
        receipts: list[EvidenceReceipt],
        operation: Callable[[], T],
        *,
        now: int | None = None,
    ) -> tuple[TrustDecision, T | None]:
        decision = self.decide(policy, receipts, now=now)
        if not decision.may_execute:
            self.ledger.append("execution_blocked", decision.to_dict())
            return decision, None

        self.ledger.append("execution_authorized", {
            "policy_id": policy.policy_id,
            "verification_txs": [
                r.verification_tx_hash for r in decision.results if r.verification_tx_hash
            ],
        })
        value = operation()
        self.ledger.append("execution_completed", {
            "policy_id": policy.policy_id,
            "result_type": type(value).__name__,
        })
        return decision, value
