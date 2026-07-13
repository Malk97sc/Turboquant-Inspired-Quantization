from __future__ import annotations

import math
from collections.abc import Sequence

import numpy as np


def packed_byte_length(num_codes: int, bits: int) -> int:
    """Return the number of bytes required to pack a code vector."""
    if num_codes < 0:
        raise ValueError("num_codes must be non-negative")
    if bits <= 0:
        raise ValueError("bits must be positive")
    return math.ceil(num_codes * bits / 8)


def pack_code_row(code_row: Sequence[int] | np.ndarray, bits: int) -> bytes:
    """Pack one vector of integer codes into a byte string."""
    if bits <= 0:
        raise ValueError("bits must be positive")

    values = np.asarray(code_row, dtype=np.uint64).reshape(-1)
    if values.size == 0:
        return b""

    bit_positions = np.arange(bits, dtype=np.uint64)
    bit_matrix = ((values[:, None] >> bit_positions) & 1).astype(np.uint8)
    packed = np.packbits(bit_matrix.reshape(-1), bitorder="little")
    return packed.tobytes()


def unpack_code_row(packed: bytes, bits: int, num_codes: int) -> np.ndarray:
    """Recover a packed code vector."""
    if bits <= 0:
        raise ValueError("bits must be positive")
    if num_codes < 0:
        raise ValueError("num_codes must be non-negative")
    if num_codes == 0:
        return np.empty(0, dtype=np.uint8)

    packed_bytes = np.frombuffer(packed, dtype=np.uint8)
    raw_bits = np.unpackbits(packed_bytes, bitorder="little")
    required_bits = num_codes * bits
    if raw_bits.size < required_bits:
        raise ValueError("packed data is too short for the requested code count")

    bit_matrix = raw_bits[:required_bits].reshape(num_codes, bits)
    weights = (1 << np.arange(bits, dtype=np.uint64)).astype(np.uint64)
    values = bit_matrix.astype(np.uint64) @ weights
    return values.astype(np.uint8)
