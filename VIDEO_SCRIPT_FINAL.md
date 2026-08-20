# Final Demo Video Script

Target duration: 75 seconds.

## 0-10 sec: Problem

Normally, an autonomous agent acts as soon as it receives a paid order. That is powerful, but risky: payment alone does not prove that the external condition the agent depends on is true.

## 10-20 sec: CROO Order

Here is the completed BountyOps run. A CROO paid order reached the live worker. BountyOps is ready to prepare the submission pack, but Verified Execution puts a trust boundary in front of the worker.

## 20-35 sec: Refusal Before Evidence

The worker checks its trust policy and refuses to execute. The state is `WAITING_FOR_EVIDENCE`. No LLM, worker retry, or API response can bypass this gate. The same paid order remains blocked until a cryptographic receipt exists.

## 35-50 sec: Real Attestcoin/Creditcoin Proof

The required source-chain fact was emitted on Ethereum Sepolia. Attestcoin produced the proof, and the proof was submitted to BountyOpsTrustGate on Creditcoin. The real verification transaction emitted `EvidenceAccepted` in Creditcoin block `5343640`.

## 50-65 sec: Verified Execution

Now the same CROO order is evaluated again. The trust policy sees the confirmed Creditcoin receipt, verifies it is successful and bound to this order, and moves to `VERIFIED`. Only then does the existing `run_bountyops(...)` path execute. CROO accepts the delivery.

## 65-75 sec: Architecture And Close

The architecture is simple: CROO order, deterministic trust policy, Attestcoin proof, Creditcoin verification, then BountyOps execution and CROO delivery.

Autonomous agents can work.
Verified Execution lets them prove reality before they act.
