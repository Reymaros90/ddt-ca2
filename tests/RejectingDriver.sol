// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.24;

import "../contracts/UrbanMove.sol";

// Test fixture only: demonstrates a driver address that refuses Ether.
contract RejectingDriver {
    function complete(address ride, bytes32 recordHash) external {
        UrbanMove(ride).completeRide(recordHash);
    }

    receive() external payable {
        revert("Test driver rejects payment");
    }
}
