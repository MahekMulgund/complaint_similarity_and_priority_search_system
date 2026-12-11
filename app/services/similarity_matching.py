
"""
Similarity Matching Service (Module 3 - Member 2)

Identifies the most similar existing complaint
using cosine similarity scores.
"""

from app.services.similarity_decision import ComplaintSimilarityDecision


class ComplaintSimilarityMatching:
    """
    Finds the best matching complaint and determines
    whether it qualifies for merging.
    """

    def __init__(self):
        self.decision_service = ComplaintSimilarityDecision()

    @staticmethod
    def _validate_scores(similarity_scores):
        """Validates the similarity score dictionary."""

        if not isinstance(similarity_scores, dict):
            raise TypeError(
                "similarity_scores must be a dictionary."
            )

        if not similarity_scores:
            raise ValueError(
                "At least one similarity score is required."
            )

        for complaint_id, score in similarity_scores.items():

            if isinstance(complaint_id, bool) or not isinstance(
                complaint_id, int
            ):
                raise TypeError(
                    "Complaint IDs must be integers."
                )

            if complaint_id <= 0:
                raise ValueError(
                    "Complaint IDs must be positive integers."
                )

            ComplaintSimilarityDecision._validate_score(
                score,
                "similarity_score"
            )

    def find_best_match(self, similarity_scores, threshold):
        """
        Finds the existing complaint with the highest
        similarity score and makes a grouping decision.

        Args:
            similarity_scores: Dictionary containing
                complaint IDs and their similarity scores.
            threshold: Minimum score required for merging.

        Returns:
            Dictionary containing the best match and decision.
        """

        self._validate_scores(similarity_scores)

        ComplaintSimilarityDecision._validate_score(
            threshold,
            "threshold"
        )

        best_complaint_id = max(
            similarity_scores,
            key=similarity_scores.get
        )

        best_score = similarity_scores[best_complaint_id]

        decision = self.decision_service.decide(
            best_score,
            threshold
        )

        return {
            "matched_complaint_id": best_complaint_id,
            "similarity_score": best_score,
            "decision": decision
        }
