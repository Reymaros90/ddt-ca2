"""Generate and verify a SHA-256 digest of a fictional journey record."""
import argparse
import hashlib
import hmac
from pathlib import Path


def digest(path):
    return "0x" + hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record", help="Path to a fictional journey record")
    parser.add_argument("--expected", help="The bytes32 hash stored by UrbanMove")
    args = parser.parse_args()
    result = digest(args.record)
    print("SHA-256:", result)
    if args.expected is None:
        return 0
    expected = args.expected.lower()
    if len(expected) != 66 or not expected.startswith("0x"):
        parser.error("Expected hash must be 0x followed by 64 hex digits")
    try:
        bytes.fromhex(expected[2:])
    except ValueError:
        parser.error("Expected hash contains invalid hexadecimal characters")
    matches = hmac.compare_digest(result, expected)
    print("Integrity:", "MATCH" if matches else "MISMATCH")
    return 0 if matches else 1


if __name__ == "__main__":
    raise SystemExit(main())
