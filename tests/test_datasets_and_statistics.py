from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest
import torch

from common.datasets import (
    deterministic_sample_indices,
    generate_clustered_unit_vectors,
    load_vector_matrix,
    sift1m_paths,
    vector_matrix_shape,
)
from common.metrics import mean_cosine_similarity, mse, relative_l2_error
from common.statistics import (
    compute_distribution_stats,
    compute_integer_stats,
    compute_shannon_entropy,
    summarize_code_distribution,
)


def test_clustered_dataset_is_reproducible_and_normalized() -> None:
    parameters = {
        "n_database": 30,
        "n_queries": 5,
        "dimension": 8,
        "n_clusters": 3,
        "seed": 12,
    }

    first_database, first_queries = generate_clustered_unit_vectors(**parameters)
    second_database, second_queries = generate_clustered_unit_vectors(**parameters)

    np.testing.assert_array_equal(first_database, second_database)
    np.testing.assert_array_equal(first_queries, second_queries)
    np.testing.assert_allclose(np.linalg.norm(first_database, axis=1), 1.0, atol=1e-6)
    np.testing.assert_allclose(np.linalg.norm(first_queries, axis=1), 1.0, atol=1e-6)


def test_load_vector_matrix_reads_npy_without_pickle(tmp_path: Path) -> None:
    source = tmp_path / "vectors.npy"
    np.save(source, np.arange(12, dtype=np.float64).reshape(3, 4))

    loaded = load_vector_matrix(source, limit=2)

    assert loaded.shape == (2, 4)
    assert loaded.dtype == np.float32
    assert loaded.flags.c_contiguous


def test_load_vector_matrix_reads_fvecs(tmp_path: Path) -> None:
    source = tmp_path / "vectors.fvecs"
    vectors = np.arange(12, dtype=np.float32).reshape(3, 4)
    dimensions = np.full((3, 1), 4, dtype=np.int32)
    records = np.concatenate((dimensions, vectors.view(np.int32)), axis=1)
    records.tofile(source)

    loaded = load_vector_matrix(source)

    np.testing.assert_array_equal(loaded, vectors)
    assert vector_matrix_shape(source) == (3, 4)
    np.testing.assert_array_equal(
        load_vector_matrix(source, indices=np.array([2, 0], dtype=np.int64)), vectors[[2, 0]]
    )


def test_deterministic_sampling_is_reproducible_and_not_prefix_based() -> None:
    first = deterministic_sample_indices(100, 20, seed=7)
    second = deterministic_sample_indices(100, 20, seed=7)

    np.testing.assert_array_equal(first, second)
    assert len(np.unique(first)) == 20
    assert not np.array_equal(np.sort(first), np.arange(20))

    with pytest.raises(ValueError, match="between 1 and size"):
        deterministic_sample_indices(3, 4, seed=7)


def test_load_vector_matrix_rejects_invalid_or_nonfinite_data(tmp_path: Path) -> None:
    invalid = tmp_path / "vectors.txt"
    invalid.write_text("not a vector matrix", encoding="utf-8")
    with pytest.raises(ValueError, match="formats"):
        load_vector_matrix(invalid)

    nonfinite = tmp_path / "nonfinite.npy"
    np.save(nonfinite, np.array([[1.0, np.nan]], dtype=np.float32))
    with pytest.raises(ValueError, match="finite"):
        load_vector_matrix(nonfinite)

    empty = tmp_path / "empty.npy"
    np.save(empty, np.empty((0, 4), dtype=np.float32))
    with pytest.raises(ValueError, match="non-empty"):
        load_vector_matrix(empty)


def test_sift1m_paths_fails_with_explicit_acquisition_guidance(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError, match="fetch_sift1m.py"):
        sift1m_paths(tmp_path / "sift")


def test_distribution_stats_include_uncertainty() -> None:
    stats = compute_distribution_stats([1.0, 2.0, 3.0, 4.0])

    assert stats["count"] == 4
    assert stats["ci95_low"] < stats["mean"] < stats["ci95_high"]

    with pytest.raises(ValueError, match="must not be empty"):
        compute_distribution_stats([])

    integer_stats = compute_integer_stats([1, 2, 3, 4])
    assert integer_stats["count"] == 4
    assert integer_stats["min"] == 1
    assert integer_stats["ci95_low"] < integer_stats["mean"] < integer_stats["ci95_high"]


def test_entropy_and_code_distribution_handle_empty_histogram() -> None:
    assert compute_shannon_entropy([0, 0, 0, 0]) == 0.0
    summary = summarize_code_distribution([2, 2, 0, 0], levels=4)

    assert summary["entropy_bits"] == pytest.approx(1.0)
    assert summary["occupied_codes"] == 2
    assert summary["code_occupancy"] == pytest.approx(0.5)


def test_reconstruction_metrics_validate_and_measure_batches() -> None:
    reference = np.array([[1.0, 0.0], [0.0, 1.0]], dtype=np.float32)
    candidate = np.array([[1.0, 0.0], [1.0, 0.0]], dtype=np.float32)
    reference_tensor = torch.from_numpy(reference)
    candidate_tensor = torch.from_numpy(candidate)

    assert mse(reference_tensor, candidate_tensor) == pytest.approx(0.5)
    assert mean_cosine_similarity(reference_tensor, candidate_tensor) == pytest.approx(0.5)
    assert relative_l2_error(reference_tensor, candidate_tensor) == pytest.approx(1.0)

    with pytest.raises(ValueError, match="zero reference"):
        relative_l2_error(torch.zeros(2), torch.ones(2))
