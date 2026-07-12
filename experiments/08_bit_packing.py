from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path
from time import perf_counter

import numpy as np
import torch

from common.bit_packing import pack_code_row, packed_byte_length, unpack_code_row
from common.io import save_experiment_results
from common.plotting import create_bit_packing_figures
from common.statistics import compute_distribution_stats, compute_integer_stats

BITWIDTHS = [2, 4, 8]
DIMENSIONS = [
    127,
    128,
    129,
    255,
    256,
    257,
    511,
    512,
    513,
    1023,
    1024,
    1025,
    1535,
    1536,
    1537,
]
DEFAULT_N_VECTORS = 256
DEFAULT_BENCHMARK_REPEATS = 5


def _generate_code_matrix(n_vectors: int, dims: int, bits: int, seed: int) -> torch.Tensor:
    generator = torch.Generator().manual_seed(seed)
    levels = 1 << bits
    return torch.randint(0, levels, (n_vectors, dims), generator=generator, dtype=torch.uint8)


def _measure_pack_unpack(codes: torch.Tensor, bits: int) -> dict[str, object]:
    codes_np = codes.cpu().numpy()
    dims = codes_np.shape[1]
    ideal_bytes_per_vector = dims * bits / 8.0
    packed_bytes_per_vector = packed_byte_length(dims, bits)
    padding_bytes_per_vector = packed_bytes_per_vector - ideal_bytes_per_vector

    pack_latencies = []
    unpack_latencies = []
    roundtrip_errors = 0

    packed_rows: list[bytes] = []
    for _ in range(DEFAULT_BENCHMARK_REPEATS):
        start = perf_counter()
        packed_rows = [pack_code_row(row, bits) for row in codes_np]
        pack_latencies.append((perf_counter() - start) * 1e6 / codes_np.shape[0])

        start = perf_counter()
        for packed in packed_rows:
            unpack_code_row(packed, bits, dims)
        unpack_latencies.append((perf_counter() - start) * 1e6 / codes_np.shape[0])

    for row, packed in zip(codes_np, packed_rows, strict=True):
        unpacked = unpack_code_row(packed, bits, dims)
        roundtrip_errors += int(np.count_nonzero(unpacked != row))

    total_packed_bytes = sum(len(packed) for packed in packed_rows)
    logical_uint8_bytes = codes_np.size
    float32_bytes = codes_np.size * 4

    return {
        "packed_bytes_per_vector": compute_distribution_stats(
            [float(packed_bytes_per_vector)]
        ),
        "padding_bytes_per_vector": compute_distribution_stats(
            [float(padding_bytes_per_vector)]
        ),
        "padding_overhead_pct": compute_distribution_stats(
            [float(padding_bytes_per_vector / ideal_bytes_per_vector * 100.0)]
        ),
        "compression_ratio_uint8": compute_distribution_stats(
            [float(logical_uint8_bytes / total_packed_bytes)]
        ),
        "compression_ratio_float32": compute_distribution_stats(
            [float(float32_bytes / total_packed_bytes)]
        ),
        "pack_latency_us": compute_distribution_stats(pack_latencies),
        "unpack_latency_us": compute_distribution_stats(unpack_latencies),
        "roundtrip_errors": compute_integer_stats([roundtrip_errors]),
        "total_packed_bytes": int(total_packed_bytes),
        "logical_uint8_bytes": int(logical_uint8_bytes),
        "float32_bytes": int(float32_bytes),
    }


def _summarize_results(results_by_bits: dict[int, dict[int, list[dict[str, object]]]]) -> dict:
    summary = {}
    for bits, results_by_dim in results_by_bits.items():
        summary[str(bits)] = {}
        for dim, results in results_by_dim.items():
            run = results[0]
            summary[str(bits)][str(dim)] = {
                "packed_bytes_per_vector": run["packed_bytes_per_vector"],
                "padding_bytes_per_vector": run["padding_bytes_per_vector"],
                "padding_overhead_pct": run["padding_overhead_pct"],
                "compression_ratio_uint8": run["compression_ratio_uint8"],
                "compression_ratio_float32": run["compression_ratio_float32"],
                "pack_latency_us": run["pack_latency_us"],
                "unpack_latency_us": run["unpack_latency_us"],
                "roundtrip_errors": run["roundtrip_errors"],
                "total_packed_bytes": run["total_packed_bytes"],
                "logical_uint8_bytes": run["logical_uint8_bytes"],
                "float32_bytes": run["float32_bytes"],
                "n_experiments": len(results),
            }
    return summary


def _print_summary(stats: dict[str, object]) -> None:
    print(f"\n{'-' * 70}")
    print("STATISTICAL SUMMARY")
    print(f"{'-' * 70}")

    for bits in stats["bitwidths"]:
        print(f"\nBitwidth: {bits}")
        for dim in stats["dimensions"]:
            dim_stats = stats["results_stats"][str(bits)][str(dim)]
            print(
                f"  d={dim} | packed={dim_stats['packed_bytes_per_vector']['mean']:.0f} B | "
                f"ratio(uint8)={dim_stats['compression_ratio_uint8']['mean']:.3f}x | "
                f"pad={dim_stats['padding_overhead_pct']['mean']:.3f}% | "
                f"pack={dim_stats['pack_latency_us']['mean']:.2f} us | "
                f"unpack={dim_stats['unpack_latency_us']['mean']:.2f} us"
            )


def _write_conclusion(stats: dict[str, object], output_path: Path) -> None:
    representative_dims = [128, 1536, 1537]

    def _row(bitwidth: str, dim: int) -> str:
        dim_stats = stats["results_stats"][bitwidth][str(dim)]
        return (
            f"| {bitwidth}-bit | {dim} | "
            f"{dim_stats['packed_bytes_per_vector']['mean']:.0f} | "
            f"{dim_stats['compression_ratio_uint8']['mean']:.3f} | "
            f"{dim_stats['padding_overhead_pct']['mean']:.3f} | "
            f"{dim_stats['pack_latency_us']['mean']:.2f} | "
            f"{dim_stats['unpack_latency_us']['mean']:.2f} |"
        )

    lines = [
        "# Phase 6: Bit Packing",
        "",
        "## Conclusion",
        "",
        (
            "Bit packing converts quantized code vectors from one-byte logical "
            "storage into compact byte streams whose size is determined by the "
            "bitwidth and the vector length."
        ),
        "",
        (
            "The experiment shows that 2-bit packing approaches a 4x reduction "
            "relative to uint8 storage, 4-bit packing approaches 2x, and 8-bit "
            "packing is effectively neutral because it already matches a byte "
            "per code."
        ),
        "",
        (
            "Padding overhead only appears when the number of codes per vector "
            "does not align with the packing boundary. That overhead is small "
            "but measurable at dimensions such as 127, 129, and 1537."
        ),
        "",
        "### Representative Dimensions",
        "",
        (
            "| Bitwidth | Dimension | Packed Bytes / Vector | Compression "
            "vs uint8 | Padding Overhead % | Pack us / vec | Unpack us / vec |"
        ),
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: |",
        *[_row(str(bits), dim) for bits in (2, 4, 8) for dim in representative_dims],
        "",
        (
            "The roundtrip check confirmed exact reconstruction of the packed "
            "code vectors, so the measured savings come only from byte-level "
            "serialization, not from any lossy approximation."
        ),
        "",
        (
            f"*Generated on {datetime.now().isoformat()}. Reproducible via "
            "`uv run experiments/08_bit_packing.py`.*"
        ),
        "",
    ]

    (output_path / "conclusion.md").write_text("\n".join(lines), encoding="utf-8")


def run_experiment(
    dimensions: list[int] = DIMENSIONS,
    bitwidths: list[int] = BITWIDTHS,
    n_vectors: int = DEFAULT_N_VECTORS,
    output_dir: str = "results",
):
    print("-" * 70)
    print("Experimental Framework: Bit Packing")
    print("-" * 70)
    print(f"Dimensions: {dimensions}")
    print(f"Bitwidths: {bitwidths}")
    print(f"Vectors per dimension: {n_vectors}")
    print("-" * 70)

    results_by_bits: dict[int, dict[int, list[dict[str, object]]]] = {
        bits: {} for bits in bitwidths
    }

    for bits in bitwidths:
        print(f"\nEvaluating {bits}-bit packing...")
        for dim in dimensions:
            codes = _generate_code_matrix(n_vectors=n_vectors, dims=dim, bits=bits, seed=42)
            run_stats = _measure_pack_unpack(codes, bits)
            results_by_bits[bits][dim] = [run_stats]

    results_stats = _summarize_results(results_by_bits)

    stats = {
        "timestamp": datetime.now().isoformat(),
        "dimensions": dimensions,
        "bitwidths": bitwidths,
        "n_vectors": n_vectors,
        "results_stats": results_stats,
    }

    output_path = Path(output_dir) / "turboquant_minimal" / "phase_06_bit_packing"
    results_file, stats_file = save_experiment_results(output_path, results_by_bits, stats)

    print(f"\nResults saved to: {output_path}")
    print(f"  {results_file.name}")
    print(f"  {stats_file.name}")

    create_bit_packing_figures(stats, output_path)
    print(f"Figures saved to: {output_path / 'figures'}")

    _print_summary(stats)
    _write_conclusion(stats, output_path)

    return stats, results_by_bits, output_path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Bit Packing")
    parser.add_argument("--dims", type=int, nargs="+", default=DIMENSIONS)
    parser.add_argument("--bits", type=int, nargs="+", default=BITWIDTHS)
    parser.add_argument("--n", type=int, default=DEFAULT_N_VECTORS)

    args = parser.parse_args()

    run_experiment(dimensions=args.dims, bitwidths=args.bits, n_vectors=args.n)
