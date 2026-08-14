from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any

REQUIRED_FIGURES = {
    "figure_01_recall.png",
    "figure_02_search_latency.png",
    "figure_03_memory_footprint.png",
    "figure_04_quality_storage_tradeoff.png",
}
REQUIRED_METHODS = {"fp32", "pq", "opq", "turboquant"}


def validate_phase08_results(output_path: Path) -> None:
    """Validate the generated Phase 8 result set before publication."""
    summary_path = output_path / "statistics_summary.json"
    detailed_path = output_path / "detailed_results.json"
    raw_csv_path = output_path / "raw_results.csv"
    conclusion_path = output_path / "conclusion.md"
    missing = [
        str(path)
        for path in (summary_path, detailed_path, raw_csv_path, conclusion_path)
        if not path.is_file()
    ]
    figures_path = output_path / "figures"
    missing.extend(
        str(figures_path / name) for name in REQUIRED_FIGURES if not (figures_path / name).is_file()
    )
    if missing:
        raise FileNotFoundError(f"incomplete Phase 8 artifact: {', '.join(sorted(missing))}")

    summary = _load_json(summary_path)
    detailed = _load_json(detailed_path)
    if detailed.get("statistics") != summary:
        raise ValueError("detailed and summary statistics differ")
    experiments = _as_list_of_dicts(detailed.get("experiments"), "experiments")
    summaries = _as_list_of_dicts(summary.get("results"), "results")
    seeds = _as_list(summary.get("seeds"), "seeds")
    turboquant_bits = _as_list(summary.get("turboquant_bits"), "turboquant_bits")
    expected_runs = 1 + len(seeds) * len(turboquant_bits) * 3
    if len(experiments) != expected_runs:
        raise ValueError(f"expected {expected_runs} raw runs, found {len(experiments)}")
    methods = {str(run.get("method")) for run in experiments}
    if methods != REQUIRED_METHODS:
        raise ValueError(f"unexpected methods: {sorted(methods)}")

    protocol = _as_dict(summary.get("pq_training_protocol"), "pq_training_protocol")
    if not protocol.get("meets_requirement"):
        raise ValueError("PQ/OPQ training protocol does not meet its stated requirement")
    training_size = int(summary.get("training_size", 0))
    training_requirement = int(protocol.get("largest_required_training_size", 0))
    if training_size < training_requirement:
        raise ValueError("training size is smaller than the recorded requirement")

    raw_rows = _read_csv(raw_csv_path)
    if len(raw_rows) != len(experiments):
        raise ValueError("raw CSV and detailed run counts differ")
    if {_raw_key(row) for row in raw_rows} != {_experiment_key(run) for run in experiments}:
        raise ValueError("raw CSV and detailed runs have different identities")

    expected_summary_count = len(seeds)
    for result in summaries:
        method = str(result.get("method"))
        recalls = _as_dict(result.get("recall_at"), "recall_at")
        recall_at_ten = _as_dict(recalls.get("10"), "recall@10")
        count = int(recall_at_ten["count"])
        if count != (1 if method == "fp32" else expected_summary_count):
            raise ValueError(f"unexpected summary count for {method}: {count}")

    conclusion = conclusion_path.read_text(encoding="utf-8")
    for required_text in ("stage-1-only", "QJL", "unbiased", "M * 2^max"):
        if required_text not in conclusion:
            raise ValueError(f"conclusion lacks required disclosure: {required_text}")


def _load_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    return _as_dict(value, str(path))


def _as_dict(value: object, label: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError(f"{label} must be an object")
    return value


def _as_list(value: object, label: str) -> list[Any]:
    if not isinstance(value, list):
        raise ValueError(f"{label} must be a list")
    return value


def _as_list_of_dicts(value: object, label: str) -> list[dict[str, Any]]:
    items = _as_list(value, label)
    if not all(isinstance(item, dict) for item in items):
        raise ValueError(f"{label} must be a list of objects")
    return items


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def _experiment_key(run: dict[str, Any]) -> tuple[str, int, int, int]:
    return (
        str(run["method"]),
        int(run["dimension"]),
        int(run["seed"]),
        int(run["bits_per_vector"]),
    )


def _raw_key(row: dict[str, str]) -> tuple[str, int, int, int]:
    return (
        row["method"],
        int(row["dimension"]),
        int(row["seed"]),
        int(row["bits_per_vector"]),
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate a generated Phase 8 result artifact")
    parser.add_argument("output_path", type=Path)
    arguments = parser.parse_args()
    validate_phase08_results(arguments.output_path)
    print(f"Validated {arguments.output_path}")


if __name__ == "__main__":
    main()
