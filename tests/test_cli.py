from __future__ import annotations

from argparse import ArgumentTypeError
from pathlib import Path

import pytest

from common.cli import create_experiment_parser, positive_int


def test_positive_int_accepts_positive_values_and_rejects_boundaries() -> None:
    assert positive_int("7") == 7

    with pytest.raises(ArgumentTypeError, match="positive"):
        positive_int("0")
    with pytest.raises(ArgumentTypeError, match="positive"):
        positive_int("-1")


def test_experiment_parser_provides_consistent_output_directory() -> None:
    parser = create_experiment_parser("test experiment")

    assert parser.parse_args([]).output_dir == Path("results")
    assert parser.parse_args(["--output-dir", "artifacts"]).output_dir == Path("artifacts")
