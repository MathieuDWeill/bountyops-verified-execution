// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

/**
 * @notice Tiny source-chain demo contract. A buyer explicitly authorizes a
 * CROO order and commits to the task payload. The emitted transaction becomes
 * the cross-chain fact verified by Attestcoin/Creditcoin.
 */
contract SourceEvidenceEmitter {
    event BountyAuthorized(
        bytes32 indexed orderId,
        address indexed buyer,
        bytes32 indexed taskDigest
    );

    function authorizeBounty(
        bytes32 orderId,
        bytes32 taskDigest
    ) external {
        emit BountyAuthorized(orderId, msg.sender, taskDigest);
    }
}
