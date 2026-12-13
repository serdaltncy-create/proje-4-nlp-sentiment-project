import os
import unittest
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest


class AnalysisResponse:
    ok = True
    status_code = 200

    @staticmethod
    def json():
        return {
            "sentiment": "positive",
            "confidence": 0.94,
            "scores": {
                "positive": 0.94,
                "negative": 0.06,
            },
        }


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

    def test_submitted_review_displays_analysis_result(self):
        project_root = Path(__file__).resolve().parent.parent
        api_key = "a" * 32

        with (
            patch.dict(
                os.environ,
                {
                    "API_KEY": api_key,
                    "BACKEND_URL": "https://backend.example",
                },
            ),
            patch("requests.post", return_value=AnalysisResponse()) as post,
        ):
            app = AppTest.from_file(str(project_root / "streamlit_app.py")).run()
            app.text_area[0].set_value("Harika bir ürün.")
            app.form_submit_button[0].click().run(timeout=10)

        self.assertFalse(app.exception, list(app.exception))
        self.assertEqual(app.success[0].value, "Sonuç: Pozitif")
        self.assertEqual(app.metric[0].value, "94.0%")
        self.assertEqual(
            post.call_args.kwargs["headers"]["X-API-Key"],
            api_key,
        )


if __name__ == "__main__":
    unittest.main()
