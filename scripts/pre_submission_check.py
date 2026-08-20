#!/usr/bin/env python3
"""Validate the public hackathon release without touching blockchain state."""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ORDER_ID = "309537b9-d304-4ccb-ad41-b096b55f81af"
TRUST_GATE = "0x33145C082811c5E88ce055DAD816aE540a89da94"
SOURCE_TX = "0xf8b558f2dd6161ab02ae8672f4127c15331652867f3fc2cfa9249f1a23676c67"
CREDIT_TX = "0x644834f07a3a20e909ce5472d41dc10c210a702e04fcd8b63c73a7bf779cb8a4"
DELIVERY_ID = "84df62bc-7136-4183-9070-677446195526"

VIDEO = ROOT / "dist/demo_video/bountyops_verified_execution_demo_v2.mp4"
CONTACT_SHEET = ROOT / "dist/demo_video/bountyops_verified_execution_demo_v2_contact_sheet.jpg"
RECEIPT = ROOT / f"data/trust_receipts/{ORDER_ID}.json"
REPLAY = ROOT / f"data/trust_replay/{ORDER_ID}.jsonl"
DASHBOARD = ROOT / "demo/trust_console.html"
PROOF_DOC = ROOT / "docs/TESTNET_PROOF.md"

SECRET_RE = re.compile(
    r"(PRIVATE_KEY|MNEMONIC|SEED_PHRASE|CROO_SDK_KEY|REQUESTER_CROO_SDK_KEY)"
    r"\s*=\s*['\"]?[A-Za-z0-9_./:+\-]{12,}",
    re.IGNORECASE,
)


def fail(message: str) -> None:
    print(f"DEMO_READY=no: {message}")
    raise SystemExit(1)


def require_file(path: Path) -> None:
    if not path.exists():
        fail(f"missing {path.relative_to(ROOT)}")


def read_text(path: Path) -> str:
    require_file(path)
    return path.read_text(encoding="utf-8")


def validate_video() -> None:
    require_file(VIDEO)
    require_file(CONTACT_SHEET)
    try:
        raw = subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-select_streams",
                "v:0",
                "-show_entries",
                "stream=width,height,duration",
                "-of",
                "json",
                str(VIDEO),
            ],
            text=True,
        )
    except (FileNotFoundError, subprocess.CalledProcessError) as exc:
        fail(f"ffprobe failed: {exc}")

    stream = json.loads(raw)["streams"][0]
    duration = float(stream["duration"])
    if not 65 <= duration <= 80:
        fail(f"video duration out of range: {duration:.2f}s")
    if (stream["width"], stream["height"]) != (1920, 1080):
        fail(f"unexpected video resolution: {stream['width']}x{stream['height']}")
    print(f"video_ok duration={duration:.2f}s resolution=1920x1080")


def validate_receipt() -> None:
    data = json.loads(read_text(RECEIPT))
    receipt = data["receipts"][0]
    expected = {
        "source_tx_hash": SOURCE_TX,
        "verification_tx_hash": CREDIT_TX,
        "verifier_contract": TRUST_GATE,
        "receipt_status": 1,
    }
    for key, value in expected.items():
        if receipt.get(key) != value:
            fail(f"receipt mismatch for {key}")
    if receipt.get("decoded_claims", {}).get("order_id") != ORDER_ID:
        fail("receipt is not bound to expected CROO order")
    print("receipt_ok")


def validate_replay() -> None:
    previous = "GENESIS"
    rows = []
    for line in read_text(REPLAY).splitlines():
        row = json.loads(line)
        if row["prev_hash"] != previous:
            fail(f"replay chain broken at seq={row.get('seq')}")
        previous = row["event_hash"]
        rows.append(row)
    events = [row["event"] for row in rows]
    required = [
        "croo_order_paid",
        "trust_decision",
        "source_evidence_attested",
        "creditcoin_evidence_accepted",
        "bountyops_execution",
        "croo_delivery",
    ]
    for event in required:
        if event not in events:
            fail(f"replay missing {event}")
    print("replay_ok")


def validate_public_evidence() -> None:
    combined = "\n".join([
        read_text(DASHBOARD),
        read_text(PROOF_DOC),
        read_text(ROOT / "README.md"),
    ])
    for value in [TRUST_GATE, SOURCE_TX, CREDIT_TX, DELIVERY_ID, "EvidenceAccepted"]:
        if value not in combined:
            fail(f"public evidence missing {value}")
    if "sepolia.etherscan.io/tx/" not in combined:
        fail("source explorer link missing")
    if "creditcoin-testnet.blockscout.com/tx/" not in combined:
        fail("creditcoin explorer link missing")
    print("public_evidence_ok")


def validate_no_secrets() -> None:
    scanned = 0
    for path in ROOT.rglob("*"):
        if path.is_dir() or ".git" in path.parts or ".venv" in path.parts:
            continue
        if path.suffix in {".mp4", ".jpg", ".png", ".pyc"}:
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        scanned += 1
        match = SECRET_RE.search(text)
        if match:
            fail(f"possible secret in {path.relative_to(ROOT)}")
    print(f"secret_scan_ok files={scanned}")


def main() -> None:
    validate_video()
    validate_receipt()
    validate_replay()
    validate_public_evidence()
    validate_no_secrets()
    print("DEMO_READY=yes")


if __name__ == "__main__":
    main()
