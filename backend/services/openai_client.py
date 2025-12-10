import base64
import json
import mimetypes
import re
from typing import Any, Dict, List, Optional
from openai import OpenAI
from ..config import Settings, settings as app_settings


class OpenAIClient:
    """Инкапсулирует работу с OpenAI и запасные эвристики."""

    def __init__(self, settings: Optional[Settings] = None) -> None:
        self.settings = settings or app_settings
        self._client: Optional[OpenAI] = None
        if self.settings.openai_api_key:
            self._client = OpenAI(api_key=self.settings.openai_api_key)

    # -------------------------- Публичные методы -------------------------- #
    def analyze_text(self, text: str) -> Dict[str, Any]:
        """Возвращает структурированную аналитику конкурентного текста."""
        if self._client:
            raw = self._call_responses_api(
                model=self.settings.text_model,
                system_prompt=(
                    """
Ты — эксперт по конкурентному анализу. Проанализируй предоставленный текст конкурента и верни структурированный JSON-ответ. Формат ответа строго JSON: 

Формат ответа (строго JSON) :
{ "strengths": ["сильная сторона 1", "сильная сторона 2", ... ],
"weaknesses": ["слабая сторона 1", "слабая сторона 2", ... ],
"unique_offers": ["уникальное предложение 1", "уникальное предложение 2", ... ],
"recommendations": ["рекомендация 1", "рекомендация 2", ... ],
"summary": "Краткое резюме анализа"}

Важно:

Каждый массив должен содержать 3-5 пунктов
Пиши на русском языке
Будь конкретен и практичен в рекомендациях
                    """
                ),
                user_prompt=(
                    "Проанализируй следующий текст конкурента и верни JSON:\n\n"
                    f"{text}"
                ),
            )
            if raw:
                parsed = self._safe_json_loads(raw)
                if parsed:
                    parsed["raw_model_output"] = raw
                    return parsed
        # fallback
        return self._rule_based_text_analysis(text)

    def analyze_image(self, image_bytes: bytes, filename: str = "") -> Dict[str, Any]:
        """Анализирует изображение баннера/упаковки и возвращает маркетинговые инсайты."""
        if self._client:
            encoded = base64.b64encode(image_bytes).decode("utf-8")
            mime_type = mimetypes.guess_type(filename)[0] or "image/png"
            raw = self._call_responses_api(
                model=self.settings.vision_model,
                system_prompt=(
                    """
Ты — эксперт по визуальному маркетингу и дизайну. Проанализируй изображение конкурента (баннер, сайт, упаковка, товар) и верни структурированный JSON: i

Формат ответа (строго JSON):

"description": "Детальное описание того, что изображено",
"marketing_insights": ["инсайт 1", "инсайт 2", ... ],
"visual_style_score": 7,
"visual_style_analysis": "Анализ визуального стиля конкурента",
"recommendations": ["рекомендация 1", "рекомендация 2", ... ]

Дополнительно добавь поля:
"design_score": 0-10 (оценка дизайна),
"animation_potential": "кратко, насколько композиция подходит для анимации/динамики"

Важно:

visual_style_score от 0 до 16
Каждый массив должен содержать 3-5 пунктов
Пиши на русском языке
Оценивай: цветовую палисру, типографику, композицию, UX/UT элементы
                    """
                ),
                user_prompt="Представь, что изображение — реклама конкурента.",
                extra_content=[
                    {
                        "type": "input_image",
                        "image": {"b64": encoded, "media_type": mime_type},
                    }
                ],
            )
            if raw:
                parsed = self._safe_json_loads(raw)
                if parsed:
                    return parsed
        return self._rule_based_image_analysis()

    # -------------------------- Вспомогательные -------------------------- #
    def _call_responses_api(
        self,
        model: str,
        system_prompt: str,
        user_prompt: str,
        extra_content: Optional[List[Dict[str, Any]]] = None,
    ) -> Optional[str]:
        if not self._client:
            return None
        content_block = [{"type": "input_text", "text": user_prompt}]
        if extra_content:
            content_block.extend(extra_content)
        try:
            response: Any = self._client.responses.create(
                model=model,
                input=[
                    {"role": "system", "content": [{"type": "input_text", "text": system_prompt}]},
                    {"role": "user", "content": content_block},
                ],
                temperature=0.2,
                max_output_tokens=800,
                response_format={"type": "json_object"},
            )
            return self._extract_text(response)
        except Exception:
            return None

    @staticmethod
    def _extract_text(response: Any) -> Optional[str]:
        """Достаёт текстовое содержимое из ответа Responses API."""
        try:
            for item in response.output:
                for sub_item in getattr(item, "content", []):
                    if sub_item.type == "output_text":
                        return sub_item.text
        except AttributeError:
            pass
        return None

    @staticmethod
    def _safe_json_loads(payload: str) -> Optional[Dict[str, Any]]:
        try:
            return json.loads(payload)
        except json.JSONDecodeError:
            return None

    @staticmethod
    def _rule_based_text_analysis(text: str) -> Dict[str, Any]:
        """Простая эвристика, если OpenAI недоступен."""
        cleaned = re.sub(r"\s+", " ", text).strip()
        sentences = [s.strip() for s in re.split(r"[.!?]", cleaned) if s.strip()]
        keywords = sorted({word.lower() for word in cleaned.split() if len(word) > 5})
        summary = sentences[0] if sentences else cleaned[:120]
        return {
            "summary": summary or "Недостаточно данных для суммаризации.",
            "insights": {
                "strengths": sentences[:2] or ["Выделяется чёткой офертой."],
                "weaknesses": keywords[:3] or ["Недостаточно конкретики в тексте."],
                "unique_offers": keywords[3:6] or ["Уникальные предложения не выявлены."],
                "recommendations": [
                    "Добавьте больше доказательств эффективности.",
                    "Уточните целевую аудиторию.",
                ],
            },
            "raw_model_output": None,
        }

    @staticmethod
    def _rule_based_image_analysis() -> Dict[str, Any]:
        return {
            "description": "Сдержанное изображение конкурента (описание по умолчанию).",
            "marketing_insights": [
                "Добавьте явный оффер на изображении.",
                "Используйте контрастные CTA элементы.",
            ],
            "visual_style_assessment": "Нейтральный стиль, можно усилить фирменные цвета.",
            "design_score": 6,
            "animation_potential": "Подходит для легкой анимации, добавить микродвижения CTA.",
        }


