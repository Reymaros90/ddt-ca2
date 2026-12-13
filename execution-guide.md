# Execution guide – Remix, Ganache, MetaMask, Python and shell

Use fictional records and a separate disposable MetaMask browser profile. Never use real Ether, personal wallets, or share recovery phrases or private keys in screenshots or GitHub. All tests are local.

## 1. Set up Ganache

Ganache is a legacy, archived tool retained specifically because the Personal Challenge requires it. Use Ganache CLI 7.9.x with a compatible Node.js installation. If already installed, no reinstall is needed. Otherwise install from the archived package using `npm install -g ganache@7.9.2` (requires network access). Run from the project root using Git Bash, WSL or another Bash shell:

```bash
bash scripts/start_ganache.sh
```

On Windows PowerShell, the equivalent is:

```powershell
ganache.cmd --server.host 127.0.0.1 --server.port 8545 --chain.chainId 1337 --chain.hardfork shanghai --wallet.totalAccounts 3
```

Keep this terminal open. Ganache exposes three funded local accounts. Label account 0 Passenger, account 1 Driver, account 2 Outsider. Do not copy the displayed private keys to a document or repository. If using Ganache GUI instead, configure the same port and chain ID and confirm that the selected compiler EVM target is supported; the CLI configuration above is the reference setup.

## 2. Connect MetaMask

Install the browser extension from https://metamask.io/ if not already available. Use a separate test profile, add a custom local network and enter:

| Setting | Value |
| --- | --- |
| Network name | UrbanMove Local |
| RPC URL | http://127.0.0.1:8545 |
| Chain ID | 1337 |
| Currency symbol | ETH |
| Block explorer | Leave blank |

For the demonstrated setup, fund a separate disposable MetaMask account with 1 test ETH from an unlocked Ganache account via the local JSON-RPC endpoint (`eth_sendTransaction`). Select UrbanMove Local, verify the displayed balance, and send 0.01 test ETH to the Ganache driver account. No private-key import is necessary. Alternatively, only disposable Ganache test accounts may be imported into a dedicated test profile. Do not expose keys in the screenshot. If a browser or wallet refuses a custom local RPC, verify that Ganache is running and accessible; do not switch to a real network. After a Ganache restart, the chain and accounts may change; reselect the correct test accounts and redeploy.

## 3. Compile and deploy in Remix

Open https://remix.ethereum.org/ (or https://app.remix.live/). Import the `contracts/UrbanMove.sol` source into a `contracts` folder. Choose Solidity compiler **0.8.24**, EVM version **Shanghai** and leave optimisation disabled. Compile `UrbanMove.sol`. Capture the successful compiler screen. Select Deploy & Run, choose Custom - External HTTP Provider, and enter `http://127.0.0.1:8545`. Confirm the local chain, passenger account and Value = 0; disable explorer verification. Select UrbanMove and deploy. Save the contract address, transaction hash and screenshot. Click `status`: the expected result is 0.

This is the connection method used successfully in the project. The direct Browser Extension/MetaMask connection could not be established; MetaMask was demonstrated separately as described in section 2.

## 4. Generate the journey hash using Python and shell

From the repository root:

```bash
bash scripts/verify_journey.sh
```

PowerShell alternative: `python python/verify_journey.py python/journey_record.txt`.

Copy the complete printed `0x` value (66 characters). On the unchanged LF-formatted sample provided in this project, the expected hash is `0x5320df8891042d3ede9bcb6264e94b43607485741018656f7ab99a875083ae01`. Use your actual generated value if the file bytes differ. Capture the output. The sample contains fictional information only.

## 5. Exercise the contract in this exact order

Switch the Ganache account in Remix to the actor specified for each action. In Remix, set Value to 0 for all non-payable actions and explicitly reset it after a booking attempt. Use the actual Driver address and the actual Python digest. If Remix estimates a revert, capture the rejection message; do not override the warning unless using the disposable test chain intentionally. For success cases, expand the transaction log and check the state getters. Test ETH means no real monetary value.

| ID | Actor | Action | Expected output |
| --- | --- | --- | --- |
| T01 | Passenger | Deploy; read status | 0 = Available; balance 0. |
| T02 | Passenger | bookRide(driver), value 0 | Revert: Fare must be greater than zero. |
| T03 | Passenger | bookRide(0x0000000000000000000000000000000000000000), value 0.01 ether | Revert: Invalid driver. |
| T04 | Passenger | bookRide(passenger's own address), value 0.01 ether | Revert: Driver cannot be passenger. |
| T05 | Driver | completeRide(hash) before booking | Revert: Ride is not booked. |
| T06 | Passenger | releasePayment() before booking | Revert: Ride is not completed. |
| T07 | Passenger | bookRide(driver), value 0.01 ether | RideBooked event; status 1; fare = 10000000000000000 wei; contract holds fare. |
| T08 | Passenger | bookRide(driver) again, value 0.01 ether | Revert: Ride already booked. |
| T09 | Outsider | completeRide(hash) | Revert: Only driver can complete. |
| T10 | Driver | completeRide(0x followed by 64 zeros) | Revert: Invalid journey hash. |
| T11 | Passenger | releasePayment() before completion | Revert: Ride is not completed. |
| T12 | Driver | completeRide(hash) | RideCompleted event; status 2; journeyHash matches Python digest. |
| T13 | Driver | completeRide(hash) again | Revert: Ride is not booked. |
| T14 | Outsider | releasePayment() | Revert: Only passenger can release. |
| T15 | Passenger | releasePayment() | PaymentReleased event; status 3; contract balance 0; driver receives exactly 0.01 test ETH. |
| T16 | Passenger | releasePayment() again | Revert: Ride is not completed. |
| T17 | Passenger | bookRide(driver) after payment, value 0.01 ether | Revert: Ride already booked. |
| T18 | Passenger | Release on fresh booking with rejecting test driver (see below) | Revert: Payment failed; status remains 2; fare remains in contract. |

For T15, compare driver balance immediately before and after the passenger releases payment; the passenger pays the release transaction's gas. The driver's earlier completion transaction uses gas, so do not compare only with the initial balance. `fare()` remains the historical amount even after the contract balance reaches zero. The public getters return the stored passenger and driver addresses, fare, journey hash and status.

For T18 only: import `tests/RejectingDriver.sol` into a `tests` folder in the same Remix workspace as `contracts/UrbanMove.sol`. Compile and deploy the fixture with Value 0; deploy a fresh UrbanMove contract. Book the fixture's address as driver with 0.01 test ETH. Set Value 0; call `complete(rideAddress, recordHash)` on the fixture (any test account may trigger the fixture). The fixture calls the new UrbanMove as its designated driver. Switch back to the passenger and call `releasePayment()` on that new UrbanMove; capture the failure and the unchanged status and held balance. The fixture exists only to test the defensive failure rule, not as a service feature. Discard the test chain afterwards.

## 6. Verify integrity

Copy the `journeyHash()` value returned by the deployed contract after T12 or T15. Run:

```bash
bash scripts/verify_journey.sh --expected YOUR_ACTUAL_ON_CHAIN_HASH
```

Expected: `Integrity: MATCH` and exit code 0. Make a separate copy of the record, change a line and run:

```bash
cp python/journey_record.txt modified_record.txt
printf '\nModified for test\n' >> modified_record.txt
python3 python/verify_journey.py modified_record.txt --expected YOUR_ACTUAL_ON_CHAIN_HASH
```

Expected: `Integrity: MISMATCH` and exit code 1. Remove the modified file after the demonstration. These checks show integrity against the recorded digest, not that the journey was real.

## 7. Optional repeatable Python integration checks

This repeats T01–T18 without requiring manual account changes and uses only the Python standard library. The separate MetaMask wallet demonstration is documented in screenshots 21–22.

Compile both Solidity files in Remix as above. In the compiler's Compilation Details, copy each contract's **creation bytecode object** (plain hexadecimal, not the deployed bytecode, ABI or JSON wrapper) into two local text files in the repository root named `UrbanMove.bin` and `RejectingDriver.bin`. With the reference Ganache CLI still running, execute:

```bash
python3 tests/test_contract.py UrbanMove.bin RejectingDriver.bin
```

The script uses Ganache's unlocked disposable test accounts, creates new contracts, checks state, balance, events, recipient payment and failure receipts, and prints transaction hashes. It expects Ganache's default `vmErrorsOnRPCResponse=false` setting, which allows reverted transactions to return a hash and a failed receipt. Run only on a disposable localhost chain with ID 1337. If using the default configuration, the script requires three accounts. The expected terminal result is `18/18 Ganache integration checks passed.`; this result was observed on 13 December 2026; see [the actual output](../screenshots/20-automated-integration-tests.png). The `.bin` files should be excluded with `.gitignore`. If already tracked, remove them from Git tracking without deleting the local files.

Python-only tests can be repeated independently:

```bash
python3 -m unittest discover -s tests -p 'test_verify_journey.py' -v
```

## 8. Record the evidence

Save genuine screenshots using [the screenshot checklist](../screenshots/README.md). Record the compiler version, chain ID, actual transaction hashes and observed outcomes. Do not publish Ganache's mnemonic, private keys or real wallet information. Keep expected and observed results separate.

## Tool documentation (operational instructions)

- Ganache archive and CLI: https://github.com/ConsenSys-archive/ganache
- Remix compiler: https://remix-ide.readthedocs.io/en/latest/compile.html
- Remix deployment: https://remix-ide.readthedocs.io/en/latest/run.html
- Solidity security considerations: https://docs.soliditylang.org/en/latest/security-considerations.html
- MetaMask support: https://support.metamask.io/
