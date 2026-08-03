from __future__ import annotations

import math
from collections.abc import Sequence

import numpy as np


def packed_byte_length(num_codes: int, bits: int) -> int:
    """Return the number of bytes required to pack a code vector."""
    if num_codes < 0:
        raise ValueError("num_codes must be non-negative")
    if not 1 <= bits <= 8:
        raise ValueError("bits must be between 1 and 8")
    return math.ceil(num_codes * bits / 8)


def pack_code_row(code_row: Sequence[int] | np.ndarray, bits: int) -> bytes:
    """Pack one vector of integer codes into a byte string."""
    if not 1 <= bits <= 8:
        raise ValueError("bits must be between 1 and 8")

    values = np.asarray(code_row).reshape(-1)
    if values.size == 0:
        return b""
    if not np.issubdtype(values.dtype, np.integer):
        raise TypeError("codes must be integers")
    if np.any(values < 0) or np.any(values >= 1 << bits):
        raise ValueError("codes contain a value that cannot be represented")

    unsigned_values = values.astype(np.uint64, copy=False)
    bit_positions = np.arange(bits, dtype=np.uint64)
    bit_matrix = ((unsigned_values[:, None] >> bit_positions) & 1).astype(np.uint8)
    packed = np.packbits(bit_matrix.reshape(-1), bitorder="little")
    return packed.tobytes()


def unpack_code_row(packed: bytes, bits: int, num_codes: int) -> np.ndarray:
    """Recover a packed code vector."""
    if not 1 <= bits <= 8:
        raise ValueError("bits must be between 1 and 8")
    if num_codes < 0:
        raise ValueError("num_codes must be non-negative")
    if num_codes == 0:
        if packed:
            raise ValueError("packed data must be empty when num_codes is zero")
        return np.empty(0, dtype=np.uint8)

    expected_bytes = packed_byte_length(num_codes, bits)
    if len(packed) != expected_bytes:
        raise ValueError(f"expected {expected_bytes} packed bytes, received {len(packed)}")

    packed_bytes = np.frombuffer(packed, dtype=np.uint8)
    raw_bits = np.unpackbits(packed_bytes, bitorder="little")
    required_bits = num_codes * bits
    bit_matrix = raw_bits[:required_bits].reshape(num_codes, bits)
    if np.any(raw_bits[required_bits:]):
        raise ValueError("unused padding bits must be zero")
    weights = (1 << np.arange(bits, dtype=np.uint64)).astype(np.uint64)
    values = bit_matrix.astype(np.uint64) @ weights
    return values.astype(np.uint8)
