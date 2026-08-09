from __future__ import annotations

from dataclasses import dataclass
from time import perf_counter

import faiss
import numpy as np
import torch
from numpy.typing import NDArray

from common.distances import top_k_inner_product
from common.faiss_evaluation import build_flat_ip_index, serialized_index_size
from common.utils import normalize_vectors

from .codec import TurboQuantCodec


@dataclass(slots=True)
class TurboQuantFaissIndex:
    index: faiss.Index
    packed_codes: NDArray[np.uint8]
    dimensions: int
    bits: int
    rotation_matrix: torch.Tensor
    reconstruction_levels: torch.Tensor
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
            dimensions=database.shape[1],
            bits=codec.bits,
            rotation_matrix=codec.rotation.matrix,
            reconstruction_levels=codec.quantizer.reconstruction_levels(),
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

    def search_packed(self, queries: torch.Tensor, *, k: int) -> tuple[torch.Tensor, torch.Tensor]:
        """Search compact codes without materializing a decoded FP32 database."""
        codes = _unpack_code_matrix(self.packed_codes, self.bits, self.dimensions)
        return top_k_inner_product(
            normalize_vectors(queries),
            codes,
            self.reconstruction_levels,
            self.rotation_matrix,
            k=k,
        )


@dataclass(slots=True)
class TurboQuantPackedIndex:
    """Compact TurboQuant index with asymmetric inner-product search.

    Stores packed codes for accurate storage metrics and pre-unpacked codes
    as a torch tensor to eliminate per-block NumPy bit-unpacking overhead.
    """

    packed_codes: NDArray[np.uint8]
    dimensions: int
    bits: int
    rotation_matrix: torch.Tensor
    reconstruction_levels: torch.Tensor
    build_latency_ms: float
    _unpacked_codes: torch.Tensor

    @classmethod
    def build(cls, codec: TurboQuantCodec, database: torch.Tensor) -> TurboQuantPackedIndex:
        if database.ndim != 2 or database.shape[0] == 0 or database.shape[1] != codec.dim:
            raise ValueError(f"database must have shape (n, {codec.dim})")

        start = perf_counter()
        codes = codec.encode(database)
        packed_codes = _pack_code_matrix(codes, codec.bits)
        unpacked_codes = _unpack_code_matrix(packed_codes, codec.bits, codec.dim)
        build_latency_ms = (perf_counter() - start) * 1000.0
        return cls(
            packed_codes=packed_codes,
            dimensions=codec.dim,
            bits=codec.bits,
            rotation_matrix=codec.rotation.matrix,
            reconstruction_levels=codec.quantizer.reconstruction_levels(),
            build_latency_ms=build_latency_ms,
            _unpacked_codes=unpacked_codes,
        )

    @property
    def compact_storage_bytes(self) -> int:
        return int(self.packed_codes.nbytes)

    @property
    def resident_index_bytes(self) -> int:
        model_bytes = (
            self.rotation_matrix.numel() * self.rotation_matrix.element_size()
            + self.reconstruction_levels.numel() * self.reconstruction_levels.element_size()
        )
        return self.compact_storage_bytes + model_bytes

    def search(
        self,
        queries: torch.Tensor,
        *,
        k: int,
        query_batch_size: int = 64,
        database_batch_size: int = 8192,
    ) -> tuple[torch.Tensor, torch.Tensor]:
        if queries.ndim != 2 or queries.shape[1] != self.dimensions:
            raise ValueError(f"queries must have shape (n, {self.dimensions})")
        if k <= 0 or k > self.packed_codes.shape[0]:
            raise ValueError("k must be between 1 and the number of database vectors")
        if query_batch_size <= 0 or database_batch_size <= 0:
            raise ValueError("search batch sizes must be positive")

        normalized = normalize_vectors(queries).to(dtype=torch.float32)
        rotated = normalized @ self.rotation_matrix.to(dtype=torch.float32)
        levels = self.reconstruction_levels.to(dtype=torch.float32)
        all_scores: list[torch.Tensor] = []
        all_labels: list[torch.Tensor] = []

        for query_start in range(0, rotated.shape[0], query_batch_size):
            query_block = rotated[query_start : query_start + query_batch_size]
            best_scores = torch.empty((query_block.shape[0], 0), dtype=torch.float32)
            best_labels = torch.empty((query_block.shape[0], 0), dtype=torch.long)

            for database_start in range(0, self._unpacked_codes.shape[0], database_batch_size):
                codes = self._unpacked_codes[database_start : database_start + database_batch_size]
                reconstructed_rotated = levels[codes.to(dtype=torch.long)]
                block_scores = query_block @ reconstructed_rotated.T
                block_k = min(k, block_scores.shape[1])
                candidate_scores, candidate_labels = torch.topk(block_scores, k=block_k, dim=1)
                candidate_labels += database_start

                merged_scores = torch.cat((best_scores, candidate_scores), dim=1)
                merged_labels = torch.cat((best_labels, candidate_labels), dim=1)
                keep = min(k, merged_scores.shape[1])
                best_scores, positions = torch.topk(merged_scores, k=keep, dim=1)
                best_labels = torch.gather(merged_labels, 1, positions)

            all_scores.append(best_scores)
            all_labels.append(best_labels)

        return torch.cat(all_scores, dim=0), torch.cat(all_labels, dim=0)


def _pack_code_matrix(codes: torch.Tensor, bits: int) -> NDArray[np.uint8]:
    if bits <= 0 or bits > 8:
        raise ValueError("bits must be between 1 and 8")

    if codes.ndim != 2:
        raise ValueError("codes must be a two-dimensional matrix")
    if codes.numel() and (torch.any(codes < 0) or torch.any(codes >= 1 << bits)):
        raise ValueError("codes contain a value that cannot be represented")

    code_matrix = codes.detach().cpu().numpy().astype(np.uint8, copy=False)
    bit_positions = np.arange(bits, dtype=np.uint8)
    bit_matrix = (code_matrix[:, :, None] >> bit_positions) & 1
    flattened_bits = bit_matrix.reshape(code_matrix.shape[0], -1)
    return np.packbits(flattened_bits, axis=1, bitorder="little")


def _unpack_code_matrix(
    packed_codes: NDArray[np.uint8], bits: int, dimensions: int
) -> torch.Tensor:
    raw_bits = np.unpackbits(packed_codes, axis=1, bitorder="little")
    bit_matrix = raw_bits[:, : dimensions * bits].reshape(-1, dimensions, bits)
    weights = 1 << np.arange(bits, dtype=np.uint16)
    codes = np.sum(bit_matrix.astype(np.uint16) * weights, axis=2, dtype=np.uint16)
    return torch.from_numpy(codes.astype(np.uint8))
