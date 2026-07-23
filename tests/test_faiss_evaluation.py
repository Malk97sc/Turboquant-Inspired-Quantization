from __future__ import annotations

import numpy as np
import pytest
import torch

pytest.importorskip("faiss")

from common.faiss_evaluation import (  # noqa: E402
    benchmark_search,
    build_flat_ip_index,
    normalize_rows,
    recall_at_k,
    serialized_index_size,
)
from turboquant_paper.codec import TurboQuantCodec  # noqa: E402
from turboquant_paper.faiss_index import TurboQuantFaissIndex  # noqa: E402


def test_normalize_rows_returns_unit_vectors() -> None:
    vectors = np.array([[3.0, 4.0], [5.0, 12.0]], dtype=np.float64)

    normalized = normalize_rows(vectors)

    np.testing.assert_allclose(np.linalg.norm(normalized, axis=1), 1.0, atol=1e-6)
    assert normalized.dtype == np.float32
    assert normalized.flags.c_contiguous


def test_recall_at_k_uses_neighborhood_overlap() -> None:
    reference = np.array([[1, 2, 3], [4, 5, 6]])
    candidate = np.array([[1, 3, 7], [6, 4, 8]])

    recalls = recall_at_k(reference, candidate, [1, 2, 3])

    assert recalls == pytest.approx({"1": 0.5, "2": 0.5, "3": 2.0 / 3.0})


def test_flat_index_benchmark_returns_exact_neighbors() -> None:
    database = normalize_rows(np.eye(4, dtype=np.float32))
    index = build_flat_ip_index(database)

    result = benchmark_search(index, database[:2], top_k=2, repeats=2)

    np.testing.assert_array_equal(result.labels[:, 0], np.array([0, 1]))
    assert len(result.latency_ms_per_query) == 2
    assert serialized_index_size(index) > database.nbytes


def test_turboquant_faiss_index_retains_packed_codes() -> None:
    generator = torch.Generator().manual_seed(42)
    database = torch.randn(5, 8, generator=generator)
    codec = TurboQuantCodec.turboquant(dim=8, bits=4, rotation_seed=42)

    adapter = TurboQuantFaissIndex.build(codec, database)

    assert adapter.index.ntotal == database.shape[0]
    assert adapter.compact_storage_bytes == 20
    assert adapter.packed_codes.shape == (5, 4)
    assert adapter.resident_index_bytes > adapter.compact_storage_bytes
