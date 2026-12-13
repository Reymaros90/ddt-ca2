# UrbanMove Blockchain

CA2 - Distributed Digital Transactions. UrbanMove explores blockchain-based taxi booking, journey record integrity and fare settlement through a fictional consultancy scenario involving Robust Blockchain Solutions and UrbanMove Taxi Services.

**Status:** Functional local proof of concept completed on 13 December 2026. All 18 automated Ganache integration checks passed. No real funds or passenger data were used.

## Project objectives

1. [Blockchain technology analysis](docs/task-1-blockchain-analysis.md): purpose, applications, advantages, limitations and social, ethical and legal implications for taxi services.
2. [Smart contract design and implementation](docs/task-2-smart-contract.md): four design principles, Solidity implementation, blockchain features and execution evidence.
3. [Passenger satisfaction](docs/task-3-passenger-satisfaction.md): privacy, data security, journey and payment integrity, and regulatory considerations.

## How the prototype works

![Booking and payment lifecycle](diagrams/booking-flow.png)

Each deployment manages one booking. The passenger nominates a driver and deposits a positive fare. The assigned driver records the SHA-256 digest of a fictional journey record. The passenger then authorises the release of the fare to the driver.

| State | Operation |
| --- | --- |
| 0 — Available | Deploy a fresh UrbanMove contract. |
| 1 — Booked | `bookRide(address)` deposits the fare and assigns the driver. |
| 2 — Completed | `completeRide(bytes32)` records the journey digest. |
| 3 — Paid | `releasePayment()` transfers the held fare to the driver. |

The contract restricts each operation to the appropriate participant and state. If the driver rejects payment, the transaction reverts, leaving the contract in the Completed state with the fare retained. The demonstration uses 0.01 test ETH (10,000,000,000,000,000 wei).

## Development environment

| Tool | Purpose |
| --- | --- |
| Solidity 0.8.24 | Smart contract logic, events and access restrictions. |
| Remix IDE | Compilation (Shanghai EVM, optimisation disabled), deployment and manual testing. |
| Ganache CLI 7.9.2 | Disposable local Ethereum-compatible chain; RPC `http://127.0.0.1:8545`, chain ID 1337. |
| Python 3 | SHA-256 verification and JSON-RPC integration testing using the standard library. |
| Jupyter Notebook | Interactive integrity demonstration and verification checks. |
| Bash / Git Bash | Local chain startup and automated file-integrity verification. |
| MetaMask | Independent local wallet funding and test Ether transfer. |
| VS Code and GitHub | Development, documentation and version control. |

## Results

| Verification | Observed result | Evidence |
| --- | --- | --- |
| Solidity compilation and deployment | Successful | [Compilation](screenshots/01-solidity-compilation.png), [deployment](screenshots/03-contract-deployment.png) |
| Contract lifecycle | 4/4 states verified | [Booking](screenshots/04-booking-success.png), [completion](screenshots/05-journey-completed.png), [payment](screenshots/06-payment-released.png) |
| Manual negative scenarios | 8/8 expected pre-execution failures observed | [Double payment example](screenshots/07-double-payment-rejected.png), [failed transfer](screenshots/16-payment-transfer-rejected.png), [unchanged status](screenshots/17-status-after-payment-rejection.png) |
| Automated Ganache integration | 18/18 checks passed, including expected revert reasons, failed receipts, unchanged contract state/balance and successful payment | [Integration results](screenshots/20-automated-integration-tests.png) |
| Jupyter checks | 3/3 passed | [Notebook output](screenshots/18-jupyter-verification.png) |
| Python and shell integrity checks | MATCH for the original synthetic record | [Shell output](screenshots/19-shell-verification.png) |
| MetaMask local wallet | 1 ETH funded; 0.01 ETH sent to a Ganache account; displayed remaining balance approximately 0.990 ETH | [Initial balance](screenshots/21-metamask-ganache-connected.png), [remaining balance](screenshots/22-metamask-balance-after-transfer.png) |

The eight manual negative scenarios produced gas-estimation failures and were cancelled before broadcasting. The automated suite independently checked the expected revert reasons and mined failed receipts on the disposable local chain. Its assertions also checked successful event signatures, the stored journey digest, and the exact payment received by the driver. These results are not a formal security audit.

## Repository structure

The final project files are organised as follows (compiled `.bin` files are generated locally when needed):

```text
urbanmove-blockchain/
├── contracts/UrbanMove.sol
├── tests/
│   ├── RejectingDriver.sol
│   ├── test_contract.py
│   ├── test_verify_journey.py
│   └── python-verification.txt
├── python/
│   ├── journey_record.txt
│   ├── verify_journey.py
│   └── UrbanMove_Journey_Integrity.ipynb
├── scripts/
│   ├── start_ganache.sh
│   └── verify_journey.sh
├── diagrams/                         # Three PNG diagrams and optional DOT sources
├── docs/                             # Tasks 1–3, guide and final presentations
├── screenshots/                      # Numbered execution evidence
└── README.md
```

## Reproduce the verification

Run commands from the repository root. On Windows, use Git Bash and replace `python3` with `py -3` where needed. Install Python 3, Node.js, Ganache CLI 7.9.2 and the VS Code Python/Jupyter extensions if not already available.

### 1. Verify the fictional journey record

```bash
bash scripts/verify_journey.sh --expected 0x5320df8891042d3ede9bcb6264e94b43607485741018656f7ab99a875083ae01
```

Expected output: `Integrity: MATCH`. Preserve the original file bytes and LF line endings. The standalone script compares the computed digest with the supplied reference; it does not itself query the blockchain.

Open `python/UrbanMove_Journey_Integrity.ipynb`, choose a Python kernel and run all cells. For the separate Python unit tests, run:

```bash
python3 -m unittest discover -s tests -p 'test_verify_journey.py' -v
```

### 2. Run the integration tests

Start the local chain in a dedicated terminal:

```bash
bash scripts/start_ganache.sh
```

In Remix, compile `contracts/UrbanMove.sol` and `tests/RejectingDriver.sol` with Solidity 0.8.24, Shanghai and optimisation disabled. Save each contract's hexadecimal **creation bytecode** (not ABI or deployed bytecode) as `UrbanMove.bin` and `RejectingDriver.bin` in the repository root.

In another terminal:

```bash
python3 tests/test_contract.py UrbanMove.bin RejectingDriver.bin
```

The runner deploys fresh instances on Ganache, uses the three unlocked test accounts and prints the results with transaction hashes. Expected summary: `18/18 Ganache integration checks passed.` Keep the chain local and use test funds only. See the [execution guide](docs/execution-guide.md) for individual scenarios.

## Documentation and presentation

- [Smart contract design diagram](diagrams/contract-design.png)
- [Passenger satisfaction diagram](diagrams/passenger-satisfaction.png)
- [Final project poster (PowerPoint)](docs/UrbanMove_Poster_Final.pptx)
- [Execution evidence appendix (PowerPoint)](docs/UrbanMove_Execution_Evidence.pptx)
- [Evidence index](screenshots/README.md)

## Limitations and responsible use

Remix deployed and exercised the contracts through its Custom External HTTP Provider connected directly to Ganache. The direct Remix–MetaMask browser extension connection was not established; MetaMask was instead demonstrated independently on the same local chain. Ganache is a legacy, archived tool retained to match the original project scope. A local simulator does not demonstrate real decentralised consensus or production network security.

This prototype supports a single ride per deployment. It does not implement a live taxi booking application, driver licence verification, cancellation, refunds, dispute resolution or recovery of funds if settlement cannot complete. A hash can detect changes relative to a reference record, but cannot prove that a physical journey took place. Passenger satisfaction is a proposed benefit, not a measured outcome. The project discusses GDPR, the Irish Data Protection Act 2018 and applicable taxi regulations, but does not demonstrate legal compliance or certification.

Never use real funds, personal journey information, production wallet keys or recovery phrases. Do not expose Ganache's unlocked accounts outside localhost or publish secrets in screenshots.

## References

The three main technical references are listed in [Task 1](docs/task-1-blockchain-analysis.md#references), together with official legal and regulatory sources:

- Yaga, D., Mell, P., Roby, N. and Scarfone, K. (2018), *Blockchain Technology Overview*, NISTIR 8202. https://doi.org/10.6028/NIST.IR.8202
- Wüst, K. and Gervais, A. (2018), *Do You Need a Blockchain?*, IEEE. https://doi.org/10.1109/CVCBT.2018.00011
- ethereum.org, *Introduction to smart contracts*. https://ethereum.org/developers/docs/smart-contracts/