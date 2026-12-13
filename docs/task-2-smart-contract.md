# Task 2 – Smart Contracts for Taxi Booking and Fare Payments

## 2.1 Four design principles

The design follows the four principles in Distributed Digital Transactions. The prototype covers a single taxi booking per contract deployment, with two participants and local test Ether. No real taxi fare or live network is involved.

### Principle 1 – Design Before Coding

The contract is designed before implementation because deployed blockchain code is not normally editable in place. The intended lifecycle, information, functions and business rules must be understood and tested before production use. UrbanMove defines four states: Available, Booked, Completed and Paid. The passenger deposits an agreed positive fare when booking; the nominated driver records completion; the passenger confirms completion and triggers automatic release of the fare to the driver. This design deliberately excludes cancellation and dispute handling from the prototype.

![Booking and payment lifecycle](../diagrams/booking-flow.png)

### Principle 2 – Identify Users and Use Cases

| User | Use case | Input and output |
| --- | --- | --- |
| Passenger | Book a taxi | Designated driver address and test Ether; a funded booking. |
| Driver | Mark journey completed | SHA-256 digest of a fictional journey record; completion status. |
| Passenger | Confirm journey and release payment | A signed call; transfer of the deposited fare to the driver. |
| Passenger or driver | View booking details | Read-only getters returning the recorded status, participants, fare and digest. |

The contract acts as the intermediary enforcing payment rules. In the actual demonstration, Remix submitted transactions through Ganache's unlocked local test accounts. MetaMask was separately funded and used for a local transfer; the direct Remix–MetaMask connection was not established. The prototype assumes the company has already checked the driver's identity and licence outside the contract; control of a wallet does not establish a taxi licence.

### Principle 3 – Define Data, Roles, Rules and Transactions

| Data asset | Solidity type | Purpose |
| --- | --- | --- |
| passenger | address | Account that funds and confirms the booking. |
| driver | address payable | Designated account receiving payment. |
| fare | uint256 | Agreed test fare in wei, retained as a historical value after payment. |
| journeyHash | bytes32 | SHA-256 digest of a synthetic journey record. |
| status | Status (enum) | Current stage of the booking. |

The booking must be available, the driver's address must be non-zero and different from the passenger, and the fare must be positive. Only the assigned driver can mark a booked journey as completed, and the digest must be non-zero. Only the passenger can release the fare after completion. Successful payment changes the state before transferring Ether; if transfer fails, the transaction reverts, leaving the fare held and the state Completed. A second release is rejected. The design applies the check–state update–external interaction sequence to avoid a repeated release through a callback.

The three state-changing functions are recorded as transactions. Events record the successful booking, completion and payment. Public variables generate read-only getter functions; reading through `eth_call` does not itself create a blockchain transaction. The digest provides a check against a reference record but cannot establish whether a journey occurred or whether its source data were true.

### Principle 4 – Create a Smart Contract Diagram

![UrbanMove smart contract diagram](../diagrams/contract-design.png)

The diagram extends a traditional UML class representation with an explicit rules compartment, as demonstrated in Lecture 6, slides 12–15. It identifies the contract, assets, access and execution rules, and operations. It provides the blueprint for the implementation below.

## 2.2 Solidity implementation

The complete source is [UrbanMove.sol](../contracts/UrbanMove.sol). It uses Solidity 0.8.24, public state variables, an enumeration, payable transactions, `require` checks, events and `msg.sender` to distinguish participants. There are no external libraries. `bookRide()` holds the deposited fare, `completeRide()` records the driver's completion claim, and `releasePayment()` transfers the held fare automatically when the passenger calls it under the agreed conditions.

Python uses the SHA-256 hashing technique studied in Tutorial 1 to create and check the synthetic record. The [Python script](../python/verify_journey.py) hashes the exact file bytes; the resulting `0x`-prefixed 32-byte value is passed to the contract. The [shell script](../scripts/verify_journey.sh) automates this command. The sample fare is 0.01 test ETH (10,000,000,000,000,000 wei). This fixed sample is not a regulated taxi fare.

## 2.3 Immutability, transparency and decentralisation

- **Immutability:** a confirmed transaction history on a suitably secured blockchain makes retrospective alteration difficult. The booking, completion digest and release events provide an audit trail. The current contract state can change only through permitted transitions; the historical record remains available subject to the network's guarantees (Yaga et al., 2018).
- **Transparency:** participants can inspect the booking state and transaction receipts and verify whether the agreed test fare was sent to the designated address. The rules are visible in the source code. However, transparent wallet addresses and amounts may create privacy risks, and a public ledger does not authenticate physical journeys.
- **Decentralisation:** in a real decentralised blockchain, independent nodes can verify the same contract rules without a single operator controlling the settlement ledger. The contract can automate payment after the required user action, reducing manual reconciliation. This benefit depends on the network and governance model. Ganache is a local simulator and does not demonstrate real decentralised consensus. A traditional database may remain preferable for centrally controlled operational records (Wüst and Gervais, 2018).

Smart contracts can enforce coded conditions but cannot independently observe an external event; a participant must submit the journey confirmation (ethereum.org, 2026). Network fees, key loss and code errors remain risks. This narrow proof of concept has no recovery mechanism if a participant refuses to act or the designated driver cannot receive payment. It is not suitable for real funds or production operation. No claim is made that payments are always faster or cheaper.

## 2.4 Execution and evidence

Follow [the execution guide](execution-guide.md) to compile, deploy and exercise the contract using Remix, Ganache and MetaMask. The guide lists the expected outcomes for all intended state transitions and explicit rejection rules. The optional [Python integration runner](../tests/test_contract.py) runs 18 checks against a disposable Ganache chain and prints actual transaction hashes.

**Observed results (12–13 December 2026):** Solidity 0.8.24 compiled successfully with Shanghai and optimisation disabled. Remix deployed the contract through the external Ganache HTTP provider. All four lifecycle states were observed, including successful booking, completion and payment of 0.01 test ETH. Eight manual negative scenarios produced expected gas-estimation failures; the transactions were cancelled rather than broadcast. The automated Ganache runner subsequently passed all 18 checks, including explicit revert reasons, failed transaction receipts, event signatures, state and balance assertions, and verification of the on-chain journey digest. The Jupyter notebook passed all three checks, and Python and shell verification returned MATCH. See [integration results](../screenshots/20-automated-integration-tests.png), [evidence index](../screenshots/README.md) and [final presentation](UrbanMove_Poster_Final.pptx). MetaMask was demonstrated independently on the same local chain; its direct connection to Remix remained unresolved. These results are limited to the tested scenarios and do not constitute a security audit.

## References

The three main technical references and the supporting legal sources are listed in [Task 1](task-1-blockchain-analysis.md#references).
