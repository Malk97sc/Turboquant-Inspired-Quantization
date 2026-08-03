import gzip
import hashlib
import json
from os import PathLike
from pathlib import Path

from .types import JSONObject


def file_sha256(path: str | PathLike[str], *, chunk_size: int = 1024 * 1024) -> str:
    """Return a streaming SHA-256 checksum for a reproducibility input file."""
    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")
    digest = hashlib.sha256()
    with Path(path).open("rb") as file:
        for chunk in iter(lambda: file.read(chunk_size), b""):
            digest.update(chunk)
    return digest.hexdigest()


def save_experiment_results(
    output_path: str | PathLike[str],
    results: object,
    stats: JSONObject | object,
    *,
    compress_detailed: bool = False,
) -> tuple[Path, Path]:
    """Persist detailed results and summary statistics as JSON.

    Creates the output directory if it does not exist and writes:
      - detailed_results.json or detailed_results.json.gz (all runs + stats)
      - statistics_summary.json (aggregated stats only)

    Returns a tuple of Path objects: (results_file, stats_file).
    """
    output_path = Path(output_path)
    output_path.mkdir(parents=True, exist_ok=True)

    detailed_filename = "detailed_results.json.gz" if compress_detailed else "detailed_results.json"
    results_file = output_path / detailed_filename
    payload = {
        "experiments": results,
        "statistics": stats,
    }

    if compress_detailed:
        with gzip.open(results_file, "wt", encoding="utf-8") as file:
            json.dump(payload, file, indent=2)
    else:
        with results_file.open("w", encoding="utf-8") as file:
            json.dump(payload, file, indent=2)

    stats_file = output_path / "statistics_summary.json"
    with stats_file.open("w", encoding="utf-8") as file:
        json.dump(stats, file, indent=2)

    return results_file, stats_file
