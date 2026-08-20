import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from bountyops.trust.engine import TrustEngine
from bountyops.trust.models import EvidenceReceipt, EvidenceRequirement, TrustPolicy, TrustState

REQ = EvidenceRequirement(
    name="buyer_authorization",
    chain_key=11155111,
    source_contract="0xSource",
    event_signature="BountyAuthorized(bytes32,address,bytes32)",
    max_age_seconds=300,
    expected={"buyer": "0xabc", "authorized": True},
)
POLICY = TrustPolicy("croo-test", (REQ,), fail_closed=True)


def receipt(now=1000, **claims):
    base = {"buyer": "0xabc", "authorized": True}
    base.update(claims)
    return EvidenceReceipt(
        requirement_name="buyer_authorization",
        chain_key=11155111,
        source_tx_hash="0xsource",
        source_block=99,
        verification_tx_hash="0xcreditcoin",
        verifier_contract="0xgate",
        verified_at_unix=now,
        transaction_index=4,
        receipt_status=1,
        decoded_claims=base,
        proof_digest="0xproof",
    )


def test_fail_closed_without_attestation():
    d = TrustEngine().decide(POLICY, [], now=1000)
    assert d.state == TrustState.WAITING
    assert not d.may_execute


def test_verified_receipt_unlocks_execution():
    d = TrustEngine().decide(POLICY, [receipt()], now=1000)
    assert d.state == TrustState.VERIFIED
    assert d.may_execute


def test_mismatched_claim_is_blocked():
    d = TrustEngine().decide(POLICY, [receipt(buyer="0xevil")], now=1000)
    assert not d.may_execute
    assert "claim_mismatch:buyer" in d.results[0].reason


def test_stale_receipt_is_blocked():
    d = TrustEngine().decide(POLICY, [receipt(now=1000)], now=1301)
    assert not d.may_execute
    assert d.results[0].reason.startswith("evidence_stale")


def test_failed_source_transaction_is_blocked():
    bad = receipt()
    bad = EvidenceReceipt(**{**bad.to_dict(), "receipt_status": 0})
    d = TrustEngine().decide(POLICY, [bad], now=1000)
    assert not d.may_execute


def test_operation_never_runs_before_verification():
    calls = []
    _decision, value = TrustEngine().execute_if_verified(
        POLICY, [], lambda: calls.append("ran"), now=1000
    )
    assert value is None
    assert calls == []
