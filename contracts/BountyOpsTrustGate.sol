// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import {INativeQueryVerifier, NativeQueryVerifierLib} from "./INativeQueryVerifier.sol";

/**
 * @title BountyOpsTrustGate
 * @notice Creditcoin-side trust boundary for autonomous CROO workers.
 *
 * CROO/BountyOps never treats an API response as authoritative. A source-chain
 * transaction must first pass Creditcoin's native USC verifier, after which this
 * contract emits a compact, replay-protected receipt that the worker can consume.
 */
contract BountyOpsTrustGate {
    INativeQueryVerifier public immutable VERIFIER;

    mapping(bytes32 => bool) public processed;
    mapping(bytes32 => bytes32) public verifiedEvidenceDigest;

    event EvidenceAccepted(
        bytes32 indexed evidenceId,
        bytes32 indexed orderId,
        uint64 indexed chainKey,
        uint64 blockHeight,
        uint64 transactionIndex,
        bytes32 evidenceDigest
    );

    error AlreadyProcessed(bytes32 evidenceId);
    error VerificationFailed();
    error SourceTransactionFailed();
    error OrderMismatch(bytes32 expected, bytes32 actual);

    constructor() {
        VERIFIER = NativeQueryVerifierLib.getVerifier();
    }

    function verifyEvidence(
        bytes32 orderId,
        uint64 chainKey,
        uint64 blockHeight,
        bytes calldata encodedTransaction,
        bytes32 merkleRoot,
        INativeQueryVerifier.MerkleProofEntry[] calldata siblings,
        bytes32 lowerEndpointDigest,
        bytes32[] calldata continuityRoots,
        uint8 sourceReceiptStatus,
        bytes32 decodedOrderId
    ) external returns (bytes32 evidenceId) {
        if (sourceReceiptStatus != 1) revert SourceTransactionFailed();
        if (decodedOrderId != orderId) revert OrderMismatch(orderId, decodedOrderId);

        INativeQueryVerifier.MerkleProof memory merkleProof =
            INativeQueryVerifier.MerkleProof({
                root: merkleRoot,
                siblings: siblings
            });
        uint64 transactionIndex = VERIFIER.calculateTxIndex(merkleProof);
        evidenceId = keccak256(
            abi.encode(chainKey, blockHeight, transactionIndex, orderId)
        );
        if (processed[evidenceId]) revert AlreadyProcessed(evidenceId);

        INativeQueryVerifier.ContinuityProof memory continuityProof =
            INativeQueryVerifier.ContinuityProof({
                lowerEndpointDigest: lowerEndpointDigest,
                roots: continuityRoots
            });

        bool ok = VERIFIER.verifyAndEmit(
            chainKey,
            blockHeight,
            encodedTransaction,
            merkleProof,
            continuityProof
        );
        if (!ok) revert VerificationFailed();

        // Attestcoin proves inclusion/continuity. App-specific decoding of the
        // encoded transaction must additionally validate receipt success and
        // expected event semantics before production use.
        bytes32 digest = keccak256(encodedTransaction);
        processed[evidenceId] = true;
        verifiedEvidenceDigest[evidenceId] = digest;

        emit EvidenceAccepted(
            evidenceId,
            orderId,
            chainKey,
            blockHeight,
            transactionIndex,
            digest
        );
    }
}
