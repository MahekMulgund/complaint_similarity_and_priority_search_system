
"""
Unit Tests for Similarity Matching Service (Module 3 - Member 2)

Verifies:
1. Highest similarity score is selected.
2. Correct complaint ID is returned.
3. Similarity threshold decisions work correctly.
4. Invalid inputs are rejected.
5. Equal scores are handled consistently.
"""

import unittest

from app.services.similarity_matching import ComplaintSimilarityMatching


class TestComplaintSimilarityMatching(unittest.TestCase):

    def setUp(self):
        self.matcher = ComplaintSimilarityMatching()

    # Best matching complaint

    def test_highest_similarity_score_is_selected(self):
        scores = {
            101: 0.35,
            102: 0.82,
            103: 0.61
        }

        result = self.matcher.find_best_match(scores, 0.50)

        self.assertEqual(result["matched_complaint_id"], 102)

    def test_correct_similarity_score_is_returned(self):
        scores = {
            101: 0.35,
            102: 0.82,
            103: 0.61
        }

        result = self.matcher.find_best_match(scores, 0.50)

        self.assertEqual(result["similarity_score"], 0.82)

    def test_highest_score_returns_merged(self):
        scores = {
            101: 0.35,
            102: 0.82,
            103: 0.61
        }

        result = self.matcher.find_best_match(scores, 0.50)

        self.assertEqual(result["decision"], "Merged")

    def test_highest_score_below_threshold_returns_new_group(self):
        scores = {
            101: 0.25,
            102: 0.35,
            103: 0.40
        }

        result = self.matcher.find_best_match(scores, 0.50)

        self.assertEqual(result["decision"], "New Group")

    def test_score_equal_to_threshold_returns_merged(self):
        scores = {
            101: 0.30,
            102: 0.50,
            103: 0.40
        }

        result = self.matcher.find_best_match(scores, 0.50)

        self.assertEqual(result["decision"], "Merged")

    # Boundary and tie handling

    def test_single_complaint_score_is_selected(self):
        scores = {101: 0.75}

        result = self.matcher.find_best_match(scores, 0.50)

        self.assertEqual(result["matched_complaint_id"], 101)

    def test_equal_scores_select_first_complaint(self):
        scores = {
            101: 0.80,
            102: 0.80,
            103: 0.60
        }

        result = self.matcher.find_best_match(scores, 0.50)

        self.assertEqual(result["matched_complaint_id"], 101)

    # Invalid input containers

    def test_empty_dictionary_raises_value_error(self):
        with self.assertRaises(ValueError):
            self.matcher.find_best_match({}, 0.50)

    def test_list_input_raises_type_error(self):
        with self.assertRaises(TypeError):
            self.matcher.find_best_match([0.50, 0.80], 0.50)

    # Invalid complaint IDs

    def test_string_complaint_id_raises_type_error(self):
        with self.assertRaises(TypeError):
            self.matcher.find_best_match({"101": 0.80}, 0.50)

    def test_boolean_complaint_id_raises_type_error(self):
        with self.assertRaises(TypeError):
            self.matcher.find_best_match({True: 0.80}, 0.50)

    def test_zero_complaint_id_raises_value_error(self):
        with self.assertRaises(ValueError):
            self.matcher.find_best_match({0: 0.80}, 0.50)

    def test_negative_complaint_id_raises_value_error(self):
        with self.assertRaises(ValueError):
            self.matcher.find_best_match({-101: 0.80}, 0.50)

    # Invalid similarity scores and thresholds

    def test_invalid_similarity_score_raises_value_error(self):
        with self.assertRaises(ValueError):
            self.matcher.find_best_match({101: 1.20}, 0.50)

    def test_invalid_threshold_raises_value_error(self):
        with self.assertRaises(ValueError):
            self.matcher.find_best_match({101: 0.80}, 1.20)


if __name__ == "__main__":
    unittest.main()
