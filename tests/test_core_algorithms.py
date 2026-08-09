from __future__ import annotations

import math
from itertools import pairwise

import pytest
import torch

from common.distances import inner_product_scores, top_k_inner_product
from common.rotation import RandomRotation
from common.utils import normalize_vectors
from turboquant_minimal import MinTurboQuant, MinTurboQuantIndex, UniformQuantizer
from turboquant_paper.beta_distribution import coordinate_pdf
from turboquant_paper.calibration import fit_norm_correction_scale
from turboquant_paper.codec import TurboQuantCodec, TurboQuantPlusCodec
from turboquant_paper.lloyd_max import LloydMaxQuantizer


def test_random_rotation_is_orthogonal_and_invertible() -> None:
    rotation = RandomRotation(dim=16, seed=7)
    vectors = torch.randn(5, 16)

    identity = torch.eye(16)
    torch.testing.assert_close(rotation.matrix.T @ rotation.matrix, identity, atol=1e-5, rtol=1e-5)
    torch.testing.assert_close(
        rotation.inverse(rotation.apply(vectors)), vectors, atol=1e-5, rtol=1e-5
    )


def test_random_rotation_is_reproducible_and_validates_shape() -> None:
    torch.testing.assert_close(RandomRotation(8, 5).matrix, RandomRotation(8, 5).matrix)
    assert not torch.equal(RandomRotation(8, 5).matrix, RandomRotation(8, 6).matrix)

    with pytest.raises(ValueError, match="final dimension"):
        RandomRotation(8).apply(torch.ones(7))
    with pytest.raises(TypeError, match="floating-point"):
        RandomRotation(8).apply(torch.ones(8, dtype=torch.int64))
    with pytest.raises(ValueError, match="positive"):
        RandomRotation(0)

    assert not torch.equal(RandomRotation(8).matrix, RandomRotation(8).matrix)


def test_uniform_quantizer_roundtrip_and_boundaries() -> None:
    quantizer = UniformQuantizer(bits=2, min_val=-1.0, max_val=1.0)
    levels = quantizer.reconstruction_levels()
    boundaries = quantizer.decision_boundaries()

    torch.testing.assert_close(quantizer.decode(quantizer.encode(levels)), levels)
    torch.testing.assert_close(
        boundaries,
        torch.tensor([-1.0, -2.0 / 3.0, 0.0, 2.0 / 3.0, 1.0]),
    )
    assert quantizer.encode(torch.tensor([-2.0, 2.0])).tolist() == [0, 3]
    assert quantizer.encode(torch.tensor([-0.5, 0.5])).tolist() == [1, 2]


def test_uniform_quantizer_round_trips_all_eight_bit_codes() -> None:
    quantizer = UniformQuantizer(bits=8, min_val=-1.0, max_val=1.0)
    codes = torch.arange(256, dtype=torch.int64).to(torch.uint8)

    reconstructed = quantizer.decode(codes)

    assert reconstructed.shape == (256,)
    assert reconstructed[0].item() == pytest.approx(-1.0)
    assert reconstructed[-1].item() == pytest.approx(1.0)


@pytest.mark.parametrize(
    ("bits", "minimum", "maximum"),
    [(0, -1.0, 1.0), (9, -1.0, 1.0), (4, 1.0, 1.0), (4, math.nan, 1.0)],
)
def test_uniform_quantizer_rejects_invalid_configuration(
    bits: int, minimum: float, maximum: float
) -> None:
    with pytest.raises(ValueError):
        UniformQuantizer(bits=bits, min_val=minimum, max_val=maximum)


def test_uniform_quantizer_rejects_invalid_values_and_codes() -> None:
    quantizer = UniformQuantizer(bits=2, min_val=-1.0, max_val=1.0)

    with pytest.raises(ValueError, match="finite"):
        quantizer.encode(torch.tensor([math.nan]))
    with pytest.raises(TypeError, match="integer dtype"):
        quantizer.decode(torch.tensor([1.5]))
    with pytest.raises(ValueError, match="outside"):
        quantizer.decode(torch.tensor([4]))


def test_minimal_codec_supports_batches_and_zero_vectors() -> None:
    codec = MinTurboQuant(dim=8, n_bits=4, seed=42)
    vectors = torch.stack((torch.zeros(8), torch.arange(8, dtype=torch.float32)))

    reconstruction = codec.decode(codec.encode(vectors))

    assert reconstruction.shape == vectors.shape
    assert torch.isfinite(reconstruction).all()


def test_minimal_index_matches_decoded_brute_force_search() -> None:
    generator = torch.Generator().manual_seed(3)
    database = torch.randn(12, 8, generator=generator)
    queries = torch.randn(3, 8, generator=generator)
    index = MinTurboQuantIndex(MinTurboQuant(dim=8, n_bits=4, seed=9))
    index.add(database)

    scores, labels = index.search(queries, k=4)
    expected = normalize_vectors(queries) @ index.reconstruct().T
    expected_scores, expected_labels = torch.topk(expected, k=4, dim=-1)

    torch.testing.assert_close(scores, expected_scores)
    torch.testing.assert_close(labels, expected_labels)


def test_minimal_index_validates_lifecycle_and_database_shape() -> None:
    index = MinTurboQuantIndex(MinTurboQuant(dim=8, n_bits=4, seed=9))

    with pytest.raises(RuntimeError, match="add vectors"):
        index.search(torch.ones(8), k=1)
    with pytest.raises(ValueError, match="shape"):
        index.add(torch.empty(0, 8))


def test_lloyd_max_converges_with_non_increasing_distortion() -> None:
    generator = torch.Generator().manual_seed(11)
    samples = torch.randn(20_000, generator=generator)
    quantizer = LloydMaxQuantizer(bits=3, min_val=-4.0, max_val=4.0)

    state = quantizer.fit_from_samples(samples, max_iter=50, tol=1e-6)

    assert state.iterations <= 50
    assert all(current <= previous + 1e-7 for previous, current in pairwise(state.distortions))
    uniform = UniformQuantizer(bits=3, min_val=-4.0, max_val=4.0)
    learned_mse = torch.mean((samples - quantizer.decode(quantizer.encode(samples))) ** 2)
    uniform_mse = torch.mean((samples - uniform.decode(uniform.encode(samples))) ** 2)
    assert learned_mse < uniform_mse


def test_coordinate_pdf_is_symmetric_and_nearly_normalized() -> None:
    grid = torch.linspace(-1.0, 1.0, 20_001)
    density = coordinate_pdf(grid, dims=16)

    torch.testing.assert_close(density, density.flip(0), atol=1e-6, rtol=1e-6)
    assert torch.trapezoid(density, grid).item() == pytest.approx(1.0, abs=2e-4)

    assert torch.equal(coordinate_pdf(torch.tensor([-2.0, 2.0]), dims=16), torch.zeros(2))
    with pytest.raises(ValueError, match="at least 2"):
        coordinate_pdf(torch.tensor([0.0]), dims=1)


def test_norm_correction_handles_degenerate_reconstruction() -> None:
    originals = torch.ones(2, 4)
    reconstructions = torch.zeros(2, 4)

    assert fit_norm_correction_scale(originals, reconstructions) == 1.0
    assert fit_norm_correction_scale(originals * 2.0, originals) == pytest.approx(2.0)

    with pytest.raises(ValueError, match="same shape"):
        fit_norm_correction_scale(originals, torch.zeros(3, 4))
    with pytest.raises(ValueError, match="must not be empty"):
        fit_norm_correction_scale(torch.empty(0), torch.empty(0))


def test_lloyd_max_rejects_invalid_fit_inputs() -> None:
    quantizer = LloydMaxQuantizer(bits=2, min_val=-1.0, max_val=1.0)

    with pytest.raises(ValueError, match="must not be empty"):
        quantizer.fit_from_samples(torch.empty(0))
    with pytest.raises(ValueError, match="match"):
        quantizer.fit_from_samples(torch.ones(3), sample_weights=torch.ones(2))
    with pytest.raises(ValueError, match="non-negative"):
        quantizer.fit_from_samples(torch.ones(3), sample_weights=torch.tensor([1.0, -1.0, 1.0]))
    with pytest.raises(ValueError, match="max_iter"):
        quantizer.fit_from_samples(torch.ones(3), max_iter=0)
    with pytest.raises(ValueError, match="non-negative"):
        quantizer.fit_from_samples(torch.ones(3), tol=-1.0)


def test_asymmetric_inner_products_match_explicit_reconstruction() -> None:
    query = torch.tensor([[1.0, 2.0], [-1.0, 1.0]])
    codes = torch.tensor([[0, 1], [1, 0]], dtype=torch.uint8)
    levels = torch.tensor([-1.0, 1.0])
    rotation = torch.eye(2)
    reconstructed = levels[codes.to(torch.long)]

    scores = inner_product_scores(query, codes, levels, rotation)
    top_scores, labels = top_k_inner_product(query, codes, levels, rotation, k=1)

    torch.testing.assert_close(scores, query @ reconstructed.T)
    torch.testing.assert_close(top_scores, torch.max(scores, dim=1, keepdim=True).values)
    assert labels.shape == (2, 1)

    with pytest.raises(ValueError, match="between 1"):
        top_k_inner_product(query, codes, levels, rotation, k=3)
    with pytest.raises(TypeError, match="integer"):
        inner_product_scores(query, codes.float(), levels, rotation)


def test_paper_codec_factories_preserve_shapes_and_plus_scale() -> None:
    vectors = normalize_vectors(torch.randn(3, 8))
    uniform = TurboQuantCodec.uniform(dim=8, bits=3, rotation_seed=4)
    gaussian = TurboQuantCodec.lloyd_max(dim=8, bits=3, rotation_seed=4)
    plus = TurboQuantPlusCodec(dim=8, bits=3, rotation_seed=4, norm_scale=1.25)

    assert uniform.reconstruct(vectors).reconstructed.shape == vectors.shape
    assert gaussian.reconstruct(vectors).reconstructed.shape == vectors.shape
    base = plus.decode(plus.encode(vectors), norm_scale=1.0)
    scaled = plus.decode(plus.encode(vectors))
    torch.testing.assert_close(scaled, base * 1.25)
