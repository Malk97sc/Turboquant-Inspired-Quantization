"""Evidence-driven scientific reporting utilities.

Every qualitative statement in a generated conclusion must be justified by
quantitative criteria. This module provides classification functions and
markdown generation that derive conclusions from measured statistics.

Classification thresholds are documented at the top of this file. No function
hardcodes a scientific interpretation; all statements are computed from data.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime

# ── Classification thresholds ──────────────────────────────────────────
# All thresholds are documented here. Change them to adjust sensitivity.

# Relative change magnitude (|new - ref| / |ref|)
NEGLIGIBLE_RELATIVE_CHANGE = 0.01  # below 1%  → negligible
SMALL_RELATIVE_CHANGE = 0.10  # below 10% → small
MODERATE_RELATIVE_CHANGE = 0.50  # below 50% → moderate
SUBSTANTIAL_RELATIVE_CHANGE = 2.0  # below 2x  → substantial
# above 2x → large

# Absolute difference tolerance for "indistinguishable" comparisons
INDISTINGUISHABLE_COSINE_TOLERANCE = 0.001
INDISTINGUISHABLE_MSE_RATIO = 0.05  # within 5% MSE → indistinguishable

# Confidence interval overlap for "overlap/separation"
OVERLAP_THRESHOLD = 0.50  # overlap fraction > this → overlapping
SEPARATION_THRESHOLD = 0.05  # overlap fraction < this → separated

# Utilization classification
LOW_UTILIZATION = 0.30
MODERATE_UTILIZATION = 0.70
HIGH_UTILIZATION = 0.95

# Monotonicity tolerance
MONOTONIC_TOLERANCE = 0.01  # allowed relative reversal for "monotonic"


# ── Structured classification types ────────────────────────────────────


@dataclass(frozen=True, slots=True)
class Magnitude:
    """Structured classification of a relative change."""

    label: str  # "negligible" | "small" | "moderate" | "substantial" | "large"
    factor: float  # the computed relative change factor
    direction: str  # "improvement" | "degradation" | "stable"

    def description(self) -> str:
        if self.direction == "stable":
            return "stable (no meaningful change)"
        return f"{self.label} {self.direction}"


@dataclass(frozen=True, slots=True)
class Comparison:
    """Structured comparison of two methods."""

    label: str  # "indistinguishable" | "similar" | "different"
    metric: str
    value_a: float
    value_b: float
    relative_difference: float


@dataclass(frozen=True, slots=True)
class Overlap:
    """CI overlap classification."""

    label: str  # "overlap" | "partial_separation" | "separation"
    overlap_fraction: float


@dataclass(frozen=True, slots=True)
class Trend:
    """Trend classification for a series of values."""

    label: str  # "monotonic_increasing" | "monotonic_decreasing" | "non_monotonic"
    values: tuple[float, ...]


@dataclass(frozen=True, slots=True)
class Band:
    """Classification of a utilization or efficiency metric."""

    label: str  # "low" | "moderate" | "high" | "near_maximal"
    value: float


# ── Classification functions ───────────────────────────────────────────


def classify_relative_change(
    reference: float,
    new: float,
    *,
    higher_is_better: bool = False,
) -> Magnitude:
    """Classify the relative change from reference to new.

    Args:
        reference: baseline value
        new: comparison value
        higher_is_better: if True, higher new means improvement
    """
    if abs(reference) < 1e-15:
        direction = "stable"
        factor = 1.0
    else:
        factor = (new - reference) / abs(reference)
        if abs(factor) < NEGLIGIBLE_RELATIVE_CHANGE:
            direction = "stable"
        elif factor > 0:
            direction = "improvement" if higher_is_better else "degradation"
        else:
            direction = "degradation" if higher_is_better else "improvement"

    abs_factor = abs(factor)
    if abs_factor < NEGLIGIBLE_RELATIVE_CHANGE:
        label = "negligible"
    elif abs_factor < SMALL_RELATIVE_CHANGE:
        label = "small"
    elif abs_factor < MODERATE_RELATIVE_CHANGE:
        label = "moderate"
    elif abs_factor < SUBSTANTIAL_RELATIVE_CHANGE:
        label = "substantial"
    else:
        label = "large"

    return Magnitude(label=label, factor=float(factor), direction=direction)


def classify_mse_reduction(
    baseline_mse: float,
    method_mse: float,
) -> Magnitude:
    """Classify MSE reduction: lower is better. Returns factor as baseline/method."""
    if method_mse < 1e-15 and baseline_mse < 1e-15:
        return Magnitude(label="negligible", factor=1.0, direction="stable")
    if method_mse < 1e-15:
        return Magnitude(label="large", factor=float("inf"), direction="improvement")
    factor = baseline_mse / method_mse
    return classify_relative_change(1.0, factor, higher_is_better=True)


def classify_comparison(
    value_a: float,
    value_b: float,
    *,
    metric: str,
    tolerance: float | None = None,
) -> Comparison:
    """Classify whether two values are indistinguishable, similar, or different."""
    if tolerance is None:
        if metric in ("cosine_similarity", "cosine_sim"):
            tolerance = INDISTINGUISHABLE_COSINE_TOLERANCE
        elif metric in ("mse", "normalized_mse"):
            tolerance = INDISTINGUISHABLE_MSE_RATIO
        else:
            tolerance = 0.01

    if abs(value_a) < 1e-15 and abs(value_b) < 1e-15:
        rel_diff = 0.0
    elif abs(value_a) < 1e-15:
        rel_diff = float("inf")
    else:
        rel_diff = abs(value_a - value_b) / abs(value_a)

    if rel_diff < tolerance:
        label = "indistinguishable"
    elif rel_diff < 0.05:
        label = "similar"
    else:
        label = "different"

    return Comparison(
        label=label,
        metric=metric,
        value_a=value_a,
        value_b=value_b,
        relative_difference=rel_diff,
    )


def classify_ci_overlap(
    ci_low_a: float,
    ci_high_a: float,
    ci_low_b: float,
    ci_high_b: float,
) -> Overlap:
    """Classify confidence interval overlap."""
    overlap_start = max(ci_low_a, ci_low_b)
    overlap_end = min(ci_high_a, ci_high_b)
    overlap_width = max(0.0, overlap_end - overlap_start)
    range_a = ci_high_a - ci_low_a
    range_b = ci_high_b - ci_low_b
    max_range = max(range_a, range_b)
    if max_range < 1e-15:
        overlap_fraction = 1.0 if abs(ci_low_a - ci_low_b) < 1e-15 else 0.0
    else:
        overlap_fraction = overlap_width / max_range

    if overlap_fraction < SEPARATION_THRESHOLD:
        label = "separation"
    elif overlap_fraction > OVERLAP_THRESHOLD:
        label = "overlap"
    else:
        label = "partial_separation"

    return Overlap(label=label, overlap_fraction=overlap_fraction)


def classify_monotonicity(
    values: Sequence[float],
    *,
    tolerance: float = MONOTONIC_TOLERANCE,
) -> Trend:
    """Classify whether a sequence is monotonic."""
    vals = tuple(values)
    if len(vals) < 2:
        return Trend(label="non_monotonic", values=vals)

    increasing = True
    decreasing = True
    for i in range(len(vals) - 1):
        if vals[i + 1] > vals[i] * (1 + tolerance):
            decreasing = False
        if vals[i + 1] < vals[i] * (1 - tolerance):
            increasing = False

    if increasing and not decreasing:
        label = "monotonic_increasing"
    elif decreasing and not increasing:
        label = "monotonic_decreasing"
    elif increasing and decreasing:
        label = "stable"  # all within tolerance
    else:
        label = "non_monotonic"

    return Trend(label=label, values=vals)


def classify_utilization(value: float) -> Band:
    """Classify a utilization ratio (0-1)."""
    if value < LOW_UTILIZATION:
        return Band(label="low", value=value)
    if value < MODERATE_UTILIZATION:
        return Band(label="moderate", value=value)
    if value < HIGH_UTILIZATION:
        return Band(label="high", value=value)
    return Band(label="near_maximal", value=value)


def classify_entropy_efficiency(entropy: float, max_entropy: float) -> Band:
    """Classify how close entropy is to maximum."""
    if max_entropy < 1e-15:
        return Band(label="low", value=0.0)
    ratio = entropy / max_entropy
    return classify_utilization(ratio)


# ── Markdown generation helpers ────────────────────────────────────────


def magnitude_phrase(classification: Magnitude, *, context: str = "") -> str:
    """Convert a Magnitude classification to a natural-language phrase."""
    if classification.direction == "stable":
        return f"{context} remained stable" if context else "remained stable"

    factor = classification.factor
    if classification.direction == "improvement":
        if classification.label == "negligible":
            return (
                f"{context} showed negligible improvement ({factor:.3f}x)"
                if context
                else f"negligible improvement ({factor:.3f}x)"
            )
        if classification.label == "small":
            return (
                f"{context} showed small improvement ({factor:.2f}x)"
                if context
                else f"small improvement ({factor:.2f}x)"
            )
        if classification.label == "moderate":
            return (
                f"{context} showed moderate improvement ({factor:.2f}x)"
                if context
                else f"moderate improvement ({factor:.2f}x)"
            )
        if classification.label == "substantial":
            return (
                f"{context} showed substantial improvement ({factor:.1f}x)"
                if context
                else f"substantial improvement ({factor:.1f}x)"
            )
        return (
            f"{context} showed large improvement ({factor:.1f}x)"
            if context
            else f"large improvement ({factor:.1f}x)"
        )
    else:
        if classification.label == "negligible":
            return (
                f"{context} showed negligible degradation ({factor:.3f}x)"
                if context
                else f"negligible degradation ({factor:.3f}x)"
            )
        if classification.label == "small":
            return (
                f"{context} showed small degradation ({factor:.2f}x)"
                if context
                else f"small degradation ({factor:.2f}x)"
            )
        if classification.label == "moderate":
            return (
                f"{context} showed moderate degradation ({factor:.2f}x)"
                if context
                else f"moderate degradation ({factor:.2f}x)"
            )
        if classification.label == "substantial":
            return (
                f"{context} showed substantial degradation ({factor:.1f}x)"
                if context
                else f"substantial degradation ({factor:.1f}x)"
            )
        return (
            f"{context} showed large degradation ({factor:.1f}x)"
            if context
            else f"large degradation ({factor:.1f}x)"
        )


def comparison_phrase(classification: Comparison) -> str:
    """Convert a Comparison to a natural-language phrase."""
    if classification.label == "indistinguishable":
        return (
            f"{classification.metric} values are indistinguishable "
            f"(difference: {classification.relative_difference:.4f})"
        )
    if classification.label == "similar":
        return (
            f"{classification.metric} values are similar "
            f"(difference: {classification.relative_difference:.4f})"
        )
    return (
        f"{classification.metric} values differ measurably "
        f"(relative difference: {classification.relative_difference:.3f})"
    )


def overlap_phrase(classification: Overlap, *, label_a: str = "A", label_b: str = "B") -> str:
    """Convert an Overlap classification to a natural-language phrase."""
    if classification.label == "overlap":
        return (
            f"confidence intervals for {label_a} and {label_b} overlap "
            f"(fraction: {classification.overlap_fraction:.2f})"
        )
    if classification.label == "separation":
        return (
            f"confidence intervals for {label_a} and {label_b} are separated "
            f"(overlap fraction: {classification.overlap_fraction:.3f})"
        )
    return (
        f"confidence intervals for {label_a} and {label_b} partially overlap "
        f"(fraction: {classification.overlap_fraction:.2f})"
    )


def trend_phrase(classification: Trend, *, context: str = "") -> str:
    """Convert a Trend to a natural-language phrase."""
    if classification.label == "monotonic_increasing":
        base = f"{context} increases monotonically" if context else "values increase monotonically"
        return base
    if classification.label == "monotonic_decreasing":
        base = f"{context} decreases monotonically" if context else "values decrease monotonically"
        return base
    if classification.label == "stable":
        base = (
            f"{context} remains stable across conditions"
            if context
            else "values remain stable across conditions"
        )
        return base
    base = f"{context} does not follow a monotonic trend" if context else "no monotonic trend"
    return base


def band_phrase(classification: Band, *, context: str = "") -> str:
    """Convert a Band to a natural-language phrase."""
    if classification.label == "low":
        adj = "low"
    elif classification.label == "moderate":
        adj = "moderate"
    elif classification.label == "high":
        adj = "high"
    else:
        adj = "near-maximal"
    if context:
        return f"{context} is {adj} ({classification.value:.3f})"
    return f"value is {adj} ({classification.value:.3f})"


# ── Common markdown snippets ───────────────────────────────────────────


def report_header(title: str, config: dict[str, str]) -> list[str]:
    """Generate a standard experiment report header."""
    lines = [f"# {title}", ""]
    for key, value in config.items():
        lines.append(f"- **{key}:** {value}")
    lines.append("")
    return lines


def report_footer(experiment_command: str) -> list[str]:
    """Generate a standard report footer with reproduction command."""
    return [
        "",
        (f"*Generated on {datetime.now().isoformat()}. Reproducible via `{experiment_command}`.*"),
        "",
    ]


def evidence_table(
    headers: list[str],
    rows: list[list[str]],
    *,
    alignments: list[str] | None = None,
) -> list[str]:
    """Generate a markdown table from headers and rows."""
    if not headers:
        return []
    if alignments is None:
        alignments = ["---"] * len(headers)
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(alignments) + " |",
    ]
    for row in rows:
        lines.append("| " + " | ".join(str(cell) for cell in row) + " |")
    lines.append("")
    return lines


def evidence_finding(
    index: int,
    statement: str,
    *,
    evidence: str | None = None,
) -> str:
    """Format a single evidence-backed finding."""
    if evidence:
        return f"{index}. {statement} ({evidence})"
    return f"{index}. {statement}"
