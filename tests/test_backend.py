import unittest
from unittest.mock import patch

from fastapi import HTTPException
from pydantic import ValidationError

from backend.app import AnalysisRequest, normalize_predictions, verify_api_key


class NormalizePredictionsTests(unittest.TestCase):
    def test_maps_model_labels_to_positive_and_negative_scores(self):
        scores = normalize_predictions(
            [
                {"label": "LABEL_0", "score": 0.2},
                {"label": "LABEL_1", "score": 0.8},
            ]
        )

        self.assertEqual(scores["negative"], 0.2)
        self.assertEqual(scores["positive"], 0.8)
        self.assertEqual(set(scores), {"positive", "negative"})

    def test_rejects_unexpected_model_labels(self):
        with self.assertRaises(RuntimeError):
            normalize_predictions([{"label": "LABEL_0", "score": 1.0}])

    def test_rejects_whitespace_only_review(self):
        with self.assertRaises(ValidationError):
            AnalysisRequest(text="   ")

    def test_api_key_must_match_configured_secret(self):
        configured_key = "a" * 32
        with patch.dict("os.environ", {"API_KEY": configured_key}):
            with self.assertRaises(HTTPException) as error:
                verify_api_key("incorrect")

        self.assertEqual(error.exception.status_code, 401)

    def test_accepts_matching_api_key(self):
        configured_key = "a" * 32
        with patch.dict("os.environ", {"API_KEY": configured_key}):
            self.assertIsNone(verify_api_key(configured_key))

    def test_rejects_requests_when_api_key_is_unconfigured(self):
        with patch.dict("os.environ", {"API_KEY": ""}):
            with self.assertRaises(HTTPException) as error:
                verify_api_key("any-key")

        self.assertEqual(error.exception.status_code, 503)


if __name__ == "__main__":
    unittest.main()
