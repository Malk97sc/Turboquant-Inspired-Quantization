from __future__ import annotations

from dataclasses import dataclass
from time import perf_counter

import faiss
import numpy as np
import torch

from common.faiss_evaluation import build_flat_ip_index, serialized_index_size

from .codec import TurboQuantCodec


@dataclass(slots=True)
class TurboQuantFaissIndex:
    index: faiss.Index
    packed_codes: np.ndarray
    encode_latency_ms: float
    decode_latency_ms: float
    add_latency_ms: float
    norm_scale: float

    @classmethod
    def build(
        cls,
        codec: TurboQuantCodec,
        database: torch.Tensor,
        *,
        norm_scale: float | None = None,
    ) -> TurboQuantFaissIndex:
        scale = 1.0 if norm_scale is None else float(norm_scale)

        start = perf_counter()
        codes = codec.encode(database)
        encode_latency_ms = (perf_counter() - start) * 1000.0

        start = perf_counter()
        reconstructed = codec.decode(codes, norm_scale=scale)
        decode_latency_ms = (perf_counter() - start) * 1000.0

        packed_codes = _pack_code_matrix(codes, codec.bits)
        reconstructed_np = np.ascontiguousarray(
            reconstructed.detach().cpu().numpy(),
            dtype=np.float32,
        )

        start = perf_counter()
        index = build_flat_ip_index(reconstructed_np)
        add_latency_ms = (perf_counter() - start) * 1000.0

        return cls(
            index=index,
            packed_codes=packed_codes,
            encode_latency_ms=encode_latency_ms,
            decode_latency_ms=decode_latency_ms,
            add_latency_ms=add_latency_ms,
            norm_scale=scale,
        )

    @property
    def compact_storage_bytes(self) -> int:
        return int(self.packed_codes.nbytes)

    @property
    def resident_index_bytes(self) -> int:
        return serialized_index_size(self.index)

    @property
    def build_latency_ms(self) -> float:
        return self.encode_latency_ms + self.decode_latency_ms + self.add_latency_ms


def _pack_code_matrix(codes: torch.Tensor, bits: int) -> np.ndarray:
    if bits <= 0 or bits > 8:
        raise ValueError("bits must be between 1 and 8")

    code_matrix = codes.detach().cpu().numpy().astype(np.uint8, copy=False)
    bit_positions = np.arange(bits, dtype=np.uint8)
    bit_matrix = (code_matrix[:, :, None] >> bit_positions) & 1
    flattened_bits = bit_matrix.reshape(code_matrix.shape[0], -1)
    return np.packbits(flattened_bits, axis=1, bitorder="little")
