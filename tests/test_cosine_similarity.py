
"""
Unit Tests for Cosine Similarity Service (Module 3 - Member 2)

Verifies:
1. Pairwise similarity matrix generation.
2. Identical complaint similarity.
3. Orthogonal complaint similarity.
4. Comparison of two individual complaints.
5. Input validation and error handling.
"""

import unittest
from scipy.sparse import csr_matrix

from app.services.cosine_similarity import ComplaintCosineSimilarity


class TestComplaintCosineSimilarity(unittest.TestCase):

    def setUp(self):
        self.similarity_service = ComplaintCosineSimilarity()

        self.vectors = csr_matrix([
            [1.0, 0.0, 0.0],
            [1.0, 0.0, 0.0],
            [0.0, 1.0, 0.0]
        ])

    def test_calculate_similarity_matrix_shape(self):
        result = self.similarity_service.calculate_similarity(
            self.vectors
        )

        self.assertEqual(result.shape, (3, 3))

    def test_identical_vectors_similarity_is_one(self):
        result = self.similarity_service.calculate_similarity(
            self.vectors
        )

        self.assertAlmostEqual(result[0][1], 1.0)

    def test_orthogonal_vectors_similarity_is_zero(self):
        result = self.similarity_service.calculate_similarity(
            self.vectors
        )

        self.assertAlmostEqual(result[0][2], 0.0)

    def test_diagonal_similarity_is_one(self):
        result = self.similarity_service.calculate_similarity(
            self.vectors
        )

        for index in range(3):
            self.assertAlmostEqual(result[index][index], 1.0)

    def test_compare_two_complaints_returns_float(self):
        first = self.vectors[0]
        second = self.vectors[1]

        result = self.similarity_service.compare_two_complaints(
            first, second
        )

        self.assertIsInstance(result, float)
        self.assertAlmostEqual(result, 1.0)

    def test_none_vectors_raise_value_error(self):
        with self.assertRaises(ValueError):
            self.similarity_service.calculate_similarity(None)

    def test_list_input_raises_type_error(self):
        with self.assertRaises(TypeError):
            self.similarity_service.calculate_similarity(
                [[1.0, 0.0]]
            )

    def test_one_dimensional_input_raises_value_error(self):
        invalid_vectors = csr_matrix([[1.0, 0.0]]).toarray()[0]

        with self.assertRaises(ValueError):
            self.similarity_service.calculate_similarity(
                invalid_vectors
            )

    def test_zero_rows_raise_value_error(self):
        invalid_vectors = csr_matrix((0, 3))

        with self.assertRaises(ValueError):
            self.similarity_service.calculate_similarity(
                invalid_vectors
            )

    def test_zero_features_raise_value_error(self):
        invalid_vectors = csr_matrix((2, 0))

        with self.assertRaises(ValueError):
            self.similarity_service.calculate_similarity(
                invalid_vectors
            )

    def test_multiple_rows_rejected_for_single_comparison(self):
        with self.assertRaises(ValueError):
            self.similarity_service.compare_two_complaints(
                self.vectors, self.vectors[0]
            )

    def test_mismatched_feature_dimensions_raise_value_error(self):
        first = csr_matrix([[1.0, 0.0, 0.0]])
        second = csr_matrix([[1.0, 0.0]])

        with self.assertRaises(ValueError):
            self.similarity_service.compare_two_complaints(
                first, second
            )


if __name__ == "__main__":
    unittest.main()
