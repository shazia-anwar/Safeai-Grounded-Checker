import sys
import unittest
from pathlib import Path

project_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_root / "grounded_checker"))

from checker import check_answer, check_claim, get_words, split_sentences


class TestGroundedChecker(unittest.TestCase):
    RESULT_KEYS = {
        "claim", "verdict", "matched_sentence", "matched_words", "score",
        "explanation",
    }
    
    def setUp(self):
        self.reference = (
            "Orders above ₹500 qualify for free delivery. "
            "Unused items can be returned within 14 days of delivery. "
            "Orders are dispatched within two business days."
        )
    
    def assert_result_shape(self, result):
        self.assertEqual(set(result), self.RESULT_KEYS)
        self.assertIsInstance(result["matched_words"], list)
        self.assertIsInstance(result["score"], float)
        self.assertIsInstance(result["explanation"], str)
    
    def test_supported_claim(self):
        result = check_claim(
            "Orders above ₹500 qualify for free delivery.", self.reference
        )
        self.assertEqual(result["verdict"], "supported")
        self.assertEqual(result["matched_sentence"], "Orders above ₹500 qualify for free delivery.")
        self.assertIn("₹500", result["matched_words"])
        self.assert_result_shape(result)
    
    def test_unsupported_claim(self):
        result = check_claim("All customers receive free gifts.", self.reference)
        self.assertEqual(result["verdict"], "not_supported")
        self.assert_result_shape(result)
    
    def test_partially_supported_claim(self):
        result = check_claim(
            "Customers can return all items within 14 days.", self.reference
        )
        self.assertEqual(result["verdict"], "in_between")
        self.assertEqual(
            result["matched_sentence"],
            "Unused items can be returned within 14 days of delivery.",
        )
        self.assert_result_shape(result)
    
    def test_contractions_are_tokenized_as_negation(self):
        self.assertIn("not", get_words("Orders can't be returned."))
        result = check_claim(
            "Orders can't be dispatched within two business days.",
            "Orders are dispatched within two business days.",
        )
        self.assertEqual(result["verdict"], "not_supported")
        self.assertIn("not", get_words("Orders can't be dispatched."))
    
    def test_negation_conflict_requires_shared_content(self):
        result = check_claim(
            "No refunds are processed within five business days.",
            "Refunds are processed within five business days.",
        )
        self.assertEqual(result["verdict"], "not_supported")
    
    def test_unrelated_negation_does_not_trigger_conflict(self):
        result = check_claim(
            "Orders above ₹500 qualify for free delivery.",
            "No returns are accepted. Orders above ₹500 qualify for free delivery.",
        )
        self.assertEqual(result["verdict"], "supported")
    
    def test_numeric_tokens_preserve_grouping_and_decimals(self):
        words = get_words("The fee is ₹1,500.50 for 2,000 items.")
        self.assertIn("₹1,500.50", words)
        self.assertIn("2,000", words)
        result = check_claim("The fee is ₹1,500.50.", "The fee is ₹1,500.50.")
        self.assertIn("₹1,500.50", result["matched_words"])
        self.assertEqual(result["verdict"], "supported")
    
    def test_sentence_splitting_with_quoted_punctuation(self):
        sentences = split_sentences('Delivery costs ₹50. "Orders ship in two days."')
        self.assertEqual(sentences, ["Delivery costs ₹50.", '"Orders ship in two days."'])
    
    def test_empty_reference_is_not_supported(self):
        result = check_claim("Orders qualify for free delivery.", "  \n")
        self.assertEqual(result["verdict"], "not_supported")
        self.assertIsNone(result["matched_sentence"])
        self.assertEqual(result["matched_words"], [])
        self.assertEqual(result["score"], 0.0)
        self.assert_result_shape(result)
    
    def test_unscorable_claim_has_consistent_shape(self):
        result = check_claim("The and or", self.reference)
        self.assertEqual(result["verdict"], "in_between")
        self.assertIsNone(result["matched_sentence"])
        self.assert_result_shape(result)
    
    def test_empty_answer_returns_no_claims(self):
        self.assertEqual(check_answer(self.reference, " \n "), [])
    
    def test_multiple_claims(self):
        results = check_answer(
            self.reference,
            "Orders above ₹500 qualify for free delivery. All customers receive free gifts.",
        )
        self.assertEqual(len(results), 2)
        self.assertEqual(
            [result["verdict"] for result in results],
            ["supported", "not_supported"],
        )


if __name__ == "__main__":
    unittest.main()
