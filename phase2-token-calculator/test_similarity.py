"""Tests for similarity.py. Run them with: uv run pytest"""

import pytest

from similarity import cosine_similarity


def test_same_vector_gives_1():
    assert cosine_similarity([3, 4], [3, 4]) == pytest.approx(1)


def test_opposite_vector_gives_minus_1():
    assert cosine_similarity([3, 4], [-3, -4]) == pytest.approx(-1)


def test_perpendicular_vectors_give_0():
    assert cosine_similarity([1, 0], [0, 1]) == pytest.approx(0)


def test_length_does_not_matter():
    assert cosine_similarity([3, 4], [6, 8]) == pytest.approx(1)


def test_all_zeros_is_an_error():
    with pytest.raises(ValueError):
        cosine_similarity([0, 0], [1, 2])
