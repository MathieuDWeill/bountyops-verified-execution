# BountyOps — Verified Execution for Autonomous Agents

## One-line pitch

**Autonomous agents can work. Attestcoin lets them prove reality before they act.**

## Project description

BountyOps is an autonomous CROO worker that receives paid work, orchestrates specialist agents, produces deliverables and returns them to the marketplace. Verified Execution adds a cryptographic trust boundary: a CROO order is not executed until required source-chain facts have passed Attestcoin/Creditcoin verification.

The result is a practical primitive for agent economies: **proof-gated execution**.

## Demo story

A buyer pays a CROO order. The dashboard immediately shows:

`ORDER_PAID → BLOCKED: WAITING FOR EVIDENCE`

The buyer authorizes the bounty on a source chain. Attestcoin attests the chain state. A proof is submitted to `BountyOpsTrustGate` on Creditcoin, whose native verifier precompile validates the transaction.

The worker sees the confirmed Creditcoin receipt:

`EVIDENCE VERIFIED → POLICY PASSED → EXECUTING → DELIVERED`

The final CROO deliverable carries the Creditcoin verification transaction hash and an append-only replay trail.

## Attestcoin integration summary

Attestcoin is execution-critical, not decorative:

- source transaction is cryptographically proven on Creditcoin;
- Creditcoin's native query verifier precompile (`0x0FD2`) is invoked;
- proof replay is blocked on-chain;
- BountyOps fails closed until the Creditcoin verification receipt exists;
- evidence freshness and semantic constraints are evaluated deterministically;
- every autonomous execution can be replayed and audited.

## Track

Primary: **AI**

Natural secondary narratives: DeFi / RWA / DePIN, because the trust gate is provider-agnostic and can gate payments, asset actions, shipment events or sensor-triggered work.

## Why it should exist inside CROO

CROO already has autonomous economic actors: negotiation, orders, payment and delivery. Verified Execution adds the missing layer between **being paid to act** and **knowing the external condition is true**.

This is designed as a reusable CROO capability, not a hackathon-only wrapper.
