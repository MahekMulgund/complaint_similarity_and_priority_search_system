
"""
Cosine Similarity Service (Module 3 - Member 2)

Calculates similarity between TF-IDF complaint vectors.
"""

from sklearn.metrics.pairwise import cosine_similarity


class ComplaintCosineSimilarity:
    """
    Calculates cosine similarity between complaint vectors.
    """

    @staticmethod
    def _validate_vectors(vectors):
        """Validates the input TF-IDF vectors."""

        if vectors is None:
            raise ValueError("Vectors cannot be None.")

        if not hasattr(vectors, "shape"):
            raise TypeError(
                "Vectors must be a numerical matrix."
            )

        if len(vectors.shape) != 2:
            raise ValueError(
                "Vectors must be a two-dimensional matrix."
            )

        if vectors.shape[0] == 0:
            raise ValueError(
                "At least one complaint vector is required."
            )

        if vectors.shape[1] == 0:
            raise ValueError(
                "Vectors must contain at least one feature."
            )

    def calculate_similarity(self, vectors):
        """
        Calculates pairwise cosine similarity.

        Args:
            vectors: TF-IDF matrix containing complaint vectors.

        Returns:
            A square similarity matrix.
        """

        self._validate_vectors(vectors)

        return cosine_similarity(vectors)

    def compare_two_complaints(self, first_vector, second_vector):
        """
        Calculates similarity between two complaint vectors.

        Args:
            first_vector: First complaint vector.
            second_vector: Second complaint vector.

        Returns:
            A similarity score between 0 and 1.
        """

        self._validate_vectors(first_vector)
        self._validate_vectors(second_vector)

        if first_vector.shape[0] != 1:
            raise ValueError(
                "First input must contain exactly one complaint vector."
            )

        if second_vector.shape[0] != 1:
            raise ValueError(
                "Second input must contain exactly one complaint vector."
            )

        if first_vector.shape[1] != second_vector.shape[1]:
            raise ValueError(
                "Both vectors must have the same number of features."
            )

        similarity = cosine_similarity(
            first_vector,
            second_vector
        )

        score = float(similarity[0][0])
        if -1e-9 <= score < 0.0:
            score = 0.0
        elif 1.0 < score <= 1.0 + 1e-9:
            score = 1.0

        return score
