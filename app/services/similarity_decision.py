
"""
Similarity Decision Service (Module 3 - Member 2)

Determines whether two complaints should be merged
into the same issue group based on their cosine similarity score.
"""


class ComplaintSimilarityDecision:

    @staticmethod
    def _validate_score(score, field_name):
        """Validates a similarity score or threshold."""

        if isinstance(score, bool) or not isinstance(score, (int, float)):
            raise TypeError(
                f"{field_name} must be a numerical value."
            )

        if not 0.0 <= score <= 1.0:
            raise ValueError(
                f"{field_name} must be between 0.0 and 1.0."
            )

    def decide(self, similarity_score, threshold):
        """
        Determines whether complaints should be merged.

        Args:
            similarity_score: Cosine similarity score between complaints.
            threshold: Minimum similarity score required for merging.

        Returns:
            'Merged' if score >= threshold.
            'New Group' if score < threshold.
        """

        self._validate_score(similarity_score, "similarity_score")
        self._validate_score(threshold, "threshold")

        if similarity_score >= threshold:
            return "Merged"

        return "New Group"
