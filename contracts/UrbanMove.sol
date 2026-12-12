// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.24;

// One taxi booking per deployment, using local test Ether only.
contract UrbanMove {
    enum Status { Available, Booked, Completed, Paid }

    address public passenger;
    address payable public driver;
    uint256 public fare;
    bytes32 public journeyHash;
    Status public status;

    event RideBooked(address indexed passenger, address indexed driver, uint256 fare);
    event RideCompleted(bytes32 journeyHash);
    event PaymentReleased(address indexed driver, uint256 fare);

    function bookRide(address payable selectedDriver) external payable {
        require(status == Status.Available, "Ride already booked");
        require(selectedDriver != address(0), "Invalid driver");
        require(selectedDriver != msg.sender, "Driver cannot be passenger");
        require(msg.value > 0, "Fare must be greater than zero");

        passenger = msg.sender;
        driver = selectedDriver;
        fare = msg.value;
        status = Status.Booked;
        emit RideBooked(passenger, driver, fare);
    }

    function completeRide(bytes32 recordHash) external {
        require(status == Status.Booked, "Ride is not booked");
        require(msg.sender == driver, "Only driver can complete");
        require(recordHash != bytes32(0), "Invalid journey hash");

        journeyHash = recordHash;
        status = Status.Completed;
        emit RideCompleted(recordHash);
    }

    function releasePayment() external {
        require(status == Status.Completed, "Ride is not completed");
        require(msg.sender == passenger, "Only passenger can release");

        // Update the state before transferring funds to prevent repeated payment.
        status = Status.Paid;
        (bool success, ) = driver.call{value: fare}("");
        require(success, "Payment failed");
        emit PaymentReleased(driver, fare);
    }
}
