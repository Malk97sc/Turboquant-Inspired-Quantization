from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any

import torch
import torch.nn.functional as F

from common.cli import create_experiment_parser, positive_int
from common.io import save_experiment_results
from common.metrics import cosine_similarity, mse
from common.plotting import create_rotation_analysis_figures, create_single_run_figure
from common.statistics import ExperimentMeasurement, summarize_experiments
from turboquant_minimal.codec import MinTurboQuant


class RotationResult(ExperimentMeasurement):
    code_utilization: float
    logical_storage_bits: int
    fp32_storage_bits: int
    compression_ratio: float
    trial_index: int
    varied_seed: int
    fixed_seed: int
    study: str
    dims: int
    n_bits: int


STUDY_VARY_ROTATION_FIXED_INPUT = "vary_rotation_fixed_input"
STUDY_VARY_INPUT_FIXED_ROTATION = "vary_input_fixed_rotation"
FIXED_INPUT_SEED = 42
FIXED_ROTATION_SEED = 42
DEFAULT_EXPERIMENTS = 200


def _normalize(vector: torch.Tensor) -> torch.Tensor:
    return F.normalize(vector, dim=0)


def _gaussian_vector(dims: int, seed: int) -> torch.Tensor:
    generator = torch.Generator().manual_seed(seed)
    return torch.randn(dims, generator=generator)


def _summarize_study(results: list[RotationResult], dims: int, n_bits: int) -> dict[str, Any]:
    stats = summarize_experiments(results, dims=dims, n_bits=n_bits, n_experiments=len(results))
    levels = 2**n_bits
    utilization_values = [float(result["code_utilization"]) for result in results]
    return {
        **stats,
        "levels": levels,
        "mean_code_utilization": float(sum(utilization_values) / len(utilization_values)),
    }


def _print_summary(study_label: str, stats: dict[str, Any]) -> None:
    n = stats["n_experiments"]
    cosine = stats["cosine_sim"]
    mse_stats = stats["mse"]
    unique = stats["unique_codes"]

    print(study_label)
    print(f"{'-' * len(study_label)}")
    print(f"Trials: {n}")
    print(
        f"Cosine similarity: mean={cosine['mean']:.6f}, std={cosine['std']:.6f}, "
        f"95% CI=[{cosine['ci95_low']:.6f}, {cosine['ci95_high']:.6f}]"
    )
    print(
        f"MSE: mean={mse_stats['mean']:.2e}, std={mse_stats['std']:.2e}, "
        f"95% CI=[{mse_stats['ci95_low']:.2e}, {mse_stats['ci95_high']:.2e}]"
    )
    print(
        f"Unique codes: mean={unique['mean']:.2f}, range=[{unique['min']}, {unique['max']}], "
        f"mean utilization={stats['mean_code_utilization']:.4f}"
    )
    print("")


def run_single_experiment(
    input_vector: torch.Tensor,
    dims: int,
    n_bits: int,
    rotation_seed: int,
    trial_index: int,
    varied_seed: int,
    fixed_seed: int,
    study: str,
    verbose: bool = False,
) -> RotationResult:
    codec = MinTurboQuant(dim=dims, n_bits=n_bits, seed=rotation_seed, show_stats=verbose)

    x_norm = _normalize(input_vector)
    codes = codec.encode(input_vector)
    x_hat = codec.decode(codes)
    x_hat_norm = _normalize(x_hat)

    cos_sim = cosine_similarity(x_norm, x_hat_norm)
    mse_val = mse(x_norm, x_hat_norm)
    unique = torch.unique(codes).shape[0]

    levels = 2**n_bits
    code_utilization = unique / levels
    logical_storage_bits = dims * n_bits
    fp32_storage_bits = dims * 32
    compression_ratio = fp32_storage_bits / logical_storage_bits

    metrics = RotationResult(
        cosine_sim=cos_sim,
        mse=mse_val,
        unique_codes=unique,
        code_utilization=code_utilization,
        logical_storage_bits=logical_storage_bits,
        fp32_storage_bits=fp32_storage_bits,
        compression_ratio=compression_ratio,
        trial_index=trial_index,
        varied_seed=varied_seed,
        fixed_seed=fixed_seed,
        study=study,
        dims=dims,
        n_bits=n_bits,
    )

    if verbose:
        print(
            f"[{study} trial={trial_index} varied_seed={varied_seed}] "
            f"cosine={cos_sim:.6f}, mse={mse_val:.2e}, unique_codes={unique}"
        )

    return metrics


def _run_vary_rotation_fixed_input(
    dims: int,
    n_bits: int,
    n_experiments: int,
) -> list[RotationResult]:
    fixed_input = _gaussian_vector(dims, FIXED_INPUT_SEED)
    results: list[RotationResult] = []
    for trial_index in range(n_experiments):
        results.append(
            run_single_experiment(
                input_vector=fixed_input,
                dims=dims,
                n_bits=n_bits,
                rotation_seed=trial_index,
                trial_index=trial_index,
                varied_seed=trial_index,
                fixed_seed=FIXED_INPUT_SEED,
                study=STUDY_VARY_ROTATION_FIXED_INPUT,
            )
        )
    return results


def _run_vary_input_fixed_rotation(
    dims: int,
    n_bits: int,
    n_experiments: int,
) -> list[RotationResult]:
    results: list[RotationResult] = []
    for trial_index in range(n_experiments):
        input_vector = _gaussian_vector(dims, trial_index)
        results.append(
            run_single_experiment(
                input_vector=input_vector,
                dims=dims,
                n_bits=n_bits,
                rotation_seed=FIXED_ROTATION_SEED,
                trial_index=trial_index,
                varied_seed=trial_index,
                fixed_seed=FIXED_ROTATION_SEED,
                study=STUDY_VARY_INPUT_FIXED_ROTATION,
            )
        )
    return results


def _write_conclusion(stats: dict[str, Any], output_path: Path) -> None:
    rotation_stats = stats["studies"][STUDY_VARY_ROTATION_FIXED_INPUT]["statistics"]
    input_stats = stats["studies"][STUDY_VARY_INPUT_FIXED_ROTATION]["statistics"]

    lines = [
        "# Phase 1 Rotation Analysis -- Conclusion",
        "",
        f"- **Dimensions:** {stats['dims']}",
        f"- **Bitwidth:** {stats['n_bits']} bits ({2 ** stats['n_bits']} reconstruction levels)",
        "- **Source:** normalized Gaussian vectors, N(0, I) projected to unit sphere",
        "- **Quantizer:** uniform scalar, nearest-level assignment, range +-4/sqrt(d)",
        f"- **Trials per study:** {stats['n_experiments']}",
        (
            f"- **Fixed-input study:** input seed {FIXED_INPUT_SEED}, "
            f"vary rotation seeds 0--{stats['n_experiments'] - 1}"
        ),
        (
            f"- **Fixed-rotation study:** rotation seed {FIXED_ROTATION_SEED}, "
            f"vary input seeds 0--{stats['n_experiments'] - 1}"
        ),
        "",
        "## Research question",
        "",
        "How much reconstruction variability is attributable to rotation randomness alone versus "
        "input randomness alone at one 512d/4b operating point?",
        "",
        "## Motivation",
        "",
        "The original Phase 1 design changed both the Gaussian input and the rotation seed at the "
        "same time. That was useful as a smoke test, but it could not separate the two sources of "
        "variability. This updated experiment isolates them with two 200-trial studies.",
        "",
        "## Experimental design",
        "",
        "Study A fixes one normalized Gaussian vector and varies only the rotation seed. "
        "Study B fixes one rotation seed and varies only the Gaussian input draw. "
        "Both studies use the same 512-dimensional, 4-bit nearest-level uniform pipeline.",
        "",
        "## Results",
        "",
        "| Study | Mean cosine | Cosine std | Mean MSE | MSE std | Mean unique codes |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
        (
            f"| Fixed input, vary rotation | {rotation_stats['cosine_sim']['mean']:.6f} | "
            f"{rotation_stats['cosine_sim']['std']:.6f} | {rotation_stats['mse']['mean']:.2e} | "
            f"{rotation_stats['mse']['std']:.2e} | {rotation_stats['unique_codes']['mean']:.2f} |"
        ),
        (
            f"| Fixed rotation, vary input | {input_stats['cosine_sim']['mean']:.6f} | "
            f"{input_stats['cosine_sim']['std']:.6f} | {input_stats['mse']['mean']:.2e} | "
            f"{input_stats['mse']['std']:.2e} | {input_stats['unique_codes']['mean']:.2f} |"
        ),
        "",
        "## Figure guide",
        "",
        "### Figure 1 -- Reconstruction quality by study",
        "",
        (
            "![Reconstruction quality by isolated study.]"
            "(figures/figure_01_reconstruction_quality.png)"
        ),
        "",
        "The top row compares cosine similarity and MSE when only the rotation changes. "
        "The bottom row shows the same metrics when only the input draw changes.",
        "",
        "### Figure 2 -- Code utilization by study",
        "",
        "![Code utilization by isolated study.](figures/figure_02_code_utilization.png)",
        "",
        "The top row compares unique-code counts and utilization for fixed input with variable "
        "rotation; the bottom row does the same for fixed rotation with variable input.",
        "",
        "### Figure 3 -- Mean-and-uncertainty comparison",
        "",
        (
            "![Study-level mean and 95 percent confidence intervals.]"
            "(figures/figure_03_study_comparison.png)"
        ),
        "",
        "This figure compares study-level means with 95% confidence intervals for cosine, MSE, "
        "and unique-code count, making the relative variability contributions easy to inspect.",
        "",
        "## Interpretation",
        "",
        (
            f"At this operating point, varying only the rotation seed yields cosine std "
            f"{rotation_stats['cosine_sim']['std']:.6f} and MSE std "
            f"{rotation_stats['mse']['std']:.2e}. Varying only the Gaussian input "
            f"yields cosine std {input_stats['cosine_sim']['std']:.6f} "
            f"and MSE std {input_stats['mse']['std']:.2e}."
        ),
        "",
        (
            "This isolates the earlier confound: the Phase 1 variability is not a single "
            "undifferentiated quantity. The updated design shows how much spread comes from "
            "rotation randomness alone and how much comes from changing the input sample."
        ),
        "",
        "## Robustness",
        "",
        "Using 200 trials per arm materially improves the precision of the variance estimates "
        "relative to the earlier 10-trial design. The experiment still remains local to one "
        "dimension, one bitrate, one source family, and one scalar quantizer.",
        "",
        "## Limitations",
        "",
        "- Only one operating point (512d, 4-bit, Gaussian source) is tested.",
        (
            "- Rotation sensitivity is estimated for one fixed vector, not across "
            "multiple fixed vectors."
        ),
        (
            "- Input sensitivity is estimated for one fixed rotation, not across "
            "multiple fixed rotations."
        ),
        (
            "- The result does not establish behavior for sparse, structured, or "
            "real embedding sources."
        ),
        "",
        "## Conclusion",
        "",
        (
            "The updated Phase 1 experiment replaces the earlier 10-trial confounded check with "
            "two 200-trial isolation studies. It now supports a narrower and more defensible "
            "claim: local variability can be measured separately for rotation randomness and input "
            "randomness at the archived 512d/4b Gaussian operating point."
        ),
        "",
        "*Generated on 2026-08-10. Reproducible via `uv run experiments/01_rotation_analysis.py`.*",
    ]
    (output_path / "conclusion.md").write_text("\n".join(lines), encoding="utf-8")


def run_experimental(
    dims: int = 512,
    n_bits: int = 4,
    n_experiments: int = DEFAULT_EXPERIMENTS,
    output_dir: str | Path = "results",
) -> tuple[dict[str, object], dict[str, list[RotationResult]], Path]:
    print(f"\n{'-' * 70}")
    print("Experimental Framework: Rotation Analysis")
    print(f"{'-' * 70}")
    print(f"Dimensions: {dims}")
    print(f"Quantization bits: {n_bits}")
    print(f"Trials per study: {n_experiments}")
    print(f"Fixed input seed: {FIXED_INPUT_SEED}")
    print(f"Fixed rotation seed: {FIXED_ROTATION_SEED}")
    print(f"{'-' * 70}\n")

    rotation_results = _run_vary_rotation_fixed_input(dims, n_bits, n_experiments)
    input_results = _run_vary_input_fixed_rotation(dims, n_bits, n_experiments)

    rotation_stats = _summarize_study(rotation_results, dims, n_bits)
    input_stats = _summarize_study(input_results, dims, n_bits)

    _print_summary("Study A: Fixed input, vary rotation", rotation_stats)
    _print_summary("Study B: Fixed rotation, vary input", input_stats)

    stats_payload: dict[str, object] = {
        "timestamp": datetime.now().isoformat(),
        "uniform_assignment": "nearest_reconstruction_level",
        "dims": dims,
        "n_bits": n_bits,
        "n_experiments": n_experiments,
        "studies": {
            STUDY_VARY_ROTATION_FIXED_INPUT: {
                "label": "Fixed input, vary rotation",
                "fixed_input_seed": FIXED_INPUT_SEED,
                "varied_rotation_seeds": [0, n_experiments - 1],
                "statistics": rotation_stats,
            },
            STUDY_VARY_INPUT_FIXED_ROTATION: {
                "label": "Fixed rotation, vary input",
                "fixed_rotation_seed": FIXED_ROTATION_SEED,
                "varied_input_seeds": [0, n_experiments - 1],
                "statistics": input_stats,
            },
        },
    }

    detailed_results = {
        STUDY_VARY_ROTATION_FIXED_INPUT: rotation_results,
        STUDY_VARY_INPUT_FIXED_ROTATION: input_results,
    }

    exp_name = "phase_01_rotation_analysis"
    output_path = Path(output_dir) / "turboquant_inspired" / exp_name

    for legacy_figure in output_path.glob("figure_*.png"):
        legacy_figure.unlink(missing_ok=True)

    results_file, stats_file = save_experiment_results(output_path, detailed_results, stats_payload)
    print(f"Results saved to: {output_path}")
    print(f"  {results_file.name}")
    print(f"  {stats_file.name}")

    create_rotation_analysis_figures(detailed_results, stats_payload, output_path)
    _write_conclusion(stats_payload, output_path)
    print(f"Figures and conclusion saved to: {output_path}")

    return stats_payload, detailed_results, output_path


def main(dims: int = 512, n_bits: int = 4, output_dir: str | Path = "results") -> None:
    x = _gaussian_vector(dims, FIXED_INPUT_SEED)
    codec = MinTurboQuant(dim=dims, n_bits=n_bits, seed=FIXED_ROTATION_SEED, show_stats=True)

    codes = codec.encode(x)
    x_hat = codec.decode(codes)

    x_norm = _normalize(x)
    x_hat_norm = _normalize(x_hat)

    cos_sim = cosine_similarity(x_norm, x_hat_norm)
    mse_val = mse(x_norm, x_hat_norm)

    output_path = Path(output_dir) / "turboquant_inspired" / "rotation_single_run_nearest"
    output_path.mkdir(parents=True, exist_ok=True)

    create_single_run_figure(
        x_original=x_norm,
        x_reconstructed=x_hat_norm,
        codes=codes,
        n_bits=n_bits,
        cos_sim=cos_sim,
        mse_val=mse_val,
        dims=dims,
        output_path=output_path / "01_rotation_analysis_single.png",
    )
    print(f"Single-run plot saved to: {output_path}")


if __name__ == "__main__":
    parser = create_experiment_parser("Rotation Analysis Experiment")
    parser.add_argument("--dims", type=positive_int, default=512, help="Vector dimension")
    parser.add_argument("--bits", type=positive_int, default=4, help="Quantization bits")
    parser.add_argument("--single", action="store_true", help="Run single experiment")
    parser.add_argument(
        "--n",
        type=positive_int,
        default=DEFAULT_EXPERIMENTS,
        help="Number of trials per isolated study",
    )

    args = parser.parse_args()

    if args.single:
        print("Running single experiment...")
        main(args.dims, args.bits, args.output_dir)
    else:
        print("Running experimental framework...")
        run_experimental(args.dims, args.bits, args.n, args.output_dir)
