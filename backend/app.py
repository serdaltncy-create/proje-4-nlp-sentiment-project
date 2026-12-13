import hmac
import os
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from typing import Annotated

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, Header, HTTPException, status
from pydantic import BaseModel, Field, field_validator
from starlette.concurrency import run_in_threadpool

from sentiment_model import (
    Sentiment,
    analyze_text,
    normalize_predictions,
)

load_dotenv()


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


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post(
    "/analyze",
    response_model=AnalysisResponse,
    dependencies=[Depends(verify_api_key)],
)
async def analyze(request: AnalysisRequest) -> AnalysisResponse:
    result = await run_in_threadpool(analyze_text, request.text.strip())
    return AnalysisResponse(**result)
