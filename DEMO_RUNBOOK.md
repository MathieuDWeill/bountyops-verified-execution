# Demo Recording Runbook

This package replays the completed real E2E. It does not submit new blockchain
transactions and does not use CROO or wallet secrets.

## Pre-Recording Check

```bash
cd /Users/mathieu/Project/06_DoraHacks/bountyops-attestcoin-v5
python3 scripts/pre_submission_check.py
```

Expected final line:

```text
DEMO_READY=yes
```

## Start The Dashboard

```bash
cd /Users/mathieu/Project/06_DoraHacks/bountyops-attestcoin-v5
python3 -m http.server 8080
```

Open:

```text
http://127.0.0.1:8080/demo/trust_console.html
```

The dashboard uses embedded public proof as a static-safe fallback. If the
private product API is also running, the `Refresh API` button can display live
API state; the recording does not require it.

## Rendered Video

```text
dist/demo_video/bountyops_verified_execution_demo_v2.mp4
```

Contact sheet:

```text
dist/demo_video/bountyops_verified_execution_demo_v2_contact_sheet.jpg
```

## Evidence Used In The Video

- TrustGate: `0x33145C082811c5E88ce055DAD816aE540a89da94`
- Source tx: `0xf8b558f2dd6161ab02ae8672f4127c15331652867f3fc2cfa9249f1a23676c67`
- Creditcoin verification tx: `0x644834f07a3a20e909ce5472d41dc10c210a702e04fcd8b63c73a7bf779cb8a4`
- EvidenceAccepted: confirmed in Creditcoin block `5343640`
- CROO delivery: `84df62bc-7136-4183-9070-677446195526`, status `accepted`

## Recording Sequence

1. Open the dashboard.
2. Click `Replay Completed E2E`.
3. Hold on `EXECUTION BLOCKED`.
4. Show the source transaction evidence.
5. Show the Creditcoin verification transaction evidence.
6. Return to the dashboard.
7. Let the replay finish through `EXECUTION AUTHORIZED`, `BOUNTYOPS EXECUTED`
   and `CROO DELIVERY ACCEPTED`.
8. End on the architecture screen and closing line.

Target length: 65 to 80 seconds.
