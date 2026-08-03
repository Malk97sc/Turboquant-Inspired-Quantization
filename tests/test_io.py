from __future__ import annotations

import gzip
import json
from pathlib import Path

import pytest

from common.io import file_sha256, save_experiment_results


def test_save_experiment_results_can_compress_detailed_payload(tmp_path: Path) -> None:
    results = {"method": [{"score": 0.75}]}
    stats = {"mean_score": 0.75}

    results_file, stats_file = save_experiment_results(
        tmp_path,
        results,
        stats,
        compress_detailed=True,
    )

    assert results_file.name == "detailed_results.json.gz"
    with gzip.open(results_file, "rt", encoding="utf-8") as file:
        detailed_payload = json.load(file)

    assert detailed_payload == {"experiments": results, "statistics": stats}
    assert json.loads(stats_file.read_text(encoding="utf-8")) == stats


def test_save_experiment_results_writes_plain_json(tmp_path: Path) -> None:
    results_file, stats_file = save_experiment_results(tmp_path, [1, 2], {"count": 2})

    assert results_file.name == "detailed_results.json"
    assert json.loads(results_file.read_text(encoding="utf-8")) == {
        "experiments": [1, 2],
        "statistics": {"count": 2},
    }
    assert stats_file.is_file()


def test_file_sha256_streams_reproducibility_checksum(tmp_path: Path) -> None:
    source = tmp_path / "dataset.bin"
    source.write_bytes(b"turboquant")

    assert file_sha256(source, chunk_size=3) == (
        "d0eaac23732d43deccf9b98f8f04f4efcc55dc97d25cf0fe7e7ad062c51023d1"
    )
    with pytest.raises(ValueError, match="positive"):
        file_sha256(source, chunk_size=0)
