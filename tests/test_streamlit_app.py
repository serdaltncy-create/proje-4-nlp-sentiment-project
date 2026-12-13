import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from streamlit.testing.v1 import AppTest

from sentiment_model import analyze_text


class StreamlitAppTests(unittest.TestCase):
    def test_blank_review_shows_validation_message(self):
        project_root = Path(__file__).resolve().parent.parent

        app = AppTest.from_file(str(project_root / "streamlit_app.py")).run()
        app.form_submit_button[0].click().run()

        self.assertFalse(app.exception, list(app.exception))
        self.assertEqual(
            app.warning[0].value,
            "Lütfen analiz edilecek bir müşteri yorumu girin.",
        )

    def test_submitted_review_uses_local_model_and_displays_result(self):
        project_root = Path(__file__).resolve().parent.parent

        with (
            patch("frontend.app.load_model", return_value=object()) as load_model,
            patch(
                "frontend.app.analyze_text",
                return_value={
                    "sentiment": "positive",
                    "confidence": 0.94,
                    "scores": {
                        "positive": 0.94,
                        "negative": 0.06,
                    },
                },
            ) as analyze,
        ):
            app = AppTest.from_file(str(project_root / "streamlit_app.py")).run()
            app.text_area[0].set_value("Harika bir ürün.")
            app.form_submit_button[0].click().run(timeout=10)

        self.assertFalse(app.exception, list(app.exception))
        self.assertEqual(app.success[0].value, "Sonuç: Pozitif")
        self.assertEqual(app.metric[0].value, "94.0%")
        load_model.assert_called_once_with()
        analyze.assert_called_once_with(
            "Harika bir ürün.",
            classifier=load_model.return_value,
        )

    def test_analysis_runs_with_a_local_classifier(self):
        classifier = Mock(
            return_value=[
                {"label": "LABEL_0", "score": 0.08},
                {"label": "LABEL_1", "score": 0.92},
            ]
        )

        result = analyze_text("Harika bir ürün.", classifier=classifier)

        self.assertEqual(result["sentiment"], "positive")
        self.assertEqual(result["confidence"], 0.92)
        classifier.assert_called_once_with(
            "Harika bir ürün.",
            top_k=None,
            truncation=True,
            max_length=512,
        )


if __name__ == "__main__":
    unittest.main()
