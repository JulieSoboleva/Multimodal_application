# Мониторинг конкурентов — мультимодальный ассистент

MVP-инструмент для оперативного анализа конкурентов: тексты, изображения (баннеры, упаковки, скриншоты), а также парсинг страниц через Selenium с автоматическим скриншотом. Подходит маркетологам и продакт-менеджерам для быстрого получения инсайтов.

## Основные возможности
- `/analyze_text` — структурированная аналитика текста: сильные/слабые стороны, уникальные предложения, рекомендации.
- `/analyze_image` — описание изображения, маркетинговые инсайты, оценка визуального стиля.
- `/parse_demo` — открывает страницу в Chrome (Selenium, headless), ждёт загрузку, снимает скриншот, собирает текст и отправляет и текст, и скриншот в ИИ.
- `/history` — последние 10 взаимодействий в `history.json`.
- Мини-UI (`frontend/`): ввод текста, загрузка изображения, демо-парсинг, просмотр истории.

## Архитектура
- **Backend**: FastAPI (`backend/main.py`), сервисы OpenAI, Selenium-парсер, история в файле.
- **Frontend**: статические файлы (`frontend/`), обращаются к API через `fetch`.
- **Парсинг**: Selenium Chrome в headless-режиме, делает скриншот и отдаёт полный текст страницы.
- **Хранилище истории**: `history.json` (последние 10 записей).

## Требования
- Python 3.10+
- Google Chrome / Chromium установлен локально (для Selenium).
- Доступ в интернет для загрузки ChromeDriver (webdriver-manager) и для запросов OpenAI.
- Ключ OpenAI (`OPENAI_API_KEY`) с доступом к GPT‑4.1 / GPT‑4o‑mini (или совместимой модели).

## Установка
```bash
python -m venv .venv
.venv\Scripts\activate           # Windows
pip install -r requirements.txt
```

Создайте `.env` или задайте переменные окружения:
```
OPENAI_API_KEY=sk-...
OPENAI_TEXT_MODEL=gpt-4o-mini
OPENAI_VISION_MODEL=gpt-4.1-mini
SELENIUM_HEADLESS=true
SELENIUM_WAIT_TIMEOUT=20
FRONTEND_PORT=8080
```

## Запуск (backend + frontend)
```bash
python run.py
```
- Backend: `http://localhost:8000` (Swagger: `/docs`)
- Frontend: `http://localhost:8080`
- `Ctrl+C` останавливает оба сервиса.

### Ручной запуск (опционально)
```bash
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
cd frontend
python -m http.server 8080
```
`API_BASE` в `frontend/app.js` указывает на `http://localhost:8000` по умолчанию.

## Использование (API примеры)
```bash
# Текст
curl -X POST http://localhost:8000/analyze_text ^
     -H "Content-Type: application/json" ^
     -d "{\"text\":\"Описание конкурента...\"}"

# Изображение
curl -X POST http://localhost:8000/analyze_image ^
     -F "file=@banner.png"

# Демо-парсинг (Selenium + скриншот)
curl -X POST http://localhost:8000/parse_demo ^
     -H "Content-Type: application/json" ^
     -d "{\"url\":\"https://example.com\"}"

# История
curl http://localhost:8000/history
```

## История запросов
- Файл `history.json`, максимум 10 записей.
- Каждая запись: `timestamp`, `interaction_type`, `payload_preview`, `result_summary`.

## Троблшутинг
- **Нет Chrome / ChromeDriver**: установите Chrome/Chromium, убедитесь в доступе в интернет для webdriver-manager.
- **Selenium timeout**: увеличьте `SELENIUM_WAIT_TIMEOUT` или проверьте доступность страницы.
- **Нет OpenAI ключа**: backend перейдёт на эвристический fallback; структура ответа сохранится.
- **501 при POST через http.server**: фронтенд (статический сервер) не проксирует API. Отправляйте запросы на `http://localhost:8000` или используйте UI.
- **Порт занят**: поменяйте `FRONTEND_PORT` или `API_PORT` в `.env` (и перезапустите `run.py`).

## Структура проекта (кратко)
```
backend/            # FastAPI, сервисы OpenAI, Selenium-парсер, история
frontend/           # Статические файлы UI (HTML/JS/CSS)
history.json        # История запросов (10 последних)
run.py              # Одновременный запуск backend (8000) и frontend (8080)
requirements.txt    # Зависимости
docs.md             # Детальное описание API и структуры
```
