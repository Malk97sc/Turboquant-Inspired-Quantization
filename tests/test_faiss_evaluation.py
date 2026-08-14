from __future__ import annotations

import numpy as np
import pytest
import torch

pytest.importorskip("faiss")

from common.faiss_evaluation import (  # noqa: E402
    benchmark_search,
    build_flat_ip_index,
    build_pq_index,
    normalize_rows,
    pq_training_size_requirement,
    recall_at_k,
    serialized_index_size,
    train_pq_index,
)
from common.retrieval import (  # noqa: E402
    RunResult,
    build_rate_configurations,
    summarize_retrieval_results,
)
from turboquant_paper.codec import TurboQuantCodec  # noqa: E402
from turboquant_paper.faiss_index import (  # noqa: E402
    TurboQuantFaissIndex,
    TurboQuantPackedIndex,
)


def test_normalize_rows_returns_unit_vectors() -> None:
    vectors = np.array([[3.0, 4.0], [5.0, 12.0]], dtype=np.float64)

    normalized = normalize_rows(vectors)

    np.testing.assert_allclose(np.linalg.norm(normalized, axis=1), 1.0, atol=1e-6)
    assert normalized.dtype == np.float32
    assert normalized.flags.c_contiguous

    with pytest.raises(ValueError, match="zero rows"):
        normalize_rows(np.zeros((1, 2), dtype=np.float32))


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

    queries = torch.nn.functional.normalize(database[:2], dim=-1)
    packed_scores, packed_labels = adapter.search_packed(queries, k=3)
    decoded = codec.decode(codec.encode(database))
    expected_scores, expected_labels = torch.topk(queries @ decoded.T, k=3, dim=-1)
    torch.testing.assert_close(packed_scores, expected_scores, atol=1e-5, rtol=1e-5)
    torch.testing.assert_close(packed_labels, expected_labels)


def test_packed_index_chunked_search_matches_explicit_reconstruction() -> None:
    generator = torch.Generator().manual_seed(17)
    database = torch.randn(13, 8, generator=generator)
    queries = torch.randn(5, 8, generator=generator)
    codec = TurboQuantCodec.turboquant(dim=8, bits=3, rotation_seed=17)
    index = TurboQuantPackedIndex.build(codec, database)

    scores, labels = index.search(
        queries,
        k=4,
        query_batch_size=2,
        database_batch_size=3,
    )
    normalized_queries = torch.nn.functional.normalize(queries, dim=-1)
    reconstructed = codec.decode(codec.encode(database))
    expected_scores, expected_labels = torch.topk(normalized_queries @ reconstructed.T, k=4, dim=1)

    torch.testing.assert_close(scores, expected_scores, atol=1e-5, rtol=1e-5)
    torch.testing.assert_close(labels, expected_labels)


def test_faiss_helpers_validate_edge_cases() -> None:
    database = normalize_rows(np.eye(4, dtype=np.float32))
    index = build_flat_ip_index(database)

    with pytest.raises(ValueError, match="must not be empty"):
        benchmark_search(index, np.empty((0, 4), dtype=np.float32), top_k=1, repeats=1)
    with pytest.raises(ValueError, match="cannot exceed"):
        benchmark_search(index, database[:1], top_k=5, repeats=1)
    with pytest.raises(ValueError, match="cutoff"):
        recall_at_k(np.array([[1]]), np.array([[1]]), [2])


def test_rate_configurations_match_nominal_code_budgets() -> None:
    configurations = build_rate_configurations(128, [1, 2, 4], pq_bits=8)

    assert [configuration.bits_per_vector for configuration in configurations] == [128, 256, 512]
    assert [configuration.pq_subquantizers for configuration in configurations] == [16, 32, 64]
    assert all(
        configuration.bits_per_vector
        == configuration.pq_subquantizers * configuration.pq_bits
        == configuration.turboquant_bits * 128
        for configuration in configurations
    )


def test_rate_configurations_reject_unrepresentable_budget() -> None:
    with pytest.raises(ValueError, match="cannot be represented"):
        build_rate_configurations(100, [1], pq_bits=8)
    with pytest.raises(ValueError, match="unique"):
        build_rate_configurations(128, [2, 2], pq_bits=8)
    with pytest.raises(ValueError, match="two-dimensional"):
        build_rate_configurations(8, [1], pq_bits=2)


def test_retrieval_summary_separates_dimensions_and_seed_level_timing() -> None:
    runs: list[RunResult] = []
    for dimension, seed, latencies in (
        (64, 1, [1.0, 3.0]),
        (64, 2, [5.0, 7.0]),
        (128, 1, [11.0, 13.0]),
    ):
        runs.append(
            RunResult(
                method="pq",
                dimension=dimension,
                seed=seed,
                bits_per_vector=dimension,
                recall_at={"1": 0.5},
                latency_ms_per_query=latencies,
                throughput_queries_per_second=[1000.0 / latency for latency in latencies],
                training_latency_ms=float(seed),
                construction_latency_ms=float(seed + 1),
                compact_storage_bytes=dimension,
                resident_index_bytes=dimension * 2,
                process_rss_bytes=dimension * 3,
                process_peak_rss_bytes=dimension * 4,
            )
        )

    summaries = summarize_retrieval_results(runs, [1])

    assert [summary["dimension"] for summary in summaries] == [64, 128]
    assert summaries[0]["latency_ms_per_query"]["count"] == 2
    assert summaries[0]["latency_ms_per_query"]["mean"] == pytest.approx(4.0)


def test_pq_index_builds_with_valid_small_configuration() -> None:
    generator = np.random.default_rng(7)
    database = normalize_rows(generator.standard_normal((64, 8)))

    index = build_pq_index(
        database,
        database,
        subquantizers=2,
        bits=2,
        pq_iterations=2,
        seed=7,
        min_points_per_centroid=1,
    )

    assert index.is_trained
    assert index.ntotal == 64

    trained = train_pq_index(
        database,
        dimension=8,
        subquantizers=2,
        bits=2,
        pq_iterations=2,
        seed=7,
        min_points_per_centroid=1,
    )
    assert trained.is_trained
    assert trained.ntotal == 0
    trained.add(database)
    assert trained.ntotal == 64


@pytest.mark.parametrize(
    ("subquantizers", "bits"),
    [(0, 2), (3, 2), (2, 0), (2, 9)],
)
def test_pq_index_rejects_invalid_configuration(subquantizers: int, bits: int) -> None:
    database = normalize_rows(np.eye(8, dtype=np.float32))

    with pytest.raises(ValueError):
        build_pq_index(database, database, subquantizers=subquantizers, bits=bits)


def test_pq_index_rejects_unsupported_two_dimensional_low_bit_kernel() -> None:
    database = normalize_rows(np.eye(8, dtype=np.float32))

    with pytest.raises(ValueError, match="two-dimensional"):
        build_pq_index(database, database, subquantizers=4, bits=2)


def test_pq_index_rejects_undertrained_codebooks() -> None:
    database = normalize_rows(np.eye(8, dtype=np.float32))

    with pytest.raises(ValueError, match="per centroid"):
        build_pq_index(database, database, subquantizers=2, bits=2)


@pytest.mark.parametrize(
    ("subquantizers", "bits", "expected"),
    [(1, 1, 78), (16, 8, 159_744), (32, 8, 319_488), (64, 8, 638_976)],
)
def test_pq_training_requirement_scales_with_subquantizers_and_bits(
    subquantizers: int, bits: int, expected: int
) -> None:
    assert pq_training_size_requirement(subquantizers, bits) == expected


def test_pq_training_requirement_rejects_invalid_configuration() -> None:
    with pytest.raises(ValueError, match="subquantizers"):
        pq_training_size_requirement(0, 8)
    with pytest.raises(ValueError, match="bits"):
        pq_training_size_requirement(1, 9)
