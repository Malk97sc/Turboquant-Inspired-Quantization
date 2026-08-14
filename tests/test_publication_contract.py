from __future__ import annotations

import re
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).parents[1]


def test_public_scope_discloses_the_implemented_retrieval_boundary() -> None:
    readme = (REPOSITORY_ROOT / "README.md").read_text(encoding="utf-8")
    scope = (REPOSITORY_ROOT / "docs/research/scope.md").read_text(encoding="utf-8")
    phase08 = (REPOSITORY_ROOT / "docs/experiments/phase-08-retrieval.md").read_text(
        encoding="utf-8"
    )

    for text in (readme, scope, phase08):
        normalized_text = _normalize_whitespace(text)
        assert "stage-1-only" in normalized_text
        assert "QJL residual stage" in normalized_text
        assert "unbiased inner-product estimator" in normalized_text


def test_public_documentation_uses_norm_calibrated_name() -> None:
    readme = (REPOSITORY_ROOT / "README.md").read_text(encoding="utf-8")
    assert "Norm-Calibrated TurboQuant" in _normalize_whitespace(readme)

    public_documents = [REPOSITORY_ROOT / "README.md", *REPOSITORY_ROOT.glob("docs/**/*.md")]
    assert all("TurboQuant+" not in path.read_text(encoding="utf-8") for path in public_documents)


def _normalize_whitespace(text: str) -> str:
    return re.sub(r"\s+", " ", text)
