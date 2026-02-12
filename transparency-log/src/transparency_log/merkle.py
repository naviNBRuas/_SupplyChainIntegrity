from __future__ import annotations

import base64
import hashlib
from typing import List, Tuple


def _b64(data: bytes) -> str:
    return base64.b64encode(data).decode()


def hash_leaf(payload: bytes) -> bytes:
    return hashlib.sha256(b"leaf:" + payload).digest()


def hash_node(left: bytes, right: bytes) -> bytes:
    return hashlib.sha256(b"node:" + left + right).digest()


def merkle_root(leaves: List[bytes]) -> bytes:
    if not leaves:
        return b""
    level = leaves[:]
    while len(level) > 1:
        nxt: List[bytes] = []
        for i in range(0, len(level), 2):
            left = level[i]
            right = level[i + 1] if i + 1 < len(level) else level[i]
            nxt.append(hash_node(left, right))
        level = nxt
    return level[0]


def inclusion_proof(leaves: List[bytes], index: int) -> Tuple[bytes, List[bytes]]:
    """Returns (root, neighbor_hashes) for leaf at index."""
    if index < 0 or index >= len(leaves):
        raise IndexError("leaf index out of range")
    nodes = leaves[:]
    proof: List[bytes] = []
    idx = index
    while len(nodes) > 1:
        nxt: List[bytes] = []
        for i in range(0, len(nodes), 2):
            left = nodes[i]
            right = nodes[i + 1] if i + 1 < len(nodes) else nodes[i]
            if i == idx or i + 1 == idx:
                neighbor = right if i == idx else left
                proof.append(neighbor)
                idx = len(nxt)
            nxt.append(hash_node(left, right))
        nodes = nxt
    return nodes[0], proof


def verify_inclusion(leaf: bytes, index: int, total_leaves: int, proof: List[bytes], expected_root: bytes) -> bool:
    if index < 0 or index >= total_leaves:
        return False
    h = leaf
    idx = index
    for p in proof:
        if idx % 2 == 0:
            h = hash_node(h, p)
        else:
            h = hash_node(p, h)
        idx //= 2
    return h == expected_root


def encode_bytes(items: List[bytes]) -> List[str]:
    return [_b64(i) for i in items]
