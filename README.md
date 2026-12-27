# Assignment 2 | Codex learning reference

All new implementation, tests and text here were created by Codex. No student implementation is claimed. These files exceed the course AI limits and do not qualify as an individual submission. The unchanged merkle.py and sha256_generated.py come from the original assignment-1 branch, 666349c7d1029f097c82727c69ab3ab407fd52d3, which also used Codex. No Git history is fabricated.

Educational only. Do not use real passwords, private data or funds. The local JSON wallet is plaintext. Textbook RSA has no production padding. No peer network, trusted checkpoints or independent identity registry. This model verifies internal consistency only. The chain and wallet are separate files and are not jointly crash-atomic. Only open wallets you own.

## Run on Windows with Python 3.13
Use this branch in a fresh working directory. main.py, blockchain.py and tests.py retain the Assignment 1 implementation. Start.cmd launches Assignment 2. Double-click Start.cmd, or open two terminals in this folder and use the following commands respectively.

    python -B console_generated.py chain2.json wallet1.json
    python -B console_generated.py chain2.json wallet2.json

Use fresh paths for a new demonstration. Only run init once. The terminal with the selected validator's key must run create. A directory lock serializes file access. If a command is interrupted, check that all clients have stopped before clearing a stale chain2.lock directory.

| Client | Commands in order | Expected result |
|---|---|---|
| 1 | init then new Alice | Victor_bot has 50 locked |
| 2 | new Bob | Second faucet pending |
| 1 | create then accounts | Alice and Bob each have 100 |
| 1 | send Alice Bob 30 then create | Alice 70, Bob 130 |
| 1 | send Alice Bob 500 | Rejected |
| 2 | stake Bob 50 | Waiting for confirmation |
| 1 | create | Victor signs using the prior stake |
| 2 | send Bob Alice 130 | Rejected, only 80 available |
| Either | accounts, list, block 2, history Bob, verify | Inspect state |

Use tx followed by an ID or prefix to inspect a transaction. Use unstake Bob 20 to unlock part of a stake, then create in the selected wallet. Run accounts to find the next validator. Use quit to exit. A wallet may hold several keys. Balances are confirmed values; pending inputs are reserved.

## Automated checks
Run python -B demo_generated.py to rerun tests. It replaces evidence_demo with new examples; keys are in memory only. In the two-client test output, True means the expected behavior was observed, including expected refusals. Source for that check is dual_generated.py. Run it with python -B dual_generated.py. It creates a new local test folder with disposable wallets. Keep wallets private.

The four modified JSON copies each change one aspect of block 2. To inspect a saved copy, run python -B console_generated.py evidence_demo/amount.json and type verify. Files signature.json, double.json and validator.json exercise the other cases. valid.json is the clean comparison. experiment.json continues the same chain. The last 100 blocks have stable stakes. In winners.txt A means Victor_bot, B means Bob_artificial, C means Alice_artificial. The independent utility stake_check_generated.py accepts evidence_demo/winners.txt.

## Source map
- rsa_generated.py uses a manual modular power loop, Miller-Rabin and the extended Euclidean algorithm. The classroom API uses generate_keys_lm, encrypt_lm and decrypt_lm.
- signature_generated.py uses sign_synthetic and verify_synthetic over an imported SHA-256 digest.
- ledger_generated.py handles signed input references, change, reward issuance, stake selection, and replay.
- console_generated.py reloads the chain for each command. demo_generated.py and dual_generated.py are automated examples, not personal screenshots.


Use summary 2 4 5 for compact block details. The full block N command includes all signatures and public keys. All new Assignment 2 source and test files are written by Codex, including stake_check_generated.py. The startup script is also model-written. Files in evidence/ pertain to Assignment 1.
