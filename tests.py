import unittest
from copy import deepcopy
from pathlib import Path
from uuid import uuid4

from blockchain import block_hash, load, mine, save, verify
from merkle import check_proof, make_proof, merkle_root
from sha256_generated import sha256


class Tests(unittest.TestCase):
    def test_hash(self):
        self.assertEqual(sha256(""), "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855")
        self.assertEqual(sha256(b"abc"), "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")
        message = "abcdbcdecdefdefgefghfghighijhijkijkljklmklmnlmnomnopnopq"
        self.assertEqual(sha256(message), "248d6a61d20638b8e5c026930c3e6039a33ce45964ff2167f6ecedd419db06c1")

    def test_avalanche(self):
        bits = int(sha256("abc"), 16) ^ int(sha256("abd"), 16)
        self.assertEqual(bits.bit_count(), 122)

    def test_roots(self):
        self.assertEqual(merkle_root(["a"]), sha256("a"))
        self.assertEqual(merkle_root(["a", "b"]), "62af5c3cb8da3e4f25061e829ebeea5c7513c54949115b1acc225930a90154da")
        self.assertEqual(merkle_root(["a", "b", "c"]), "0bdf27bf7ec894ca7cadfe491ec1a3ece840f117989e8c5e9bd7086467bf6c38")

    def test_proofs(self):
        for size in range(1, 7):
            records = list("abcdef"[:size])
            root = merkle_root(records)
            for i, value in enumerate(records):
                proof = make_proof(records, i)
                self.assertTrue(check_proof(value, proof, root))
                self.assertFalse(check_proof("changed", proof, root))

    def test_shared_chain(self):
        path = Path(__file__).with_name(f"test-{uuid4()}.json")
        try:

            first = load(path)
            first["waiting"].append("Alice -> Bob: 30")
            save(first, path)
            second = load(path)
            block = mine(second, "Miner2")
            self.assertEqual(block["records"], ["reward -> Miner2: 50", "Alice -> Bob: 30"])
            self.assertTrue(block["hash"].startswith("00"))
            save(second, path)
            first = load(path)
            self.assertEqual(first["waiting"], [])
            self.assertEqual(len(mine(first, "Miner1")["records"]), 1)
            blocks = first["blocks"]
            self.assertEqual(verify(blocks), "Blockchain is valid")
            for key, value, reason in [
                ("number", 9, "wrong block number"),
                ("previous_hash", "x", "wrong previous hash"),
                ("records", ["changed"], "wrong Merkle root"),
                ("hash", "x", "wrong block hash")
            ]:
                broken = deepcopy(blocks)
                broken[1][key] = value
                self.assertEqual(verify(broken), "Block 1: " + reason)
            block = blocks[1]
            while block["hash"].startswith("00"):
                block["nonce"] += 1
                block["hash"] = block_hash(block)
            self.assertEqual(verify(blocks), "Block 1: invalid proof of work")


        finally:
            path.unlink(missing_ok=True)


if __name__ == "__main__":
    unittest.main(verbosity=2)


