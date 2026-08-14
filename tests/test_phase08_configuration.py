from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from typing import Any

import pytest

pytest.importorskip("faiss")

EXPERIMENT_PATH = Path(__file__).parents[1] / "experiments" / "10_faiss_evaluation.py"
SPEC = importlib.util.spec_from_file_location("phase08_faiss_evaluation", EXPERIMENT_PATH)
assert SPEC is not None
assert SPEC.loader is not None
PHASE08: Any = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = PHASE08
SPEC.loader.exec_module(PHASE08)


def test_real_sift_mode_fails_before_any_synthetic_substitution(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def missing_sift() -> tuple[Path, Path]:
        raise FileNotFoundError("SIFT1M data is missing; run fetch_sift1m.py")

    monkeypatch.setattr(PHASE08, "sift1m_paths", missing_sift)

    with pytest.raises(FileNotFoundError, match="fetch_sift1m.py"):
        PHASE08.run_experiment()


def test_synthetic_mode_rejects_real_dataset_paths() -> None:
    with pytest.raises(ValueError, match="synthetic runs cannot use real dataset paths"):
        PHASE08.run_experiment(dataset="synthetic", database_path=Path("data/sift/sift_base.fvecs"))
