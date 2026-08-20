# BountyOps Verified Execution

> "BountyOps adds Verified Execution to CROO:
> autonomous workers refuse to act until required cross-chain facts are
> cryptographically verified through Attestcoin/Creditcoin."

BountyOps shows a real CROO paid order that did not execute blindly. The worker
blocked first, waited for a real source-chain authorization to be attested, then
unlocked only after Creditcoin emitted `EvidenceAccepted`.

```text
CROO ORDER
  -> BLOCKED
  -> ATTESTCOIN PROOF
  -> CREDITCOIN VERIFIED
  -> BOUNTYOPS EXECUTES
  -> CROO DELIVERY ACCEPTED
```

## Real Proof

| Item | Value |
| --- | --- |
| TrustGate | `0x33145C082811c5E88ce055DAD816aE540a89da94` |
| Source tx | `0xf8b558f2dd6161ab02ae8672f4127c15331652867f3fc2cfa9249f1a23676c67` |
| Creditcoin verification tx | `0x644834f07a3a20e909ce5472d41dc10c210a702e04fcd8b63c73a7bf779cb8a4` |
| EvidenceAccepted | confirmed, Creditcoin block `5343640` |
| CROO delivery | `84df62bc-7136-4183-9070-677446195526`, status `accepted` |

Explorer links and public lifecycle evidence are in
[`docs/TESTNET_PROOF.md`](docs/TESTNET_PROOF.md).

## Demo

The demo video is already rendered:

```text
dist/demo_video/bountyops_verified_execution_demo_v2.mp4
```

The dashboard replay is static-safe and uses the completed real E2E evidence. It
does not submit blockchain transactions, call wallet write paths, or use CROO
secrets.

```bash
python3 -m http.server 8080
open http://127.0.0.1:8080/demo/trust_console.html
```

## Architecture

```mermaid
flowchart TD
    A["CROO paid order"] --> B["Trust policy"]
    B --> C{"Evidence receipt exists?"}
    C -- "No" --> D["WAITING_FOR_EVIDENCE"]
    D --> E["SourceEvidenceEmitter on Sepolia"]
    E --> F["Attestcoin proof"]
    F --> G["Creditcoin USC verifier 0x0FD2"]
    G --> H["BountyOpsTrustGate EvidenceAccepted"]
    H --> I["Trust policy VERIFIED"]
    I --> J["run_bountyops(...)"]
    J --> K["CROO delivery accepted"]
```

## Local Checks

```bash
forge build
forge test -vvv
PYTHONPATH=src python3 -m pytest -q
./scripts/local_smoke_demo.sh
python3 scripts/pre_submission_check.py
```

## Scope

This is the hackathon release package for the completed BountyOps x
Attestcoin/Creditcoin E2E. It preserves public verification evidence and excludes
SDK keys, private keys, wallet secrets, and unnecessary infrastructure details.
