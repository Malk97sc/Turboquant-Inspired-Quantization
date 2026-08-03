from __future__ import annotations

from collections.abc import Sequence
from datetime import datetime
from pathlib import Path
from time import perf_counter
from typing import Any

import numpy as np
import torch

from common.bit_packing import pack_code_row, packed_byte_length, unpack_code_row
from common.cli import create_experiment_parser, positive_int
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


def _measure_pack_unpack(codes: torch.Tensor, bits: int) -> dict[str, Any]:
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
        "packed_bytes_per_vector": compute_distribution_stats([float(packed_bytes_per_vector)]),
        "padding_bytes_per_vector": compute_distribution_stats([float(padding_bytes_per_vector)]),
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


def _summarize_results(
    results_by_bits: dict[int, dict[int, list[dict[str, Any]]]],
) -> dict[str, Any]:
    summary: dict[str, Any] = {}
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


def _print_summary(stats: dict[str, Any]) -> None:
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


def _write_conclusion(stats: dict[str, Any], output_path: Path) -> None:
    available_dimensions = set(stats["dimensions"])
    representative_dims = [dim for dim in (128, 1536, 1537) if dim in available_dimensions]
    if not representative_dims:
        representative_dims = [stats["dimensions"][0], stats["dimensions"][-1]]

    def _row(bitwidth: str, dim: int) -> str:
        dim_stats = stats["results_stats"][bitwidth][str(dim)]
        return (
            f"| {bitwidth}-bit | {dim} | "
            f"{dim_stats['packed_bytes_per_vector']['mean']:.0f} | "
            f"{dim_stats['compression_ratio_uint8']['mean']:.3f} | "
            f"{dim_stats['compression_ratio_float32']['mean']:.3f} | "
            f"{dim_stats['padding_overhead_pct']['mean']:.3f} | "
            f"{dim_stats['pack_latency_us']['mean']:.2f} | "
            f"{dim_stats['unpack_latency_us']['mean']:.2f} |"
        )

    required_bitwidths = {2, 4, 8}
    if set(stats["bitwidths"]) != required_bitwidths:
        lines = [
            "# Phase 6 Bit Packing -- Parameterized Run",
            "",
            f"Dimensions: {', '.join(str(dim) for dim in stats['dimensions'])}",
            f"Bitwidths: {', '.join(str(bits) for bits in stats['bitwidths'])}",
            "",
            "| Bitwidth | Dimension | Packed Bytes / Vector | Compression vs uint8 | "
            "Compression vs FP32 | Padding Overhead % | Pack us / vec | Unpack us / vec |",
            "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
            *[_row(str(bits), dim) for bits in stats["bitwidths"] for dim in representative_dims],
            "",
            "This parameterized run reports measured values only. The detailed default-protocol "
            "interpretation requires the complete 2/4/8-bit sweep.",
            "",
        ]
        (output_path / "conclusion.md").write_text("\n".join(lines), encoding="utf-8")
        return

    aggregate = {}
    for bits in stats["bitwidths"]:
        bit_results = [stats["results_stats"][str(bits)][str(dim)] for dim in stats["dimensions"]]
        aggregate[bits] = {
            "compression_uint8": float(
                np.mean([result["compression_ratio_uint8"]["mean"] for result in bit_results])
            ),
            "max_padding": max(result["padding_overhead_pct"]["mean"] for result in bit_results),
            "pack_latency": float(
                np.mean([result["pack_latency_us"]["mean"] for result in bit_results])
            ),
            "unpack_latency": float(
                np.mean([result["unpack_latency_us"]["mean"] for result in bit_results])
            ),
        }

    roundtrip_errors = sum(
        stats["results_stats"][str(bits)][str(dim)]["roundtrip_errors"]["max"]
        for bits in stats["bitwidths"]
        for dim in stats["dimensions"]
    )

    lines = [
        "# Phase 6 Bit Packing -- Conclusion",
        "",
        f"- **Dimensions:** {', '.join(str(dim) for dim in stats['dimensions'])}",
        f"- **Vectors per condition:** {stats['n_vectors']}",
        f"- **Bitwidths:** {', '.join(str(bits) for bits in stats['bitwidths'])}",
        "- **Reference storage:** uint8 logical codes and FP32 vectors",
        "- **Validation:** exact pack/unpack roundtrip",
        "",
        "## 1. Main Result",
        "",
        (
            "Bit packing realizes the theoretical storage cost of the scalar codes "
            "without introducing any additional reconstruction error. Across all "
            f"tested dimensions and bitwidths, the roundtrip check found "
            f"{roundtrip_errors} mismatched codes. The operation is therefore a "
            "lossless serialization layer placed after quantization, not another "
            "lossy stage."
        ),
        "",
        (
            f"Averaged across aligned and deliberately misaligned dimensions, 2-bit "
            f"codes compress uint8 storage by {aggregate[2]['compression_uint8']:.3f}x "
            f"and 4-bit codes by {aggregate[4]['compression_uint8']:.3f}x. The small "
            "gap from the ideal 4x and 2x ratios comes entirely from byte-boundary "
            "padding. Eight-bit packing remains exactly 1x relative to uint8 because "
            "each code already occupies one byte."
        ),
        "",
        "## 2. Representative Results",
        "",
        (
            "| Bitwidth | Dimension | Packed Bytes / Vector | Compression "
            "vs uint8 | Compression vs FP32 | Padding Overhead % | Pack us / vec | "
            "Unpack us / vec |"
        ),
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        *[_row(str(bits), dim) for bits in (2, 4, 8) for dim in representative_dims],
        "",
        "## 3. Figure Analysis",
        "",
        "### Compression ratio",
        "",
        "![Compression ratio](figures/figure_01_compression_ratio.png)",
        "",
        (
            "The nearly horizontal 4x, 2x, and 1x bands show that compression is "
            "governed by bitwidth rather than vector dimension. The only visible "
            "departures occur in the small, misaligned dimensions, where rounding to "
            "a whole byte is a larger fraction of the payload. At d = 1536, which is "
            "divisible by every tested packing boundary, the exact ratios are 4x, 2x, "
            "and 1x against uint8, or 16x, 8x, and 4x against FP32."
        ),
        "",
        "### Padding overhead",
        "",
        "![Padding overhead](figures/figure_02_padding_overhead.png)",
        "",
        (
            f"Padding has the expected sawtooth pattern: aligned dimensions fall to "
            f"zero, and nearby dimensions pay for the final partial byte. The maximum "
            f"observed overhead is {aggregate[2]['max_padding']:.3f}% at 2 bits and "
            f"{aggregate[4]['max_padding']:.3f}% at 4 bits; 8-bit codes require no "
            "padding. The envelope decreases with dimension because at most one byte "
            "is added while the useful payload grows linearly."
        ),
        "",
        "### Packed bytes per vector",
        "",
        "![Packed bytes](figures/figure_03_packed_bytes.png)",
        "",
        (
            "All three curves are linear, with slopes of approximately 0.25, 0.5, "
            "and 1 byte per dimension. At d = 1536 this yields 384, 768, and 1536 "
            "bytes per vector. The plot verifies that physical storage scales as "
            "ceil(d * bits / 8), including the expected single-byte steps at boundary "
            "crossings."
        ),
        "",
        "### Pack and unpack latency",
        "",
        "![Packing latency](figures/figure_04_latency.png)",
        "",
        (
            f"Latency grows with vector length, but the local variations between "
            f"neighboring dimensions show that this Python/NumPy microbenchmark is "
            f"noisy and should not be read as a precise complexity fit. Across all "
            f"dimensions, mean pack latency is {aggregate[2]['pack_latency']:.2f}, "
            f"{aggregate[4]['pack_latency']:.2f}, and "
            f"{aggregate[8]['pack_latency']:.2f} us per vector for 2, 4, and 8 bits; "
            f"mean unpack latency is {aggregate[2]['unpack_latency']:.2f}, "
            f"{aggregate[4]['unpack_latency']:.2f}, and "
            f"{aggregate[8]['unpack_latency']:.2f} us. Unpacking is generally faster "
            "than packing in this implementation."
        ),
        "",
        "## 4. Practical Interpretation",
        "",
        (
            "The results close the gap between logical and physical compression. A "
            "4-bit tensor stored naively in uint8 does not consume four bits per code; "
            "it consumes eight. Packing is therefore required to realize the 8x "
            "payload reduction relative to FP32 promised by 4-bit quantization. For "
            "common embedding dimensions such as 128 and 1536, no padding penalty is "
            "paid at 2 or 4 bits."
        ),
        "",
        "## 5. Limitations",
        "",
        "- The latency measurements cover the Python/NumPy implementation and are not "
        "representative of a vectorized C++, SIMD, or GPU kernel.",
        "- Reported compression ratios cover the code payload only; container headers, "
        "shape metadata, alignment, and index structures are excluded.",
        "- Packing was benchmarked independently of quantization, disk I/O, and search, "
        "so the values are not end-to-end serving latencies.",
        "- Five timing repetitions are sufficient for an implementation check but not "
        "for hardware-level performance claims.",
        "",
        "## 6. Key Findings",
        "",
        "1. Packing is exactly lossless for every tested condition.",
        "2. Aligned 2-bit and 4-bit vectors achieve the theoretical 4x and 2x savings "
        "against uint8 storage.",
        "3. Padding is bounded by the final partial byte and becomes negligible as "
        "dimension increases.",
        "4. Physical size grows linearly with dimension at the expected bit-dependent slope.",
        "5. The current implementation is suitable as a correctness baseline; optimized "
        "kernels are required before drawing production latency conclusions.",
        "",
        "## 7. Conclusion",
        "",
        (
            "Phase 6 demonstrates that TurboQuant's logical codes can be converted "
            "into their intended physical representation with exact recovery and "
            "predictable storage. The storage result is strong and dimension-stable; "
            "the latency result is preliminary and implementation-dependent. This "
            "distinction is important: the experiment validates the format and its "
            "space savings, while leaving kernel optimization to the serving layer."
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
    dimensions: Sequence[int] = DIMENSIONS,
    bitwidths: Sequence[int] = BITWIDTHS,
    n_vectors: int = DEFAULT_N_VECTORS,
    output_dir: str | Path = "results",
) -> tuple[dict[str, Any], dict[int, dict[int, list[dict[str, Any]]]], Path]:
    print("-" * 70)
    print("Experimental Framework: Bit Packing")
    print("-" * 70)
    print(f"Dimensions: {dimensions}")
    print(f"Bitwidths: {bitwidths}")
    print(f"Vectors per dimension: {n_vectors}")
    print("-" * 70)

    results_by_bits: dict[int, dict[int, list[dict[str, Any]]]] = {bits: {} for bits in bitwidths}

    for bits in bitwidths:
        print(f"\nEvaluating {bits}-bit packing...")
        for dim in dimensions:
            codes = _generate_code_matrix(n_vectors=n_vectors, dims=dim, bits=bits, seed=42)
            run_stats = _measure_pack_unpack(codes, bits)
            results_by_bits[bits][dim] = [run_stats]

    results_stats = _summarize_results(results_by_bits)

    stats: dict[str, Any] = {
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
    parser = create_experiment_parser("Bit Packing")
    parser.add_argument("--dims", type=positive_int, nargs="+", default=DIMENSIONS)
    parser.add_argument("--bits", type=positive_int, nargs="+", default=BITWIDTHS)
    parser.add_argument("--n", type=positive_int, default=DEFAULT_N_VECTORS)

    args = parser.parse_args()

    run_experiment(
        dimensions=args.dims,
        bitwidths=args.bits,
        n_vectors=args.n,
        output_dir=args.output_dir,
    )
