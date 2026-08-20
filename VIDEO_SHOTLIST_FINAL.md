# Final Demo Shot List

Record one browser window and one terminal window. Keep the browser at `http://127.0.0.1:8000/demo/trust-console`.

## Shot 1: Problem And Title

- Browser tab: BountyOps Verified Execution dashboard.
- URL/page: `http://127.0.0.1:8000/demo/trust-console`.
- What to click: nothing.
- What should appear: title, CROO x Attestcoin x Creditcoin label, core story.
- Narration: "Normally, an autonomous agent acts as soon as it receives a paid order. BountyOps adds a trust boundary before execution."
- Duration: 0-10 seconds.

## Shot 2: Start Replay

- Browser tab: same dashboard.
- URL/page: same.
- What to click: `Replay Completed E2E`.
- What should appear: `CROO / ORDER RECEIVED` becomes active.
- Narration: "This is the real completed E2E replay. It does not create new transactions; it visualizes the completed run."
- Duration: 10-20 seconds.

## Shot 3: Blocked State

- Browser tab: same dashboard.
- URL/page: same.
- What to click: nothing.
- What should appear: `TRUST POLICY / External evidence required`, then `BLOCKED / WAITING FOR EVIDENCE`.
- Narration: "The live worker received the paid CROO order, checked the policy, and refused to execute because the attested receipt was missing."
- Duration: 20-35 seconds.

## Shot 4: Real Proof Evidence

- Browser tab: same dashboard.
- URL/page: same.
- What to click: open the `Source tx` link in a new tab, then return; open the `Creditcoin tx` link in a new tab, then return.
- What should appear: Sepolia source transaction, Creditcoin verification transaction, `EvidenceAccepted` shown on the dashboard.
- Narration: "The external fact was emitted on Sepolia. Attestcoin produced the proof, and Creditcoin verified it through the TrustGate. The EvidenceAccepted event is confirmed in block 5343640."
- Duration: 35-50 seconds.

## Shot 5: Verified Execution

- Browser tab: dashboard.
- URL/page: `http://127.0.0.1:8000/demo/trust-console`.
- What to click: nothing.
- What should appear: `TRUST POLICY / VERIFIED`, `BOUNTYOPS / EXECUTING`, `CROO / DELIVERY ACCEPTED`.
- Narration: "After the Creditcoin receipt exists, the same order becomes verified. Only then does the existing BountyOps execution path run, and CROO accepts the delivery."
- Duration: 50-65 seconds.

## Shot 6: Architecture And Close

- Browser tab: dashboard.
- URL/page: same.
- What to click: nothing.
- What should appear: architecture panel and real evidence panel.
- Narration: "CROO order, deterministic trust policy, Attestcoin proof, Creditcoin verification, BountyOps execution, CROO delivery. Autonomous agents can work. Verified Execution lets them prove reality before they act."
- Duration: 65-75 seconds.
