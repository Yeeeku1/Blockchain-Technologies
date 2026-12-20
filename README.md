# Bitcoin-style mining in Python

This console application stores a small blockchain in a local JSON file. Two miners can take turns adding records, mining blocks and checking proofs against the same chain.

## Run on Windows

Extract the entire archive into a separate folder. The project was tested with Python 3.13.17 and requires no third-party packages. Double-click Start.cmd and enter a miner name, or open two PowerShell terminals in the extracted folder. Run one command in each terminal.

    python main.py Miner1
    python main.py Miner2

The first client creates chain.json beside main.py. Each client reloads the file before processing a menu command. Take turns writing to the file because there is no write lock. Enter 0 to exit. To start over, close both clients and rename chain.json to keep a backup.

## Demonstration

1. Start with a fresh chain. In Miner1, choose 1 three times. Enter one record at a time.

       Alice -> Bob: 30
       Bob -> Carol: 15
       Carol -> Alice: 10

2. Choose 2 to inspect the queue, then 3 to mine. Block 1 should contain four records, starting with the reward. Check the nonce and the two leading zeros in the block hash.
3. In Miner2, choose 4 to verify the chain. Choose 1 to add Bob -> Alice: 4, then 3 to mine.
4. In Miner1, choose 4 and then 3. Block 3 contains only the reward. Choose 5 to inspect the genesis block and all three mined blocks.
5. Choose 6, then enter block 1 and record 4. Expect `Proof valid`. Block numbers start at 0 and record numbers start at 1.
6. Back up chain.json. In the original file, change the first transfer amount from 30 to 31 and save. Choose 4 in either client. Expect `Block 1: wrong Merkle root`. Restore the backup after the test.

## Tests

    python tests.py
    python sha256_generated.py

The first command runs five test groups using a separate file for storage tests. The second compares the SHA-256 digests of abc and abd. They differ in 122 of 256 bits. Other input pairs can produce different counts.

## How the program works

- **sha256_generated.py** implements SHA-256. Padding adds a marker and an eight-byte length field that stores the original bit count. A 55-byte input fits in one padded block. A 56-byte input needs two.
- **merkle.py** hashes each record, duplicates the last digest at odd levels and hashes each pair as concatenated lowercase hexadecimal text. A proof supplies sibling hashes and their positions. Verification requires a trusted root.
- **blockchain.py** stores blocks and pending records. It serializes the header with sorted JSON keys and fixed separators. The Merkle root commits the header to the records.
- **Mining** starts at nonce 0 and increments until the header hash begins with 00. Eight leading zero bits take about 256 trials on average. Checking a candidate takes one header hash.
- **Verification** checks block numbers, links, Merkle roots, header hashes and proof of work. The genesis block is exempt from the mining requirement. Changing a record changes its root. Updating that root changes the block hash and breaks the next link.
- **main.py** handles console input and output. As a practice exercise, add a menu option that counts blocks by miner, excluding the genesis block.

## Limitations and authorship

For education only. This unaudited program has no signatures, balance checks, network consensus or trusted external checkpoint. A fully rewritten and re-mined chain can pass local verification. Never use real funds or sensitive data.

AI assistance was used for implementation, testing, and documentation. The course requires independent implementation of the hash and mining loop, limits tool contributions and requires attribution. This reference project does not meet those submission requirements.

For the assessed project, retain your own draft, prompt log, commit history and genuine screenshots. Include the public repository URL, the assignment-1 branch, the full final commit hash, your selected code excerpts and explanations, and matching contribution statements at the beginning and end of the report.

## Local review copy

Codex generated all code in sha256_generated.py, merkle.py, blockchain.py, main.py, tests.py and Start.cmd. No student code was incorporated into these files. The evidence folder contains automated console output and two comparison files, not screenshots. This copy has no remote configured.
