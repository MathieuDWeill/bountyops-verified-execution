# Attestcoin / Creditcoin Integration

## Product Goal

BountyOps adds a deterministic trust boundary to CROO workers:

```text
paid CROO order -> evidence missing -> execution blocked
real Attestcoin/Creditcoin verification -> EvidenceAccepted -> execution allowed
```

The worker does not treat a local API response or LLM decision as the root of
trust. The root of trust is the confirmed Creditcoin USC verification
transaction.

## Configuration Used For The Completed Run

- Source testnet: Ethereum Sepolia, chain id `11155111`
- Creditcoin source chain key: `1`
- Creditcoin USC RPC used locally: `https://rpc.cc3-testnet.creditcoin.network`
- Creditcoin chain id observed: `102031`
- Native query verifier precompile: `0x0000000000000000000000000000000000000FD2`
- Proof builder used: `https://prover.cc3-testnet.creditcoin.network`
- TrustGate: `0x33145C082811c5E88ce055DAD816aE540a89da94`

The original target chain id was `102033`; during execution, the reachable
official testnet endpoint used for the successful run reported `102031`.

## Verified Flow

1. CROO emitted a real `ORDER_PAID`.
2. BountyOps evaluated the trust policy and returned `WAITING_FOR_EVIDENCE`.
3. `SourceEvidenceEmitter` emitted `BountyAuthorized` on Sepolia.
4. The source transaction was proven through the Attestcoin/Creditcoin proof
   flow.
5. `BountyOpsTrustGate.verifyEvidence(...)` called the native verifier
   precompile.
6. Creditcoin emitted the native verifier event and TrustGate emitted
   `EvidenceAccepted`.
7. The public receipt was ingested into the worker state.
8. The same CROO order became `VERIFIED`.
9. The existing `run_bountyops(...)` path executed.
10. CROO delivery was accepted.

## Public Transactions

- Source tx:
  `0xf8b558f2dd6161ab02ae8672f4127c15331652867f3fc2cfa9249f1a23676c67`
- Creditcoin verification tx:
  `0x644834f07a3a20e909ce5472d41dc10c210a702e04fcd8b63c73a7bf779cb8a4`
- EvidenceAccepted block: `5343640`

Full explorer links are recorded in `docs/TESTNET_PROOF.md`.

## Security Properties Demonstrated

- Fail closed before evidence exists.
- Source transaction success and expected order binding are checked before
  execution.
- Creditcoin verification receipt is required for policy pass.
- Evidence is bound to the CROO order id.
- Replay chain records the blocked, verified, executed and delivered states.
- Secrets are not needed for the public replay package.
