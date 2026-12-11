
"""
TF-IDF Vectorization Service (Module 3 - Member 2)

Converts preprocessed complaint text into numerical TF-IDF vectors.
These vectors are used later for cosine similarity comparison.
"""

from sklearn.feature_extraction.text import TfidfVectorizer


class ComplaintTfidfVectorizer:
    """
    Creates and manages a reusable TF-IDF vectorizer
    for complaint similarity comparison.
    """

    def __init__(self):
        """Initializes the TF-IDF vectorizer."""

        self.vectorizer = TfidfVectorizer(
            lowercase=False,
            token_pattern=r"(?u)\b\w+\b"
        )

        self.is_fitted = False
        self.tfidf_matrix = None

    @staticmethod
    def _validate_complaint_texts(complaint_texts):
        """
        Validates the list of preprocessed complaint texts.
        """

        if not isinstance(complaint_texts, (list, tuple)):
            raise TypeError(
                "complaint_texts must be a list or tuple."
            )

        if not complaint_texts:
            raise ValueError(
                "At least one complaint is required."
            )

        if not all(isinstance(text, str) for text in complaint_texts):
            raise TypeError(
                "Every complaint text must be a string."
            )

        if not any(text.strip() for text in complaint_texts):
            raise ValueError(
                "All complaint texts are empty."
            )

    def fit_transform(self, complaint_texts):
        """
        Learns vocabulary and IDF values from existing complaints
        and converts them into TF-IDF vectors.

        Args:
            complaint_texts: List of preprocessed complaint texts.

        Returns:
            Sparse TF-IDF matrix.
        """

        self._validate_complaint_texts(complaint_texts)

        self.tfidf_matrix = self.vectorizer.fit_transform(
            complaint_texts
        )

        self.is_fitted = True

        return self.tfidf_matrix

    def transform(self, complaint_texts):
        """
        Converts new complaint texts into TF-IDF vectors
        using the already fitted vectorizer.

        Args:
            complaint_texts: List of preprocessed complaint texts.

        Returns:
            Sparse TF-IDF matrix.
        """

        if not self.is_fitted:
            raise RuntimeError(
                "TF-IDF vectorizer has not been fitted yet. "
                "Call fit_transform() first."
            )

        self._validate_complaint_texts(complaint_texts)

        return self.vectorizer.transform(complaint_texts)

    def get_feature_names(self):
        """
        Returns the vocabulary terms learned by the vectorizer.
        """

        if not self.is_fitted:
            raise RuntimeError(
                "TF-IDF vectorizer has not been fitted yet."
            )

        return self.vectorizer.get_feature_names_out()
