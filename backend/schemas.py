from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field, HttpUrl


class TextAnalysisRequest(BaseModel):
    """Запрос текстового анализа конкурента."""

    text: str = Field(..., min_length=3, description="Описание конкурента или его оффера.")


class ImageAnalysisResponse(BaseModel):
    """Ответ анализа изображения."""

    description: str
    marketing_insights: List[str]
    visual_style_assessment: str
    design_score: int
    animation_potential: str


class AnalysisInsights(BaseModel):
    """Структурированная аналитика конкурентного текста."""

    strengths: List[str]
    weaknesses: List[str]
    unique_offers: List[str]
    recommendations: List[str]


class TextAnalysisResponse(BaseModel):
    """Ответ по текстовому анализу."""

    summary: str
    insights: AnalysisInsights
    raw_model_output: Optional[str] = None


class ParseDemoRequest(BaseModel):
    """Запрос для демо-парсинга веб-страницы."""

    url: HttpUrl


class ParseDemoResponse(BaseModel):
    """Ответ демо-парсинга с анализом."""

    source_url: HttpUrl
    extracted: dict
    insights: AnalysisInsights
    visual_insights: Optional[ImageAnalysisResponse] = None


class HistoryEntry(BaseModel):
    """Одна запись в истории взаимодействий."""

    timestamp: datetime
    interaction_type: str
    payload_preview: str
    result_summary: str


class HistoryResponse(BaseModel):
    """Список последних взаимодействий."""

    items: List[HistoryEntry]


