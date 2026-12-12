#!/usr/bin/env bash
set -euo pipefail
# Requires Ganache CLI 7.9.x installed locally; never expose test accounts publicly.
exec ganache --server.host 127.0.0.1 --server.port 8545 --chain.chainId 1337 --chain.hardfork shanghai --wallet.totalAccounts 3
