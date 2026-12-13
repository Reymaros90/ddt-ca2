#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python3 python/verify_journey.py python/journey_record.txt "$@"
