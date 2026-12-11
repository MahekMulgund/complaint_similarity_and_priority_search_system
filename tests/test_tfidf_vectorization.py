"""
Unit Tests for TF-IDF Vectorization Service (Module 3 - Member 2)
"""

import unittest

from app.services.tfidf_vectorization import ComplaintTfidfVectorizer


class TestComplaintTfidfVectorizer(unittest.TestCase):

    def setUp(self):
        self.tfidf = ComplaintTfidfVectorizer()

        self.complaints = [
            "water leak pipe",
            "electric power failure",
            "water supply problem"
        ]

    def test_fit_transform_creates_vectors(self):
        matrix = self.tfidf.fit_transform(self.complaints)

        self.assertEqual(matrix.shape[0], 3)
        self.assertGreater(matrix.shape[1], 0)
        self.assertTrue(self.tfidf.is_fitted)

    def test_feature_names_are_generated(self):
        self.tfidf.fit_transform(self.complaints)

        features = self.tfidf.get_feature_names()

        self.assertIn("water", features)
        self.assertIn("pipe", features)

    def test_transform_new_complaint(self):
        self.tfidf.fit_transform(self.complaints)

        new_matrix = self.tfidf.transform(
            ["water pipe damage"]
        )

        self.assertEqual(new_matrix.shape[0], 1)
        self.assertEqual(
            new_matrix.shape[1],
            self.tfidf.tfidf_matrix.shape[1]
        )

    def test_transform_before_fit_raises_error(self):
        with self.assertRaises(RuntimeError):
            self.tfidf.transform(["water leak"])

    def test_empty_list_raises_error(self):
        with self.assertRaises(ValueError):
            self.tfidf.fit_transform([])

    def test_invalid_input_type_raises_error(self):
        with self.assertRaises(TypeError):
            self.tfidf.fit_transform("water leak")

    def test_non_string_complaint_raises_error(self):
        with self.assertRaises(TypeError):
            self.tfidf.fit_transform(
                ["water leak", 123]
            )

    def test_all_empty_complaints_raise_error(self):
        with self.assertRaises(ValueError):
            self.tfidf.fit_transform(
                ["", "   ", "  "]
            )

    def test_unknown_words_produce_zero_vector(self):
        self.tfidf.fit_transform(self.complaints)

        new_matrix = self.tfidf.transform(
            ["xyzabc qwerty"]
        )

        self.assertEqual(new_matrix.nnz, 0)


if __name__ == "__main__":
    unittest.main()