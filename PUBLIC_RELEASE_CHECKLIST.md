# Public Release Checklist

Status: release candidate prepared; public push intentionally not performed.

## Must Preserve

- Core message:
  "BountyOps adds Verified Execution to CROO:
  autonomous workers refuse to act until required cross-chain facts are
  cryptographically verified through Attestcoin/Creditcoin."
- Demo sequence:
  `CROO ORDER -> BLOCKED -> ATTESTCOIN PROOF -> CREDITCOIN VERIFIED -> BOUNTYOPS EXECUTES -> CROO DELIVERY ACCEPTED`
- Public proof references:
  - TrustGate: `0x33145C082811c5E88ce055DAD816aE540a89da94`
  - Source tx: `0xf8b558f2dd6161ab02ae8672f4127c15331652867f3fc2cfa9249f1a23676c67`
  - Creditcoin verification tx: `0x644834f07a3a20e909ce5472d41dc10c210a702e04fcd8b63c73a7bf779cb8a4`
  - EvidenceAccepted block: `5343640`
  - CROO order lifecycle: blocked before evidence, verified after Creditcoin acceptance, executed, delivered, accepted

## Must Exclude

- CROO SDK keys and requester keys.
- Wallet private keys, mnemonics, seed phrases and faucet-only operational notes.
- `.env` files, host environment files and local secret files.
- Private repository remotes, deployment usernames and unnecessary infrastructure details.
- Buyer-targeting, pricing strategy or private sales workflows that are unrelated to the public hackathon proof.

## Prepared Files

- `README.md`
- `docs/TESTNET_PROOF.md`
- `VIDEO_SCRIPT_FINAL.md`
- `VIDEO_SHOTLIST_FINAL.md`
- `DEMO_RUNBOOK.md`
- `docs/BUILDC_CTC_SUBMISSION.md`
- `docs/CROO_PITCH.md`
- `FINAL_AUDIT.md`
- `PUBLIC_RELEASE_CHECKLIST.md`

## Manual Release Steps

1. Review the final public diff from the private repository.
2. Publish this sanitized `bountyops-attestcoin-v5` package only after review.
3. Re-run the secret scan on the public repository before publishing.
4. Push the public repository only after the sanitized diff is reviewed.
5. Record the public commit hash in the DoraHacks submission once published.
