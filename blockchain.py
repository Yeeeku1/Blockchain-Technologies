import json
from datetime import datetime, timezone
from pathlib import Path

from merkle import merkle_root
from sha256_generated import sha256


FILE = Path(__file__).with_name("chain.json")
ZERO = "0" * 64
GENESIS = "First block of the classroom chain"
FIELDS = ("number", "time", "previous_hash", "merkle_root", "miner", "nonce")


def block_hash(block):
    header = {key: block[key] for key in FIELDS}
    encoded = json.dumps(header, sort_keys=True, separators=(",", ":"))
    return sha256(encoded)


def new_block(number, previous, miner, records):
    return {
        "number": number,
        "time": datetime.now(timezone.utc).isoformat(),
        "previous_hash": previous,
        "merkle_root": merkle_root(records),
        "miner": miner,
        "nonce": 0,
        "records": records.copy()
    }


def save(data, path=FILE):
    temporary = path.with_suffix(".tmp")
    content = json.dumps(data, indent=2, ensure_ascii=False)
    temporary.write_text(content, encoding="utf-8")
    temporary.replace(path)


def load(path=FILE):
    if not path.exists():
        first = new_block(0, ZERO, "Genesis", [GENESIS])
        first["hash"] = block_hash(first)
        save({"blocks": [first], "waiting": []}, path)
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(data, dict) or not isinstance(data.get("blocks"), list):
        raise ValueError("Missing block list")
    waiting = data.get("waiting")
    if not isinstance(waiting, list) or not all(isinstance(r, str) for r in waiting):
        raise ValueError("Invalid waiting list")
    return data


def verify(blocks):
    if not blocks:
        return "Block 0: missing genesis"
    previous = ZERO
    for number, block in enumerate(blocks):
        prefix = f"Block {number}: "
        if not isinstance(block, dict):
            return prefix + "invalid block"
        for key in (*FIELDS, "hash", "records"):
            if key not in block:
                return prefix + "missing " + key
        if type(block["number"]) is not int or block["number"] != number:
            return prefix + "wrong block number"
        if block["previous_hash"] != previous:
            return prefix + "wrong previous hash"
        if type(block["nonce"]) is not int or block["nonce"] < 0:
            return prefix + "invalid nonce"
        for key in ("time", "miner"):
            if not isinstance(block[key], str) or not block[key].strip():
                return prefix + "invalid " + key
        records = block["records"]
        if not isinstance(records, list) or not records:
            return prefix + "invalid records"
        if not all(isinstance(record, str) for record in records):
            return prefix + "invalid record type"
        if merkle_root(records) != block["merkle_root"]:
            return prefix + "wrong Merkle root"
        if number == 0 and records != [GENESIS]:
            return prefix + "wrong genesis message"
        digest = block_hash(block)
        if digest != block["hash"]:
            return prefix + "wrong block hash"
        if number and not digest.startswith("00"):
            return prefix + "invalid proof of work"
        previous = digest
    return "Blockchain is valid"


def mine(data, miner):
    blocks = data["blocks"]
    status = verify(blocks)
    if status != "Blockchain is valid":
        raise ValueError(status)
    records = [f"reward -> {miner}: 50"]
    records.extend(data["waiting"])
    block = new_block(len(blocks), blocks[-1]["hash"], miner, records)
    while True:
        digest = block_hash(block)
        if digest.startswith("00"):
            break
        block["nonce"] += 1
    block["hash"] = digest
    blocks.append(block)
    data["waiting"].clear()
    return block
