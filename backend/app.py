import hmac
import os
import threading
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from typing import Annotated, Any, Literal

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, Header, HTTPException, status
from pydantic import BaseModel, Field, field_validator
from starlette.concurrency import run_in_threadpool
from transformers import pipeline

load_dotenv()

MODEL_NAME = "azizbarank/distilbert-base-turkish-cased-sentiment"
Sentiment = Literal["positive", "negative"]
EXPECTED_SENTIMENTS: tuple[Sentiment, ...] = ("positive", "negative")
MODEL_LABELS = {"label_0": "negative", "label_1": "positive"}
_model_lock = threading.Lock()
_classifier: Any | None = None


def get_classifier() -> Any:
    global _classifier
    if _classifier is None:
        with _model_lock:
            if _classifier is None:
                _classifier = pipeline(
                    "text-classification",
                    model=MODEL_NAME,
                    device=-1,
                )
    return _classifier


def verify_api_key(
    api_key: Annotated[str | None, Header(alias="X-API-Key")] = None,
) -> None:
    configured_key = os.getenv("API_KEY")
    if not configured_key:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="API_KEY sunucu ortamında yapılandırılmamış.",
        )
    if api_key is None or not hmac.compare_digest(api_key, configured_key):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Geçersiz veya eksik API anahtarı.",
            headers={"WWW-Authenticate": "ApiKey"},
        )


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncGenerator[None, None]:
    api_key = os.getenv("API_KEY")
    if not api_key or len(api_key) < 32:
        raise RuntimeError("En az 32 karakterlik bir API_KEY tanımlanmalıdır.")
    yield


app = FastAPI(
    title="Müşteri Yorum Analiz API",
    description="DistilBERT ile çok dilli duygu analizi.",
    version="1.0.0",
    lifespan=lifespan,
)


class AnalysisRequest(BaseModel):
    text: str = Field(min_length=1, max_length=4000)

    @field_validator("text")
    @classmethod
    def reject_blank_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Yorum boş olamaz.")
        return value


class AnalysisResponse(BaseModel):
    sentiment: Sentiment
    confidence: float
    scores: dict[Sentiment, float]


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


def analyze_text(text: str) -> AnalysisResponse:
    predictions = get_classifier()(text, top_k=None, truncation=True, max_length=512)
    if predictions and isinstance(predictions[0], list):
        predictions = predictions[0]
    scores = normalize_predictions(predictions)
    sentiment = max(scores, key=lambda label: scores[label])
    return AnalysisResponse(
        sentiment=sentiment,
        confidence=scores[sentiment],
        scores=scores,
    )


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post(
    "/analyze",
    response_model=AnalysisResponse,
    dependencies=[Depends(verify_api_key)],
)
async def analyze(request: AnalysisRequest) -> AnalysisResponse:
    return await run_in_threadpool(analyze_text, request.text.strip())
