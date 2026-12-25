import sys

from blockchain import FILE, load, mine, save, verify
from merkle import check_proof, make_proof


def print_records(records):
    if not records:
        print("No records")
    for number, record in enumerate(records, 1):
        print(f"  {number}. {record}")


def show(block):
    print(f"Block {block['number']} | {len(block['records'])} records")
    for key in ("time", "miner", "previous_hash", "merkle_root", "nonce", "hash"):
        print(f"{key}: {block[key]}")
    print_records(block["records"])


def proof_menu(blocks):
    number = int(input("Block number (from 0): "))
    if not 0 <= number < len(blocks):
        raise ValueError("Block number out of range")
    block = blocks[number]
    records = block["records"]
    print_records(records)
    index = int(input("Record number (from 1): ")) - 1
    proof = make_proof(records, index)
    for side, sibling in proof:
        print(side, sibling)
    if not proof:
        print("Single leaf: no siblings needed")
    print("Root:", block["merkle_root"])
    valid = check_proof(records[index], proof, block["merkle_root"])
    print("Proof valid" if valid else "Proof invalid")


def run(miner):
    print("=== My Blockchain ===  author: Yeeeku1  interface: automatic")
    while True:
        data = load()
        print(f"Miner: {miner} | File: {FILE} | Blocks: {len(data['blocks'])}")
        print("1. Add a record")
        print("2. Show waiting records")
        print("3. Mine")
        print("4. Verify")
        print("5. Show blocks and block details")
        print("6. Check a record with a Merkle proof")
        print("0. Exit")
        choice = input("Choose: ").strip()
        if choice == "0":
            return
        try:
            data = load()
            blocks = data["blocks"]
            if choice == "1":
                record = input("Record: ").strip()
                if not record:
                    raise ValueError("Empty record")
                data = load()
                data["waiting"].append(record)
                save(data)
                print("Record saved")
            elif choice == "2":
                print_records(data["waiting"])
            elif choice == "3":
                block = mine(data, miner)
                save(data)
                show(block)
            elif choice == "4":
                print(verify(blocks))
            elif choice == "5":
                for block in blocks:
                    show(block)
            elif choice == "6":
                proof_menu(blocks)
            else:
                print("Choose a number from 0 to 6")
        except (KeyError, TypeError, ValueError, OSError) as error:
            print("Error:", error)


if __name__ == "__main__":
    try:
        name = " ".join(sys.argv[1:]).strip()
        while not name:
            name = input("Miner name: ").strip()
        run(name)
    except (EOFError, KeyboardInterrupt):
        print("Session closed")
    except (OSError, ValueError) as error:
        print("Cannot load chain.json:", error)
