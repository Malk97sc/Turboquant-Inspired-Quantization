import gzip
import json
from pathlib import Path


def save_experiment_results(output_path, results, stats, *, compress_detailed=False):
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
