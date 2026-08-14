from __future__ import annotations

from pathlib import Path

import numpy as np
from numpy.typing import NDArray

FloatMatrix = NDArray[np.float32]
SIFT1M_DIRECTORY = Path("data/sift")
SIFT1M_BASE_FILE = "sift_base.fvecs"
SIFT1M_QUERY_FILE = "sift_query.fvecs"
SIFT1M_DIMENSION = 128
SIFT1M_BASE_VECTORS = 1_000_000
SIFT1M_QUERY_VECTORS = 10_000


def sift1m_paths(data_dir: Path = SIFT1M_DIRECTORY) -> tuple[Path, Path]:
    """Validate and return the canonical local SIFT1M base/query paths."""
    base_path = data_dir / SIFT1M_BASE_FILE
    query_path = data_dir / SIFT1M_QUERY_FILE
    missing = [str(path) for path in (base_path, query_path) if not path.is_file()]
    if missing:
        raise FileNotFoundError(
            "SIFT1M data is missing. Expected "
            f"{base_path} and {query_path}. Run `uv run scripts/fetch_sift1m.py` "
            "or use `--dataset synthetic` for the explicit synthetic workload. "
            f"Missing: {', '.join(missing)}"
        )
    base_shape = vector_matrix_shape(base_path)
    query_shape = vector_matrix_shape(query_path)
    if base_shape != (SIFT1M_BASE_VECTORS, SIFT1M_DIMENSION):
        raise ValueError(
            f"invalid SIFT1M base file at {base_path}: expected "
            f"{SIFT1M_BASE_VECTORS}x{SIFT1M_DIMENSION}, found {base_shape[0]}x{base_shape[1]}"
        )
    if query_shape != (SIFT1M_QUERY_VECTORS, SIFT1M_DIMENSION):
        raise ValueError(
            f"invalid SIFT1M query file at {query_path}: expected "
            f"{SIFT1M_QUERY_VECTORS}x{SIFT1M_DIMENSION}, found {query_shape[0]}x{query_shape[1]}"
        )
    return base_path, query_path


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


def load_vector_matrix(
    path: str | Path,
    *,
    limit: int | None = None,
    indices: NDArray[np.int64] | None = None,
) -> FloatMatrix:
    """Load a two-dimensional float matrix from .npy or FAISS .fvecs data."""
    source = Path(path)
    if not source.is_file():
        raise FileNotFoundError(source)
    if limit is not None and limit <= 0:
        raise ValueError("limit must be positive")
    if limit is not None and indices is not None:
        raise ValueError("limit and indices are mutually exclusive")
    if indices is not None:
        indices = np.asarray(indices, dtype=np.int64)
        if indices.ndim != 1 or indices.size == 0 or np.any(indices < 0):
            raise ValueError("indices must be a non-empty vector of non-negative integers")

    if source.suffix == ".npy":
        vectors = np.load(source, allow_pickle=False, mmap_mode="r")
    elif source.suffix == ".fvecs":
        vectors = _read_fvecs(source)
    else:
        raise ValueError("supported dataset formats are .npy and .fvecs")

    matrix = np.asarray(vectors, dtype=np.float32)
    if matrix.ndim != 2 or matrix.shape[0] == 0 or matrix.shape[1] == 0:
        raise ValueError("dataset must be a non-empty two-dimensional matrix")
    if indices is not None:
        if int(np.max(indices)) >= matrix.shape[0]:
            raise ValueError("indices contain a row outside the dataset")
        matrix = matrix[indices]
    elif limit is not None:
        matrix = matrix[:limit]
    if not np.isfinite(matrix).all():
        raise ValueError("dataset must contain only finite values")
    return np.ascontiguousarray(matrix)


def _read_fvecs(path: Path) -> FloatMatrix:
    raw = np.memmap(path, mode="r", dtype=np.int32)
    if raw.size == 0:
        raise ValueError("fvecs file is empty")

    dimension = int(raw[0])
    row_width = dimension + 1
    if dimension <= 0 or raw.size % row_width != 0:
        raise ValueError("invalid fvecs record layout")

    records = raw.reshape(-1, row_width)
    if not np.all(records[:, 0] == dimension):
        raise ValueError("fvecs records do not share one dimension")
    return records[:, 1:].view(np.float32)


def vector_matrix_shape(path: str | Path) -> tuple[int, int]:
    """Return dataset rows and dimensions without copying the vector payload."""
    source = Path(path)
    if not source.is_file():
        raise FileNotFoundError(source)
    if source.suffix == ".npy":
        matrix = np.load(source, allow_pickle=False, mmap_mode="r")
        if matrix.ndim != 2:
            raise ValueError("dataset must be a two-dimensional matrix")
        return int(matrix.shape[0]), int(matrix.shape[1])
    if source.suffix == ".fvecs":
        matrix = _read_fvecs(source)
        return int(matrix.shape[0]), int(matrix.shape[1])
    raise ValueError("supported dataset formats are .npy and .fvecs")


def deterministic_sample_indices(size: int, count: int, seed: int) -> NDArray[np.int64]:
    """Select a reproducible unordered subset without favoring early file records."""
    if size <= 0 or count <= 0 or count > size:
        raise ValueError("count must be between 1 and size")
    generator = np.random.default_rng(seed)
    return generator.choice(size, size=count, replace=False).astype(np.int64, copy=False)


def _normalize_rows(vectors: np.ndarray) -> FloatMatrix:
    matrix = np.asarray(vectors, dtype=np.float32)
    norms = np.linalg.norm(matrix, axis=1, keepdims=True)
    return np.ascontiguousarray(matrix / np.maximum(norms, np.finfo(np.float32).eps))
