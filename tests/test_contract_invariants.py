from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_creditcoin_precompile_is_explicit():
    gate = (ROOT / "contracts/BountyOpsTrustGate.sol").read_text()
    verifier = (ROOT / "contracts/INativeQueryVerifier.sol").read_text()
    assert "0x0000000000000000000000000000000000000FD2" in verifier
    assert "NativeQueryVerifierLib.getVerifier()" in gate
    assert "verifyAndEmit" in gate


def test_replay_protection_exists():
    src = (ROOT / "contracts/BountyOpsTrustGate.sol").read_text()
    assert "mapping(bytes32 => bool) public processed" in src
    assert "AlreadyProcessed" in src
