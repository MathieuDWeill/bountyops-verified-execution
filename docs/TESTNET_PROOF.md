# Testnet Proof

Status: **complete: real Creditcoin proof and real CROO delivery confirmed**.

This file records only public, explorer-verifiable facts and public-safe CROO lifecycle evidence from the completed end-to-end run.

## Execution Snapshot

Checked on 2026-08-20 without printing or committing secrets.

- No `.env`, private key, CROO SDK key or requester key is committed in this repo.
- Public deployer address: `0x52579432De52f0A8b06262c98963931dC587E38B`.
- Source chain used: Ethereum Sepolia, chain id `11155111`.
- Creditcoin public RPC currently reachable at `https://rpc.cc3-testnet.creditcoin.network`, chain id `102031`.
- Proof builder used: `https://prover.cc3-testnet.creditcoin.network`.

The Creditcoin deployer wallet was funded after the initial audit. A real CROO buyer key ending in `5497` was found locally without printing or committing it. The trusted provider worker received a real `ORDER_PAID`, blocked in `WAITING_FOR_EVIDENCE`, then executed and delivered only after a real Attestcoin/Creditcoin verification emitted `EvidenceAccepted`.

## Target

- Requested Creditcoin USC testnet chain id in the original mission: `102033`
- Currently reachable official Creditcoin testnet RPC checked locally: `102031`
- Native query verifier precompile: `0x0000000000000000000000000000000000000FD2`
- Source-chain demo contract: `SourceEvidenceEmitter`
- Creditcoin contract: `BountyOpsTrustGate`

## Official Protocol References Checked

- Creditcoin USC docs: https://docs.creditcoin.org/creditcoin-usc
- Attestcoin protocol docs: https://docs.creditcoin.org/attestcoin-protocol
- Official examples repo: https://github.com/gluwa/usc-testnet-bridge-examples

## Evidence

| Item | Value |
| --- | --- |
| Source testnet | Ethereum Sepolia, chain id `11155111`, Creditcoin source chain key `1` |
| SourceEvidenceEmitter deployment tx | `0x24c60d272882c5e4679e9270787f15bdcc6b00e0f9066e6046e6836d4ef52670` |
| SourceEvidenceEmitter deployment block | `11529815` |
| SourceEvidenceEmitter address | `0x43997EB2cB18910D4985DCd838543ba788286659` |
| Source authorization tx hash | `0xf8b558f2dd6161ab02ae8672f4127c15331652867f3fc2cfa9249f1a23676c67` |
| Source block number | `11530076` |
| Source transaction index | `102` |
| BountyAuthorized order bytes32 | `0x26a52adef8d27c03d30fa5de89f49bb1a243799e2118d400bbc8a8750bf6cd08` |
| BountyAuthorized task digest | `0xb5177b8e7a9a6ed2071427d13d481f39e0894db463710dbd0532384a1485fe85` |
| Creditcoin USC RPC | `https://rpc.cc3-testnet.creditcoin.network` |
| Creditcoin chain id | `102031` |
| BountyOpsTrustGate deployment tx | `0x7368ad2bc3b0bc1fb5c1168545310e13334110517424ad72d97154eb2edbec3d` |
| BountyOpsTrustGate deployment block | `5343381` |
| BountyOpsTrustGate address | `0x33145C082811c5E88ce055DAD816aE540a89da94` |
| Creditcoin verification tx hash | `0x644834f07a3a20e909ce5472d41dc10c210a702e04fcd8b63c73a7bf779cb8a4` |
| Creditcoin verification block | `5343640` |
| Native verifier log | `0x0000000000000000000000000000000000000FD2`, chain key `1`, source block `11530076`, tx index `102` |
| EvidenceAccepted status | Success, `EvidenceAccepted` emitted by `0x33145C082811c5E88ce055DAD816aE540a89da94` |
| EvidenceAccepted evidence id | `0xd1c46eca928fb52ea02a687cd6496cfa09e687189016af81ae120073b9bd745f` |
| EvidenceAccepted digest | `0x3053e0f26958bec7539730c6002e19611494baaa775b12fba0b6609a64ef604f` |
| Explorer URL for SourceEvidenceEmitter deployment | `https://sepolia.etherscan.io/tx/0x24c60d272882c5e4679e9270787f15bdcc6b00e0f9066e6046e6836d4ef52670` |
| Explorer URL for source authorization tx | `https://sepolia.etherscan.io/tx/0xf8b558f2dd6161ab02ae8672f4127c15331652867f3fc2cfa9249f1a23676c67` |
| Explorer URL for TrustGate deployment | `https://creditcoin-testnet.blockscout.com/tx/0x7368ad2bc3b0bc1fb5c1168545310e13334110517424ad72d97154eb2edbec3d` |
| Explorer URL for Creditcoin verification tx | `https://creditcoin-testnet.blockscout.com/tx/0x644834f07a3a20e909ce5472d41dc10c210a702e04fcd8b63c73a7bf779cb8a4` |
| CROO negotiation id | `9edfa84e-ea95-4088-97a3-6bba19830747` |
| CROO order id | `309537b9-d304-4ccb-ad41-b096b55f81af` |
| CROO pay tx hash | `0xb50fd2241650097843f39fa995027e877cfeec56ab4630c51bf5efdb61804fa3` |
| CROO delivery id / status | `84df62bc-7136-4183-9070-677446195526`, `accepted` |

## CROO Lifecycle Evidence

- `NEGOTIATION_CREATED`: `9edfa84e-ea95-4088-97a3-6bba19830747`.
- `ORDER_PAID`: `309537b9-d304-4ccb-ad41-b096b55f81af`.
- First worker decision: `BLOCKED`, reason `missing_attested_receipt`.
- Real source proof submitted and `EvidenceAccepted` confirmed on Creditcoin.
- Same order replayed through trusted worker: `Trust policy passed`.
- Delivery: `Successfully delivered result`, CROO order status `completed`, delivery status `accepted`.

## Runbook

1. Deploy `contracts/SourceEvidenceEmitter.sol` to a supported source testnet.
2. Deploy `contracts/BountyOpsTrustGate.sol` to Creditcoin USC testnet.
3. Emit `BountyAuthorized(orderId, buyer, taskDigest)` for the CROO order.
4. Wait until the source block is attested by Creditcoin.
5. Generate proof material using the official USC proof builder.
6. Submit `verifyEvidence(...)` to `BountyOpsTrustGate`.
7. Ingest the emitted `EvidenceAccepted` event into `data/trust_receipts/{order_id}.json`.
8. Run the trusted CROO provider worker; the same order should move `BLOCKED -> VERIFIED -> EXECUTED -> DELIVERED`.
