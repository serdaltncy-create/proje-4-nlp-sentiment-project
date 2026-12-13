import threading
from typing import Any, Literal, TypedDict

MODEL_NAME = "azizbarank/distilbert-base-turkish-cased-sentiment"
Sentiment = Literal["positive", "negative"]
EXPECTED_SENTIMENTS: tuple[Sentiment, ...] = ("positive", "negative")
MODEL_LABELS = {"label_0": "negative", "label_1": "positive"}

_model_lock = threading.Lock()
_classifier: Any | None = None


class AnalysisResult(TypedDict):
    sentiment: Sentiment
    confidence: float
    scores: dict[Sentiment, float]


def get_classifier() -> Any:
    global _classifier
    if _classifier is None:
        with _model_lock:
            if _classifier is None:
                from transformers import pipeline

                _classifier = pipeline(
                    "text-classification",
                    model=MODEL_NAME,
                    device=-1,
                )
    return _classifier


def normalize_predictions(
    predictions: list[dict[str, Any]],
) -> dict[Sentiment, float]:
    raw_scores = {}
    for prediction in predictions:
        raw_label = prediction["label"].strip().lower()
        label = MODEL_LABELS.get(raw_label, raw_label)
        raw_scores[label] = float(prediction["score"])

    if set(raw_scores) != set(EXPECTED_SENTIMENTS):
        raise RuntimeError(
            f"Model beklenmeyen duygu etiketleri döndürdü: {sorted(raw_scores)}"
        )
    return {label: raw_scores[label] for label in EXPECTED_SENTIMENTS}


def analyze_text(
    text: str,
    classifier: Any | None = None,
) -> AnalysisResult:
    active_classifier = classifier if classifier is not None else get_classifier()
    predictions = active_classifier(
        text,
        top_k=None,
        truncation=True,
        max_length=512,
    )
    if predictions and isinstance(predictions[0], list):
        predictions = predictions[0]

    scores = normalize_predictions(predictions)
    sentiment = max(scores, key=lambda label: scores[label])
    return {
        "sentiment": sentiment,
        "confidence": scores[sentiment],
        "scores": scores,
    }
