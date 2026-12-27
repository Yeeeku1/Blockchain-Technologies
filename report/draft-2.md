# Assignment 2: Accounts, UTXO and Proof of Stake

Codex prepared this simple English summary after the PDF report was written.
It describes the recorded run and is not an original student draft.

## Project overview

This Python program shows how people can send coins and check payments on a small blockchain. Two clients use the same ledger file. Each client keeps its private keys in a separate wallet. The program is for learning only. It should never hold real money or sensitive data.

The [ledger code](../ledger_generated.py) handles accounts, payments, staking and block checks. The recorded run used commit 83d7304. The code references in the PDF use d396841.

## 1. Asymmetric encryption

RSA uses two keys. A sender uses the public key to encrypt a message. The receiver uses the private key to read it. The program splits long messages into smaller parts. The tests covered an empty message, a long message and a wrong key.

## 2. Digital signatures

A signature helps prove who approved a payment. The sender signs a hash of the message with a private key. Anyone can check the signature with the matching public key. The test passed for the original message. It failed when the message changed or the wrong public key was used.

## 3. Accounts and wallets

The public key is the account address. The wallet stores the private key. Each new regular account gets 100 coins when its first special payment, called a faucet transaction, enters a block. Victor starts with 50 locked coins instead.

## 4. Payments and UTXO

UTXO means unspent transaction output. A balance is the sum of the outputs an account still owns. Locked coins are counted separately from coins that are free to spend.

In block 2, Alice used one output worth 100 coins. Bob received 30 coins and Alice got 70 back as change. The old output was spent, so nobody could use it again. The two new outputs still added up to 100.

## 5. Proof of Stake

Validators lock coins to take part in making blocks. A larger stake gives a validator a higher chance of being chosen. The program uses the previous block hash and the next block number to make the same choice on both clients.

Only coins locked before the new block count for that choice. Bob could not use his new stake to make the block that first locked his coins. The selected validator signs the block and receives 10 coins.

## 6. Checking the blockchain

The program starts with the first block and checks each payment in order. It checks who owns each input, whether it has already been spent and whether the signature is valid. It also checks the block links, Merkle roots, block hashes, validators and rewards.

The original ledger passed. Four separate copies failed at block 2. The changes were a different payment amount, a repeated payment, an invalid signature and the wrong validator.

## 7. Console and block explorer

The accounts command shows available and locked coins. The history command shows payments for one account. The summary command shows several blocks, while the block command shows the full details of one block. The tx command finds a payment by its ID or the start of its ID.

## Recorded results

Both clients opened the same eight-block ledger. One showed the balances and the other checked the chain. The following three payments were confirmed.

| Block | Sender | Receiver | Coins |
| --- | --- | --- | ---: |
| 2 | Alice | Bob | 30 |
| 4 | Bob | Alice | 5 |
| 5 | Alice | Bob | 2 |

After these payments, Alice had 73 available coins. Bob had 87 available and 50 locked. Victor had 60 available and 50 locked. Together they held 320 coins, including the rewards.

### 100-block experiment

The test used blocks 9 through 108. The first nine blocks, including the genesis block, were left out of the count. The stakes stayed the same for all 100 measured blocks.

| Validator | Share of stake | Blocks created |
| --- | ---: | ---: |
| Victor | 50% | 57 |
| Bob | 30% | 25 |
| Alice | 20% | 18 |

Victor had half the stake and made 57 blocks. A 50% chance does not mean exactly 50 wins in 100 blocks. One run alone cannot show how fair the selection will be over a long time.
