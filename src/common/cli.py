from __future__ import annotations

import argparse
from pathlib import Path


def positive_int(value: str) -> int:
    """Parse a strictly positive integer for an argparse option."""
    parsed = int(value)
    if parsed <= 0:
        raise argparse.ArgumentTypeError("value must be a positive integer")
    return parsed


def create_experiment_parser(description: str) -> argparse.ArgumentParser:
    """Create the common parser used by repository experiment runners."""
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--output-dir", type=Path, default=Path("results"))
    return parser
