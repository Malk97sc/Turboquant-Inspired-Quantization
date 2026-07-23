from __future__ import annotations

from dataclasses import dataclass
from time import perf_counter

import faiss
import numpy as np


@dataclass(frozen=True, slots=True)
class SearchBenchmark:
    labels: np.ndarray
    latency_ms_per_query: list[float]


def as_float32_matrix(vectors: np.ndarray) -> np.ndarray:
    matrix = np.asarray(vectors, dtype=np.float32)
    if matrix.ndim != 2:
        raise ValueError("vectors must be a two-dimensional matrix")
    return np.ascontiguousarray(matrix)


def normalize_rows(vectors: np.ndarray) -> np.ndarray:
    matrix = as_float32_matrix(vectors).copy()
    faiss.normalize_L2(matrix)
    return matrix


def build_flat_ip_index(vectors: np.ndarray) -> faiss.Index:
    database = as_float32_matrix(vectors)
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
    pq_iterations: int = 20,
    opq_iterations: int = 10,
    seed: int = 42,
) -> faiss.Index:
    training = as_float32_matrix(training_vectors)
    database = as_float32_matrix(database_vectors)
    dimension = database.shape[1]

    if training.shape[1] != dimension:
        raise ValueError("training and database vectors must have the same dimension")
    if dimension % subquantizers != 0:
        raise ValueError("dimension must be divisible by the number of subquantizers")
    if training.shape[0] < 1 << bits:
        raise ValueError("training set must contain at least one sample per centroid")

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
    index.add(database)
    return index


def benchmark_search(
    index: faiss.Index,
    queries: np.ndarray,
    *,
    top_k: int,
    repeats: int,
    warmup_runs: int = 1,
) -> SearchBenchmark:
    query_matrix = as_float32_matrix(queries)
    if top_k <= 0:
        raise ValueError("top_k must be positive")
    if repeats <= 0:
        raise ValueError("repeats must be positive")

    for _ in range(warmup_runs):
        index.search(query_matrix, top_k)

    latencies = []
    labels = np.empty((query_matrix.shape[0], top_k), dtype=np.int64)
    for _ in range(repeats):
        start = perf_counter()
        _, labels = index.search(query_matrix, top_k)
        elapsed_ms = (perf_counter() - start) * 1000.0
        latencies.append(elapsed_ms / query_matrix.shape[0])

    return SearchBenchmark(labels=labels, latency_ms_per_query=latencies)


def recall_at_k(
    reference_labels: np.ndarray,
    candidate_labels: np.ndarray,
    k_values: list[int],
) -> dict[str, float]:
    reference = np.asarray(reference_labels)
    candidate = np.asarray(candidate_labels)

    if reference.ndim != 2 or candidate.ndim != 2:
        raise ValueError("label arrays must be two-dimensional")
    if reference.shape[0] != candidate.shape[0]:
        raise ValueError("reference and candidate results must contain the same queries")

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
    return int(faiss.serialize_index(index).nbytes)
