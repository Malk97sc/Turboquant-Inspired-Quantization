import json
from pathlib import Path


def save_experiment_results(output_path, results, stats):
    """Persist detailed results and summary statistics as JSON.

    Creates the output directory if it does not exist and writes:
      - detailed_results.json  (all individual runs + stats)
      - statistics_summary.json (aggregated stats only)

    Returns a tuple of Path objects: (results_file, stats_file).
    """
    output_path = Path(output_path)
    output_path.mkdir(parents=True, exist_ok=True)

    results_file = output_path / 'detailed_results.json'
    with open(results_file, 'w') as f:
        json.dump({
            'experiments': results,
            'statistics': stats,
        }, f, indent=2)

    stats_file = output_path / 'statistics_summary.json'
    with open(stats_file, 'w') as f:
        json.dump(stats, f, indent=2)

    return results_file, stats_file
