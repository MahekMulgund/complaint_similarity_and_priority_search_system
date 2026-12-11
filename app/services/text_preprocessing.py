"""
NLTK Text Preprocessing Service (Module 3a - Member 2)
Provides deterministic NLP normalization for complaint text:
1. Combine complaint title + description (Option A)
2. Lowercase conversion
3. Punctuation removal
4. NLTK tokenization
5. English stopword removal
6. Porter stemming
"""
from functools import lru_cache
import re
from typing import Optional

import nltk
from nltk.corpus import stopwords
from nltk.stem import PorterStemmer
from nltk.tokenize import word_tokenize

REQUIRED_NLTK_RESOURCES = (
    ('stopwords', 'corpora/stopwords'),
    ('punkt', 'tokenizers/punkt/english.pickle'),
)

_PUNCTUATION_PATTERN = re.compile(r'[^a-z0-9\s]')
_WHITESPACE_PATTERN = re.compile(r'\s+')
_STEMMER = PorterStemmer()


def ensure_nltk_resources() -> None:
    """
    Verifies that all required NLTK corpora and tokenizers are available locally.
    Never downloads resources automatically at runtime; raises LookupError if missing.
    """
    missing = []
    for resource_name, resource_path in REQUIRED_NLTK_RESOURCES:
        try:
            nltk.data.find(resource_path)
        except (LookupError, OSError):
            missing.append(resource_name)

    if missing:
        missing_list = ', '.join(missing)
        download_args = ' '.join(missing)
        raise LookupError(
            f"Missing required NLTK resource(s): {missing_list}. "
            f"Download them before running the application via: "
            f"python -m nltk.downloader {download_args}"
        )


@lru_cache(maxsize=1)
def _get_english_stopwords() -> frozenset:
    """Loads and caches the NLTK English stopword set."""
    return frozenset(stopwords.words('english'))


def preprocess_text(text: Optional[str]) -> str:
    """
    Normalizes raw text using lowercase conversion, punctuation removal,
    NLTK tokenization, English stopword removal, and Porter stemming.

    Returns an empty string if input is None, blank, punctuation-only,
    or contains only stopwords.
    """
    if text is None:
        return ""
    if not isinstance(text, str):
        raise TypeError("text must be a string or None.")

    cleaned = text.lower()
    cleaned = _PUNCTUATION_PATTERN.sub(' ', cleaned)
    cleaned = _WHITESPACE_PATTERN.sub(' ', cleaned).strip()
    if not cleaned:
        return ""

    # Verify required NLTK corpora/tokenizers before invoking NLTK
    ensure_nltk_resources()

    tokens = word_tokenize(cleaned)
    stop_words = _get_english_stopwords()
    stemmed_tokens = [
        _STEMMER.stem(token)
        for token in tokens
        if token and token not in stop_words
    ]
    return " ".join(stemmed_tokens)


def preprocess_complaint_text(title: Optional[str], description: Optional[str]) -> str:
    """
    Combines complaint title and description (Option A) and applies preprocess_text().
    """
    if title is not None and not isinstance(title, str):
        raise TypeError("title must be a string or None.")
    if description is not None and not isinstance(description, str):
        raise TypeError("description must be a string or None.")

    parts = [part.strip() for part in (title or "", description or "") if part and part.strip()]
    if not parts:
        return ""
    return preprocess_text(" ".join(parts))
