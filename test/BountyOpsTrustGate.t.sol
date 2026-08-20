// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import "../contracts/BountyOpsTrustGate.sol";
import "../contracts/INativeQueryVerifier.sol";

interface Vm {
    function etch(address target, bytes calldata newRuntimeBytecode) external;
    function expectRevert(bytes calldata revertData) external;
    function expectRevert(bytes4 revertData) external;
}

contract MockNativeQueryVerifier {
    function verifyAndEmit(
        uint64,
        uint64,
        bytes calldata,
        INativeQueryVerifier.MerkleProof calldata,
        INativeQueryVerifier.ContinuityProof calldata
    ) external pure returns (bool) {
        return true;
    }

    function calculateTxIndex(
        INativeQueryVerifier.MerkleProof calldata merkleProof
    ) external pure returns (uint64 index) {
        uint64 bit = 1;
        for (uint256 i = 0; i < merkleProof.siblings.length; ++i) {
            if (merkleProof.siblings[i].isLeft) index |= bit;
            bit <<= 1;
        }
    }
}

contract FailingNativeQueryVerifier {
    function verifyAndEmit(
        uint64,
        uint64,
        bytes calldata,
        INativeQueryVerifier.MerkleProof calldata,
        INativeQueryVerifier.ContinuityProof calldata
    ) external pure returns (bool) {
        return false;
    }

    function calculateTxIndex(
        INativeQueryVerifier.MerkleProof calldata merkleProof
    ) external pure returns (uint64 index) {
        uint64 bit = 1;
        for (uint256 i = 0; i < merkleProof.siblings.length; ++i) {
            if (merkleProof.siblings[i].isLeft) index |= bit;
            bit <<= 1;
        }
    }
}

contract BountyOpsTrustGateTest {
    Vm private constant vm = Vm(address(uint160(uint256(keccak256("hevm cheat code")))));
    address private constant verifier = 0x0000000000000000000000000000000000000FD2;

    BountyOpsTrustGate private gate;

    function setUp() public {
        vm.etch(verifier, address(new MockNativeQueryVerifier()).code);
        gate = new BountyOpsTrustGate();
    }

    function _siblings() internal pure returns (INativeQueryVerifier.MerkleProofEntry[] memory items) {
        items = new INativeQueryVerifier.MerkleProofEntry[](1);
        items[0] = INativeQueryVerifier.MerkleProofEntry({hash: bytes32(uint256(1)), isLeft: true});
    }

    function testAcceptsVerifiedEvidence() public {
        bytes32 orderId = keccak256("order-1");
        bytes32 evidenceId = gate.verifyEvidence(
            orderId,
            1,
            100,
            hex"1234",
            bytes32(uint256(2)),
            _siblings(),
            bytes32(uint256(3)),
            new bytes32[](1),
            1,
            orderId
        );
        require(gate.processed(evidenceId), "evidence not processed");
    }

    function testRejectsReplay() public {
        bytes32 orderId = keccak256("order-1");
        bytes32 evidenceId = gate.verifyEvidence(
            orderId,
            1,
            100,
            hex"1234",
            bytes32(uint256(2)),
            _siblings(),
            bytes32(uint256(3)),
            new bytes32[](1),
            1,
            orderId
        );
        vm.expectRevert(abi.encodeWithSelector(BountyOpsTrustGate.AlreadyProcessed.selector, evidenceId));
        gate.verifyEvidence(
            orderId,
            1,
            100,
            hex"1234",
            bytes32(uint256(2)),
            _siblings(),
            bytes32(uint256(3)),
            new bytes32[](1),
            1,
            orderId
        );
    }

    function testRejectsFailedSourceTransaction() public {
        bytes32 orderId = keccak256("order-1");
        vm.expectRevert(BountyOpsTrustGate.SourceTransactionFailed.selector);
        gate.verifyEvidence(
            orderId,
            1,
            100,
            hex"1234",
            bytes32(uint256(2)),
            _siblings(),
            bytes32(uint256(3)),
            new bytes32[](1),
            0,
            orderId
        );
    }

    function testRejectsMalformedOrderBinding() public {
        bytes32 orderId = keccak256("order-1");
        bytes32 otherOrderId = keccak256("order-2");
        vm.expectRevert(abi.encodeWithSelector(BountyOpsTrustGate.OrderMismatch.selector, orderId, otherOrderId));
        gate.verifyEvidence(
            orderId,
            1,
            100,
            hex"1234",
            bytes32(uint256(2)),
            _siblings(),
            bytes32(uint256(3)),
            new bytes32[](1),
            1,
            otherOrderId
        );
    }

    function testRejectsVerifierFailure() public {
        vm.etch(verifier, address(new FailingNativeQueryVerifier()).code);
        bytes32 orderId = keccak256("order-1");
        vm.expectRevert(BountyOpsTrustGate.VerificationFailed.selector);
        gate.verifyEvidence(
            orderId,
            1,
            100,
            hex"1234",
            bytes32(uint256(2)),
            _siblings(),
            bytes32(uint256(3)),
            new bytes32[](1),
            1,
            orderId
        );
    }
}
