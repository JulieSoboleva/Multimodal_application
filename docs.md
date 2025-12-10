# Документация проекта

## 1. Структура каталогов

```
.
├── backend
│   ├── __init__.py
│   ├── config.py              # Настройки и параметры OpenAI
│   ├── main.py                # FastAPI-приложение и эндпоинты
│   ├── schemas.py             # Pydantic-схемы запросов/ответов
│   └── services
│       ├── __init__.py
│       ├── history.py         # Работа с history.json
│       ├── openai_client.py   # Вызовы OpenAI + fallback
│       ├── browser.py         # Управление Selenium/Chrome
│       └── parser.py          # Сбор текста + скриншота через Selenium
├── frontend
│   ├── index.html             # Мини-UI
│   ├── app.js                 # Логика запросов
│   └── styles.css             # Простейшая стилизация
├── history.json               # Последние 10 взаимодействий
├── requirements.txt
├── README.md
└── docs.md
```

## 2. API

Базовый URL: `http://localhost:8000`

### POST /analyze_text
- **Описание**: получает текст конкурента и возвращает структурированную аналитику.
- **Тело запроса**:
  ```json
  { "text": "описание конкурента" }
  ```
- **Ответ**:
  ```json
  {
    "summary": "краткое описание",
    "insights": {
      "strengths": ["..."],
      "weaknesses": ["..."],
      "unique_offers": ["..."],
      "recommendations": ["..."]
    },
    "raw_model_output": "{...}" // присутствует, если ответ пришел от GPT
  }
  ```

### POST /analyze_image
- **Описание**: принимает файл изображения (`multipart/form-data`, поле `file`) и возвращает описание, инсайты и оценку визуального стиля.
- **Ответ**:
  ```json
  {
    "description": "что изображено",
    "marketing_insights": ["список идей"],
    "visual_style_assessment": "оценка стиля"
  }
  ```

### POST /parse_demo
- **Описание**: принимает URL, запускает headless Chrome через Selenium, ждёт полной загрузки страницы, делает скриншот, собирает весь текст и отправляет его (и скриншот) на анализ.
- **Запрос**:
  ```json
  { "url": "https://example.com" }
  ```
- **Ответ**:
  ```json
  {
    "source_url": "https://example.com",
    "extracted": {
      "title": "...",
      "h1": "...",
      "first_paragraph": "..."
    },
    "insights": {
      "strengths": ["..."],
      "weaknesses": ["..."],
      "unique_offers": ["..."],
      "recommendations": ["..."]
    },
    "visual_insights": {
      "description": "...",
      "marketing_insights": ["..."],
      "visual_style_assessment": "..."
    }
  }
  ```

### GET /history
- **Описание**: возвращает последние 10 запросов пользователя.
- **Ответ**:
  ```json
  {
    "items": [
      {
        "timestamp": "2025-12-08T16:00:00Z",
        "interaction_type": "text|image|parse_demo",
        "payload_preview": "...",
        "result_summary": "..."
      }
    ]
  }
  ```

## 3. Примеры сценариев

- **Текстовый анализ**: вставьте рекламный текст конкурента в UI и получите список сильных сторон, рисков и рекомендаций.
- **Анализ баннера**: загрузите изображение баннера; модель опишет композицию, расцветку и предложит улучшения.
- **Демо-парсинг**: введите URL лендинга конкурента. Backend запустит Selenium, сделает скриншот страницы, извлечет ключевые элементы и проанализирует и текст, и визуальный стиль.

## 4. Работа с мультимодальностью

- Для текстов: GPT‑4o-mini (по умолчанию) через Responses API.
- Для изображений: GPT‑4.1-mini принимает `input_image` (base64) плюс текстовый промпт.
- При отсутствии `OPENAI_API_KEY` сервис автоматически включает fallback-режим с простыми эвристиками, чтобы цепочка запросов продолжала работать.

## 5. Расширение

- Подключите хранилище (например, SQLite) вместо `history.json`, если нужен многопользовательский режим.
- Добавьте авторизацию в FastAPI и upload лимиты.
- Вынесите UI в полноценный SPA или используйте Telegram-бот, переиспользуя те же эндпоинты backend.

## 6. Запуск

- `python run.py` — поднимает backend (`http://localhost:8000`) и статический frontend (`http://localhost:8080`) в отдельных потоках.
- Для ручного запуска можно воспользоваться `uvicorn backend.main:app --reload` и `python -m http.server 8080` из каталога `frontend`.


