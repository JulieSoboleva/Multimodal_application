from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import JSONResponse

from .config import settings
from .schemas import (
    HistoryResponse,
    ImageAnalysisResponse,
    ParseDemoRequest,
    ParseDemoResponse,
    TextAnalysisRequest,
    TextAnalysisResponse,
)
from .services.history import HistoryService
from .services.openai_client import OpenAIClient
from .services.parser import capture_page_artifacts


history_service = HistoryService(
    storage_path=settings.history_file, max_items=settings.max_history_items
)
openai_client = OpenAIClient(settings=settings)

app = FastAPI(
    title="Мониторинг конкурентов — мультимодальный ассистент",
    description="MVP ассистента для текстового и визуального анализа конкурентов.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/analyze_text", response_model=TextAnalysisResponse)
async def analyze_text(payload: TextAnalysisRequest) -> TextAnalysisResponse:
    """Получает текст конкурента и возвращает структурированную аналитику."""
    result = await run_in_threadpool(openai_client.analyze_text, payload.text)
    history_service.append(
        interaction_type="text",
        payload_preview=payload.text,
        result_summary=result.get("summary", ""),
    )
    return TextAnalysisResponse(**result)


@app.post(
    "/analyze_image",
    response_model=ImageAnalysisResponse,
)
async def analyze_image(file: UploadFile = File(...)) -> ImageAnalysisResponse:
    """Принимает изображение и возвращает маркетинговые инсайты."""
    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Пустой файл изображения.")

    result = await run_in_threadpool(openai_client.analyze_image, content, file.filename)
    history_service.append(
        interaction_type="image",
        payload_preview=file.filename or file.content_type or "image",
        result_summary=result.get("description", ""),
    )
    return ImageAnalysisResponse(**result)


@app.post("/parse_demo", response_model=ParseDemoResponse)
async def parse_demo(payload: ParseDemoRequest) -> ParseDemoResponse:
    """Запускает Chrome, делает скриншот страницы и анализирует полученный контент."""
    try:
        extracted, plain_text, screenshot = await run_in_threadpool(
            capture_page_artifacts, str(payload.url)
        )
    except Exception as exc:
        raise HTTPException(
            status_code=400,
            detail=f"Не удалось получить данные через Selenium: {exc}",
        ) from exc

    combined = plain_text or "\n".join([value for value in extracted.values() if value])
    if not combined.strip():
        raise HTTPException(status_code=422, detail="Страница не содержит данных для анализа.")

    analysis = await run_in_threadpool(openai_client.analyze_text, combined)
    visual = await run_in_threadpool(
        openai_client.analyze_image, screenshot, "page-snapshot.png"
    )

    history_service.append(
        interaction_type="parse_demo",
        payload_preview=str(payload.url),
        result_summary=f"{analysis.get('summary', '')} | {visual.get('description', '')}",
    )
    return ParseDemoResponse(
        source_url=payload.url,
        extracted=extracted,
        insights=analysis["insights"],
        visual_insights=visual,
    )


@app.get("/history", response_model=HistoryResponse)
async def history() -> HistoryResponse:
    """Возвращает последние 10 взаимодействий пользователя."""
    entries = history_service.list_entries()
    return HistoryResponse(items=entries)


@app.exception_handler(Exception)
async def generic_exception_handler(_, exc: Exception) -> JSONResponse:
    """Единообразная обработка необработанных исключений."""
    return JSONResponse(
        status_code=500,
        content={"detail": f"Непредвиденная ошибка: {exc}"},
    )


