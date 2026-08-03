from __future__ import annotations

from pathlib import Path

import numpy as np
from numpy.typing import NDArray

FloatMatrix = NDArray[np.float32]


def generate_clustered_unit_vectors(
    *,
    n_database: int,
    n_queries: int,
    dimension: int,
    n_clusters: int,
    seed: int,
    database_noise: float = 0.35,
    query_noise: float = 0.10,
) -> tuple[FloatMatrix, FloatMatrix]:
    """Generate the deterministic synthetic retrieval workload used by the experiments."""
    if min(n_database, n_queries, dimension, n_clusters) <= 0:
        raise ValueError("dataset sizes, dimension, and cluster count must be positive")
    if n_queries > n_database:
        raise ValueError("n_queries cannot exceed n_database")
    if database_noise < 0 or query_noise < 0:
        raise ValueError("noise scales must be non-negative")

    generator = np.random.default_rng(seed)
    centers = _normalize_rows(generator.standard_normal((n_clusters, dimension)))
    assignments = generator.integers(0, n_clusters, size=n_database)
    database_perturbations = _normalize_rows(generator.standard_normal((n_database, dimension)))
    database = _normalize_rows(centers[assignments] + database_noise * database_perturbations)

    anchor_ids = generator.choice(n_database, size=n_queries, replace=False)
    query_perturbations = _normalize_rows(generator.standard_normal((n_queries, dimension)))
    queries = _normalize_rows(database[anchor_ids] + query_noise * query_perturbations)
    return database, queries


def load_vector_matrix(path: str | Path, *, limit: int | None = None) -> FloatMatrix:
    """Load a two-dimensional float matrix from .npy or FAISS .fvecs data."""
    source = Path(path)
    if not source.is_file():
        raise FileNotFoundError(source)
    if limit is not None and limit <= 0:
        raise ValueError("limit must be positive")

    if source.suffix == ".npy":
        vectors = np.load(source, allow_pickle=False)
    elif source.suffix == ".fvecs":
        vectors = _read_fvecs(source)
    else:
        raise ValueError("supported dataset formats are .npy and .fvecs")

    matrix = np.asarray(vectors, dtype=np.float32)
    if matrix.ndim != 2 or matrix.shape[0] == 0 or matrix.shape[1] == 0:
        raise ValueError("dataset must be a non-empty two-dimensional matrix")
    if limit is not None:
        matrix = matrix[:limit]
    if not np.isfinite(matrix).all():
        raise ValueError("dataset must contain only finite values")
    return np.ascontiguousarray(matrix)


def _read_fvecs(path: Path) -> FloatMatrix:
    raw = np.fromfile(path, dtype=np.int32)
    if raw.size == 0:
        raise ValueError("fvecs file is empty")

    dimension = int(raw[0])
    row_width = dimension + 1
    if dimension <= 0 or raw.size % row_width != 0:
        raise ValueError("invalid fvecs record layout")

    records = raw.reshape(-1, row_width)
    if not np.all(records[:, 0] == dimension):
        raise ValueError("fvecs records do not share one dimension")
    return records[:, 1:].view(np.float32).copy()


def _normalize_rows(vectors: np.ndarray) -> FloatMatrix:
    matrix = np.asarray(vectors, dtype=np.float32)
    norms = np.linalg.norm(matrix, axis=1, keepdims=True)
    return np.ascontiguousarray(matrix / np.maximum(norms, np.finfo(np.float32).eps))
