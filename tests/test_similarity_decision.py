
"""
Unit Tests for Similarity Decision Service (Module 3 - Member 2)

Verifies:
1. Similarity scores meeting the threshold are marked Merged.
2. Scores below the threshold are marked New Group.
3. Boundary values are handled correctly.
4. Invalid scores and thresholds are rejected.
"""

import unittest

from app.services.similarity_decision import ComplaintSimilarityDecision


class TestComplaintSimilarityDecision(unittest.TestCase):

    def setUp(self):
        self.decision = ComplaintSimilarityDecision()

    # Successful merge decisions

    def test_high_similarity_returns_merged(self):
        result = self.decision.decide(0.80, 0.50)
        self.assertEqual(result, "Merged")

    def test_similarity_above_threshold_returns_merged(self):
        result = self.decision.decide(0.65, 0.50)
        self.assertEqual(result, "Merged")

    def test_similarity_equal_to_threshold_returns_merged(self):
        result = self.decision.decide(0.50, 0.50)
        self.assertEqual(result, "Merged")

    # New group decisions

    def test_similarity_below_threshold_returns_new_group(self):
        result = self.decision.decide(0.35, 0.50)
        self.assertEqual(result, "New Group")

    def test_low_similarity_returns_new_group(self):
        result = self.decision.decide(0.20, 0.50)
        self.assertEqual(result, "New Group")

    # Boundary values

    def test_zero_score_with_zero_threshold_returns_merged(self):
        result = self.decision.decide(0.0, 0.0)
        self.assertEqual(result, "Merged")

    def test_maximum_score_with_maximum_threshold_returns_merged(self):
        result = self.decision.decide(1.0, 1.0)
        self.assertEqual(result, "Merged")

    # Invalid data types

    def test_boolean_similarity_score_raises_type_error(self):
        with self.assertRaises(TypeError):
            self.decision.decide(True, 0.50)

    def test_boolean_threshold_raises_type_error(self):
        with self.assertRaises(TypeError):
            self.decision.decide(0.80, False)

    def test_string_similarity_score_raises_type_error(self):
        with self.assertRaises(TypeError):
            self.decision.decide("0.80", 0.50)

    def test_string_threshold_raises_type_error(self):
        with self.assertRaises(TypeError):
            self.decision.decide(0.80, "0.50")

    # Invalid score and threshold ranges

    def test_negative_similarity_score_raises_value_error(self):
        with self.assertRaises(ValueError):
            self.decision.decide(-0.10, 0.50)

    def test_similarity_score_above_one_raises_value_error(self):
        with self.assertRaises(ValueError):
            self.decision.decide(1.10, 0.50)

    def test_negative_threshold_raises_value_error(self):
        with self.assertRaises(ValueError):
            self.decision.decide(0.80, -0.10)

    def test_threshold_above_one_raises_value_error(self):
        with self.assertRaises(ValueError):
            self.decision.decide(0.80, 1.10)


if __name__ == "__main__":
    unittest.main()
