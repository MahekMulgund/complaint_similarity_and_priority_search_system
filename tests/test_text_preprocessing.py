"""
Unit Tests for NLTK Text Preprocessing Service (Module 3a - Member 2)
"""
import unittest
from unittest.mock import patch

import nltk

from app.services.text_preprocessing import (
    ensure_nltk_resources,
    preprocess_complaint_text,
    preprocess_text,
)


class TestTextPreprocessing(unittest.TestCase):

    def test_lowercase_and_punctuation_removal(self):
        """Verifies lowercasing and punctuation stripping (including hyphenated/slashed terms)."""
        result = preprocess_text("Wi-Fi & DNS/LAN Failure!! (Urgent)")
        tokens = result.split()
        self.assertEqual(tokens, ['wi', 'fi', 'dn', 'lan', 'failur', 'urgent'])
        for ch in ('-', '&', '/', '!', '(', ')'):
            self.assertNotIn(ch, result)

    def test_stopword_removal(self):
        """Verifies English stopwords are removed from tokenized text."""
        result = preprocess_text("The server is down in the computer lab")
        tokens = result.split()
        for sw in ('the', 'is', 'in'):
            self.assertNotIn(sw, tokens)
        self.assertEqual(tokens, ['server', 'comput', 'lab'])

    def test_porter_stemming(self):
        """Verifies morphologically related words reduce to the same Porter stem."""
        result = preprocess_text("connecting connections connected connection")
        self.assertEqual(result, "connect connect connect connect")

    def test_alphanumeric_tokens_preserved(self):
        """Verifies room numbers and alphanumeric identifiers remain intact."""
        result = preprocess_text("Projector broken in Room 101!")
        self.assertEqual(result, "projector broken room 101")

    def test_preprocess_complaint_text_combines_title_and_description(self):
        """Verifies Option A combines title and description before preprocessing."""
        combined = preprocess_complaint_text(
            "WiFi Outage",
            "Students cannot connect in Block B."
        )
        # NLTK word_tokenize splits 'cannot' into ('can', 'not'), both English stopwords
        self.assertEqual(combined, "wifi outag student connect block b")

        title_only = preprocess_complaint_text("Power failure", None)
        self.assertEqual(title_only, "power failur")

        desc_only = preprocess_complaint_text("", "Water cooler leaking")
        self.assertEqual(desc_only, "water cooler leak")

        both_empty = preprocess_complaint_text(None, "   ")
        self.assertEqual(both_empty, "")

    def test_empty_whitespace_punctuation_and_stopwords_only(self):
        """Verifies empty, punctuation-only, and stopwords-only inputs return empty string."""
        self.assertEqual(preprocess_text(None), "")
        self.assertEqual(preprocess_text(""), "")
        self.assertEqual(preprocess_text("   \t\n  "), "")
        self.assertEqual(preprocess_text("!!! ??? --- ..."), "")
        self.assertEqual(preprocess_text("the is at on and of for to"), "")

    def test_non_string_inputs_raise_type_error(self):
        """Verifies invalid non-string inputs raise TypeError."""
        with self.assertRaises(TypeError):
            preprocess_text(123)
        with self.assertRaises(TypeError):
            preprocess_text(["wifi", "down"])
        with self.assertRaises(TypeError):
            preprocess_complaint_text(123, "description")
        with self.assertRaises(TypeError):
            preprocess_complaint_text("title", ["bad"])

    def test_missing_nltk_resources_raises_lookup_error_without_downloading(self):
        """Verifies missing NLTK resources raise descriptive LookupError and never auto-download."""
        def fake_find_lookup(resource_path):
            if resource_path == 'tokenizers/punkt/english.pickle':
                raise LookupError("Resource punkt not found.")
            return f"/fake/path/{resource_path}"

        with patch.object(nltk.data, 'find', side_effect=fake_find_lookup), \
                patch.object(nltk, 'download') as mock_download:
            with self.assertRaises(LookupError) as ctx:
                ensure_nltk_resources()
            self.assertIn('punkt', str(ctx.exception))
            mock_download.assert_not_called()

            with self.assertRaises(LookupError) as ctx2:
                preprocess_text("Network connection issue")
            self.assertIn('punkt', str(ctx2.exception))
            mock_download.assert_not_called()

    def test_oserror_during_nltk_lookup_converted_to_lookup_error(self):
        """Verifies OSError from nltk.data.find is converted to descriptive LookupError."""
        def fake_find_oserror(resource_path):
            if resource_path == 'corpora/stopwords':
                raise OSError("No such file or directory")
            return f"/fake/path/{resource_path}"

        with patch.object(nltk.data, 'find', side_effect=fake_find_oserror), \
                patch.object(nltk, 'download') as mock_download:
            with self.assertRaises(LookupError) as ctx:
                ensure_nltk_resources()
            self.assertIn('stopwords', str(ctx.exception))
            mock_download.assert_not_called()

            with self.assertRaises(LookupError) as ctx2:
                preprocess_text("Network connection issue")
            self.assertIn('stopwords', str(ctx2.exception))
            mock_download.assert_not_called()


if __name__ == '__main__':
    unittest.main()
