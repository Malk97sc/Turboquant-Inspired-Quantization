from __future__ import annotations

from dataclasses import dataclass
from time import perf_counter

import faiss
import numpy as np
from numpy.typing import NDArray

FloatMatrix = NDArray[np.float32]
IntMatrix = NDArray[np.int64]
FAISS_RECOMMENDED_POINTS_PER_CENTROID = 39


@dataclass(frozen=True, slots=True)
class SearchBenchmark:
    labels: IntMatrix
    latency_ms_per_query: list[float]


def pq_training_size_requirement(
    subquantizers: int,
    bits: int,
    *,
    min_points_per_centroid: int = FAISS_RECOMMENDED_POINTS_PER_CENTROID,
) -> int:
    """Return the benchmark training heuristic for a PQ configuration.

    FAISS trains one codebook with ``2**bits`` centroids for each subquantizer.
    The benchmark requires the configured number of samples per centroid for
    every codebook, making the selected training budget explicit in ``M``.
    """
    if subquantizers <= 0:
        raise ValueError("subquantizers must be positive")
    if not 1 <= bits <= 8:
        raise ValueError("bits must be between 1 and 8")
    if min_points_per_centroid <= 0:
        raise ValueError("min_points_per_centroid must be positive")
    return subquantizers * (1 << bits) * min_points_per_centroid


def as_float32_matrix(vectors: np.ndarray) -> FloatMatrix:
    """Return a contiguous two-dimensional float32 matrix."""
    matrix = np.asarray(vectors, dtype=np.float32)
    if matrix.ndim != 2:
        raise ValueError("vectors must be a two-dimensional matrix")
    return np.ascontiguousarray(matrix)


def normalize_rows(vectors: np.ndarray) -> FloatMatrix:
    """Normalize nonzero matrix rows for inner-product retrieval."""
    matrix = as_float32_matrix(vectors).copy()
    norms = np.linalg.norm(matrix, axis=1, keepdims=True)
    if np.any(norms == 0):
        raise ValueError("vectors must not contain zero rows")
    return np.ascontiguousarray(matrix / norms, dtype=np.float32)


def build_flat_ip_index(vectors: np.ndarray) -> faiss.Index:
    """Build an exact FAISS inner-product index."""
    database = as_float32_matrix(vectors)
    if database.shape[0] == 0 or database.shape[1] == 0:
        raise ValueError("database must be non-empty")
    index = faiss.IndexFlatIP(database.shape[1])
    index.add(database)
    return index


def build_pq_index(
    training_vectors: np.ndarray,
    database_vectors: np.ndarray,
    *,
    subquantizers: int,
    bits: int,
    use_opq: bool = False,
    pq_iterations: int = 25,
    opq_iterations: int = 10,
    seed: int = 42,
    min_points_per_centroid: int = FAISS_RECOMMENDED_POINTS_PER_CENTROID,
) -> faiss.Index:
    """Train and populate a validated PQ or OPQ inner-product index."""
    training = as_float32_matrix(training_vectors)
    database = as_float32_matrix(database_vectors)
    dimension = database.shape[1]

    index = train_pq_index(
        training,
        dimension=dimension,
        subquantizers=subquantizers,
        bits=bits,
        use_opq=use_opq,
        pq_iterations=pq_iterations,
        opq_iterations=opq_iterations,
        seed=seed,
        min_points_per_centroid=min_points_per_centroid,
    )
    if database.shape[0] == 0:
        raise ValueError("database matrices must be non-empty")
    index.add(database)
    return index


def train_pq_index(
    training_vectors: np.ndarray,
    *,
    dimension: int,
    subquantizers: int,
    bits: int,
    use_opq: bool = False,
    pq_iterations: int = 25,
    opq_iterations: int = 10,
    seed: int = 42,
    min_points_per_centroid: int = FAISS_RECOMMENDED_POINTS_PER_CENTROID,
) -> faiss.Index:
    """Create and train a PQ or OPQ index without adding database vectors."""
    training = as_float32_matrix(training_vectors)

    if training.shape[0] == 0 or dimension <= 0:
        raise ValueError("training matrix and dimension must be non-empty")
    if subquantizers <= 0:
        raise ValueError("subquantizers must be positive")
    if not 1 <= bits <= 8:
        raise ValueError("bits must be between 1 and 8")
    if pq_iterations <= 0 or opq_iterations <= 0:
        raise ValueError("training iteration counts must be positive")
    if min_points_per_centroid <= 0:
        raise ValueError("min_points_per_centroid must be positive")
    if training.shape[1] != dimension:
        raise ValueError("training vectors must have the configured dimension")
    if dimension % subquantizers != 0:
        raise ValueError("dimension must be divisible by the number of subquantizers")
    if dimension // subquantizers == 2 and bits < 3:
        raise ValueError("FAISS search requires at least 3 bits for two-dimensional PQ subvectors")
    training_bits = 8 if use_opq else bits
    minimum_training_size = pq_training_size_requirement(
        subquantizers,
        training_bits,
        min_points_per_centroid=min_points_per_centroid,
    )
    if training.shape[0] < minimum_training_size:
        raise ValueError(
            f"training set must contain at least {minimum_training_size} vectors "
            f"({min_points_per_centroid} per centroid)"
        )

    product_quantizer = faiss.IndexPQ(
        dimension,
        subquantizers,
        bits,
        faiss.METRIC_INNER_PRODUCT,
    )
    product_quantizer.pq.cp.niter = pq_iterations
    product_quantizer.pq.cp.seed = seed

    index: faiss.Index = product_quantizer
    if use_opq:
        rotation = faiss.OPQMatrix(dimension, subquantizers)
        rotation.niter = opq_iterations
        rotation.niter_pq = pq_iterations
        rotation.max_train_points = training.shape[0]
        index = faiss.IndexPreTransform(rotation, product_quantizer)

    index.train(training)
    return index


def benchmark_search(
    index: faiss.Index,
    queries: np.ndarray,
    *,
    top_k: int,
    repeats: int,
    warmup_runs: int = 1,
) -> SearchBenchmark:
    """Warm up and repeatedly time a FAISS search workload."""
    query_matrix = as_float32_matrix(queries)
    if top_k <= 0:
        raise ValueError("top_k must be positive")
    if repeats <= 0:
        raise ValueError("repeats must be positive")
    if warmup_runs < 0:
        raise ValueError("warmup_runs must be non-negative")
    if query_matrix.shape[0] == 0:
        raise ValueError("queries must not be empty")
    if top_k > index.ntotal:
        raise ValueError("top_k cannot exceed the number of indexed vectors")

    for _ in range(warmup_runs):
        index.search(query_matrix, top_k)

    latencies: list[float] = []
    labels: IntMatrix = np.empty((query_matrix.shape[0], top_k), dtype=np.int64)
    for _ in range(repeats):
        start = perf_counter()
        _, labels = index.search(query_matrix, top_k)
        elapsed_ms = (perf_counter() - start) * 1000.0
        latencies.append(elapsed_ms / query_matrix.shape[0])

    return SearchBenchmark(labels=labels, latency_ms_per_query=latencies)


def recall_at_k(
    reference_labels: IntMatrix,
    candidate_labels: IntMatrix,
    k_values: list[int],
) -> dict[str, float]:
    """Compute mean top-k neighborhood overlap against reference labels."""
    reference = np.asarray(reference_labels)
    candidate = np.asarray(candidate_labels)

    if reference.ndim != 2 or candidate.ndim != 2:
        raise ValueError("label arrays must be two-dimensional")
    if reference.shape[0] != candidate.shape[0]:
        raise ValueError("reference and candidate results must contain the same queries")
    if reference.shape[0] == 0:
        raise ValueError("label arrays must not be empty")

    recalls: dict[str, float] = {}
    for k in k_values:
        if k <= 0 or k > min(reference.shape[1], candidate.shape[1]):
            raise ValueError("each recall cutoff must fit within both result matrices")

        overlap = 0
        for reference_row, candidate_row in zip(reference, candidate, strict=True):
            overlap += len(set(reference_row[:k]) & set(candidate_row[:k]))
        recalls[str(k)] = float(overlap / (reference.shape[0] * k))

    return recalls


def serialized_index_size(index: faiss.Index) -> int:
    """Measure the complete serialized FAISS index footprint in bytes."""
    return int(faiss.serialize_index(index).nbytes)
