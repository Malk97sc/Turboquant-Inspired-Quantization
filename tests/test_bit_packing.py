from __future__ import annotations

import numpy as np
import pytest

from common.bit_packing import pack_code_row, packed_byte_length, unpack_code_row


@pytest.mark.parametrize("bits", [1, 2, 3, 4, 5, 6, 7, 8])
@pytest.mark.parametrize("length", [0, 1, 7, 8, 9, 31])
def test_pack_roundtrip_across_bitwidths_and_lengths(bits: int, length: int) -> None:
    values = (np.arange(length, dtype=np.uint16) % (1 << bits)).astype(np.uint8)

    packed = pack_code_row(values, bits)
    restored = unpack_code_row(packed, bits, length)

    assert len(packed) == packed_byte_length(length, bits)
    np.testing.assert_array_equal(restored, values)


@pytest.mark.parametrize("bits", [0, 9])
def test_bit_packing_rejects_unsupported_bitwidth(bits: int) -> None:
    with pytest.raises(ValueError, match="between 1 and 8"):
        pack_code_row([0], bits)


def test_bit_packing_rejects_invalid_codes() -> None:
    with pytest.raises(ValueError, match="cannot be represented"):
        pack_code_row([0, 4], bits=2)
    with pytest.raises(ValueError, match="cannot be represented"):
        pack_code_row([-1], bits=2)
    with pytest.raises(TypeError, match="integers"):
        pack_code_row(np.array([1.5]), bits=2)


def test_unpack_rejects_incorrect_payload_length() -> None:
    with pytest.raises(ValueError, match="expected 2 packed bytes"):
        unpack_code_row(b"\x00", bits=4, num_codes=4)
    with pytest.raises(ValueError, match="must be empty"):
        unpack_code_row(b"\x00", bits=4, num_codes=0)
    with pytest.raises(ValueError, match="padding bits"):
        unpack_code_row(b"\x81", bits=1, num_codes=1)
