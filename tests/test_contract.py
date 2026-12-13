"""Run UrbanMove integration checks against a disposable local Ganache chain.

Usage: python3 tests/test_contract.py UrbanMove.bin RejectingDriver.bin
The two files contain creation bytecode copied from Remix (not deployed bytecode).
No external Python libraries are required.
"""
import hashlib
import json
from pathlib import Path
import sys
import time
from urllib.request import Request, urlopen

RPC_URL = "http://127.0.0.1:8545"
FARE = 10**16
ZERO_ADDRESS = "0x" + "0" * 40
ZERO_HASH = "0" * 64
ROOT = Path(__file__).resolve().parents[1]
RECORD_HASH = hashlib.sha256((ROOT / "python/journey_record.txt").read_bytes()).hexdigest()


class RpcError(RuntimeError):
    pass


def rpc(method, *params):
    payload = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": list(params)}).encode()
    request = Request(RPC_URL, data=payload, headers={"Content-Type": "application/json"})
    with urlopen(request, timeout=10) as response:
        result = json.load(response)
    if "error" in result:
        raise RpcError(str(result["error"]))
    return result["result"]


def hash_signature(signature):
    # Ethereum's Keccak-256, not Python's NIST SHA3-256.
    return rpc("web3_sha3", "0x" + signature.encode().hex())


def data(signature, *words):
    return hash_signature(signature)[:10] + "".join(w.removeprefix("0x").zfill(64) for w in words)


def tx(sender, recipient=None, calldata="0x", value=0, success=True):
    request = {"from": sender, "data": calldata, "value": hex(value), "gas": hex(3_000_000)}
    if recipient is not None:
        request["to"] = recipient
    transaction = rpc("eth_sendTransaction", request)
    for _ in range(100):
        receipt = rpc("eth_getTransactionReceipt", transaction)
        if receipt is not None:
            assert int(receipt["status"], 16) == int(success), (transaction, receipt["status"])
            return receipt
        time.sleep(0.1)
    raise RuntimeError("Timed out waiting for transaction receipt")


def read_word(ride, signature):
    return rpc("eth_call", {"to": ride, "data": data(signature)}, "latest")


def balance(account):
    return int(rpc("eth_getBalance", account, "latest"), 16)


def state(ride):
    return int(read_word(ride, "status()"), 16)


def event(receipt, signature):
    topic = hash_signature(signature).lower()
    assert any(log["topics"] and log["topics"][0].lower() == topic for log in receipt["logs"]), signature


def passed(label, receipt=None):
    print("PASS", label, ("| " + receipt["transactionHash"]) if receipt else "")


def reject(label, sender, ride, calldata, reason, value=0):
    # First check the actual EVM revert reason, then mine a failed transaction.
    request = {"from": sender, "to": ride, "data": calldata, "value": hex(value), "gas": hex(3_000_000)}
    before = (state(ride), balance(ride))
    try:
        rpc("eth_call", request, "latest")
    except RpcError as exc:
        assert reason in str(exc), (label, str(exc))
    else:
        raise AssertionError(label + ": expected revert")
    receipt = tx(sender, ride, calldata, value, success=False)
    assert (state(ride), balance(ride)) == before
    assert not receipt["logs"]
    passed(label + " (" + reason + ")", receipt)


def bytecode(path):
    raw = Path(path).read_text().strip().removeprefix("0x")
    if not raw or len(raw) % 2 or any(c not in "0123456789abcdefABCDEF" for c in raw):
        raise ValueError(f"{path}: expected plain hexadecimal creation bytecode")
    return "0x" + raw


def main():
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    # Fixed localhost endpoint and Ganache chain ID; never use real wallets.
    if int(rpc("eth_chainId"), 16) != 1337 or "ganache" not in rpc("web3_clientVersion").lower():
        raise SystemExit("Expected a disposable local Ganache chain (ID 1337)")
    accounts = rpc("eth_accounts")
    if len(accounts) < 3:
        raise SystemExit("At least three unlocked Ganache test accounts are required")
    passenger, driver, outsider = accounts[:3]
    ride_code, reject_code = map(bytecode, sys.argv[1:])
    deployment = tx(passenger, calldata=ride_code)
    ride = deployment["contractAddress"]
    assert state(ride) == 0 and balance(ride) == 0
    passed("T01 deploy: Available", deployment)
    book = data("bookRide(address)", driver)
    complete = data("completeRide(bytes32)", RECORD_HASH)
    release = data("releasePayment()")
    reject("T02 zero fare", passenger, ride, book, "Fare must be greater than zero")
    reject("T03 zero driver", passenger, ride, data("bookRide(address)", ZERO_ADDRESS), "Invalid driver", FARE)
    reject("T04 self booking", passenger, ride, data("bookRide(address)", passenger), "Driver cannot be passenger", FARE)
    reject("T05 completion before booking", driver, ride, complete, "Ride is not booked")
    reject("T06 payment before booking", passenger, ride, release, "Ride is not completed")
    receipt = tx(passenger, ride, book, FARE)
    assert state(ride) == 1 and balance(ride) == FARE
    assert int(read_word(ride, "fare()"), 16) == FARE
    assert read_word(ride, "passenger()")[-40:].lower() == passenger[2:].lower()
    assert read_word(ride, "driver()")[-40:].lower() == driver[2:].lower()
    event(receipt, "RideBooked(address,address,uint256)")
    passed("T07 valid booking", receipt)
    reject("T08 duplicate booking", passenger, ride, book, "Ride already booked", FARE)
    reject("T09 outsider completion", outsider, ride, complete, "Only driver can complete")
    reject("T10 zero journey hash", driver, ride, data("completeRide(bytes32)", ZERO_HASH), "Invalid journey hash")
    reject("T11 early payment", passenger, ride, release, "Ride is not completed")
    receipt = tx(driver, ride, complete)
    assert state(ride) == 2 and balance(ride) == FARE
    assert read_word(ride, "journeyHash()").lower() == "0x" + RECORD_HASH
    event(receipt, "RideCompleted(bytes32)")
    passed("T12 valid completion", receipt)
    reject("T13 repeated completion", driver, ride, complete, "Ride is not booked")
    reject("T14 unauthorised payment", outsider, ride, release, "Only passenger can release")
    before_driver = balance(driver)
    receipt = tx(passenger, ride, release)
    assert state(ride) == 3 and balance(ride) == 0
    assert balance(driver) - before_driver == FARE
    event(receipt, "PaymentReleased(address,uint256)")
    passed("T15 valid payment", receipt)
    reject("T16 double payment", passenger, ride, release, "Ride is not completed")
    reject("T17 booking after payment", passenger, ride, book, "Ride already booked", FARE)
    # Fresh deployment with a test-only driver that refuses the transfer.
    rejecting_driver = tx(passenger, calldata=reject_code)["contractAddress"]
    failed_ride = tx(passenger, calldata=ride_code)["contractAddress"]
    tx(passenger, failed_ride, data("bookRide(address)", rejecting_driver), FARE)
    tx(outsider, rejecting_driver, data("complete(address,bytes32)", failed_ride, RECORD_HASH))
    assert state(failed_ride) == 2 and balance(failed_ride) == FARE
    reject("T18 failed driver transfer", passenger, failed_ride, release, "Payment failed")
    print("18/18 Ganache integration checks passed.")
    print("Contract:", ride)
    print("Test-only failed-payment contract:", failed_ride)


if __name__ == "__main__":
    main()
