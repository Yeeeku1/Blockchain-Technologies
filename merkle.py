from sha256_generated import sha256


def build_tree(records):
    if not records:
        raise ValueError("A block needs at least one record")
    level = [sha256(record) for record in records]
    tree = [level]
    while len(level) > 1:
        pairs = level.copy()
        if len(pairs) % 2:
            pairs.append(pairs[-1])
        level = []
        for i in range(0, len(pairs), 2):
            level.append(sha256(pairs[i] + pairs[i + 1]))
        tree.append(level)
    return tree


def merkle_root(records):
    return build_tree(records)[-1][0]


def make_proof(records, index):
    if not 0 <= index < len(records):
        raise ValueError("Record number out of range")
    proof = []
    for level in build_tree(records)[:-1]:
        if index % 2:
            proof.append(("left", level[index - 1]))
        else:
            neighbor = min(index + 1, len(level) - 1)
            proof.append(("right", level[neighbor]))
        index //= 2
    return proof


def check_proof(record, proof, root):
    digest = sha256(record)
    for side, sibling in proof:
        if side == "left":
            digest = sha256(sibling + digest)
        elif side == "right":
            digest = sha256(digest + sibling)
        else:
            return False
    return digest == root
