from __future__ import annotations

from dataclasses import asdict, dataclass, field
from enum import Enum
from typing import Any


class TrustState(str, Enum):
    WAITING = "waiting_for_evidence"
    VERIFIED = "verified"
    REJECTED = "rejected"
    EXPIRED = "expired"


@dataclass(frozen=True)
class EvidenceRequirement:
    """One fact that must be cryptographically verified before execution."""

    name: str
    chain_key: int
    source_contract: str
    event_signature: str
    max_age_seconds: int = 900
    min_confirmations: int = 1
    expected: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class EvidenceReceipt:
    """
    Receipt produced after the Attestcoin / Creditcoin USC path verifies
    a source-chain transaction.

    `verification_tx_hash` is deliberately first-class: BountyOps does not
    treat a Python/API response as the root of trust.
    """

    requirement_name: str
    chain_key: int
    source_tx_hash: str
    source_block: int
    verification_tx_hash: str
    verifier_contract: str
    verified_at_unix: int
    transaction_index: int = 0
    receipt_status: int = 1
    decoded_claims: dict[str, Any] = field(default_factory=dict)
    proof_digest: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class TrustPolicy:
    """A CROO worker constitution for one class of jobs."""

    policy_id: str
    requirements: tuple[EvidenceRequirement, ...]
    require_all: bool = True
    fail_closed: bool = True
    max_total_age_seconds: int = 1800

    def to_dict(self) -> dict[str, Any]:
        return {
            "policy_id": self.policy_id,
            "requirements": [r.to_dict() for r in self.requirements],
            "require_all": self.require_all,
            "fail_closed": self.fail_closed,
            "max_total_age_seconds": self.max_total_age_seconds,
        }
