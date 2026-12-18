import pytest

from app.rag.search import top_k


def test_top_k_returns_the_closest_chunk_first():
    chunk_vectors = [[1, 0], [0, 1], [1, 1]]

    results = top_k([1, 0.1], chunk_vectors, k=2)

    assert [index for index, _ in results] == [0, 2]


def test_k_larger_than_number_of_chunks_returns_all():
    results = top_k([1, 0], [[1, 0], [0, 1]], k=5)

    assert len(results) == 2


def test_scores_range_from_minus_one_to_one():
    results = top_k([3, 4], [[3, 4], [-3, -4]], k=2)

    assert results[0][1] == pytest.approx(1.0)
    assert results[1][1] == pytest.approx(-1.0)