import pytest

from app.services.embedding_service import (
    cosine_similarity,
    deserialize_embedding,
    serialize_embedding,
)


def test_cosine_similarity_of_identical_vectors_is_one():
    assert cosine_similarity([1.0, 2.0], [1.0, 2.0]) == pytest.approx(1.0)


def test_cosine_similarity_of_orthogonal_vectors_is_zero():
    assert cosine_similarity([1.0, 0.0], [0.0, 1.0]) == pytest.approx(0.0)


def test_cosine_similarity_handles_zero_and_mismatched_vectors():
    assert cosine_similarity([0.0, 0.0], [1.0, 2.0]) == 0.0
    assert cosine_similarity([1.0], [1.0, 2.0]) == 0.0


def test_embedding_serialization_round_trip():
    vector = [0.1, -0.25, 0.75]
    assert deserialize_embedding(serialize_embedding(vector)) == vector
