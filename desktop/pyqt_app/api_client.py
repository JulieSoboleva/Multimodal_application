import os
from typing import Any, Dict, Optional

import requests


class ApiClient:
    """Клиент для обращения к backend FastAPI."""

    def __init__(self, base_url: Optional[str] = None, timeout: int = 60) -> None:
        self.base_url = base_url or os.getenv("API_BASE", "http://127.0.0.1:8000")
        self.timeout = timeout

    def analyze_text(self, text: str) -> Dict[str, Any]:
        return self._post_json("/analyze_text", {"text": text})

    def analyze_image(self, file_path: str) -> Dict[str, Any]:
        with open(file_path, "rb") as fh:
            files = {"file": (os.path.basename(file_path), fh, "application/octet-stream")}
            resp = requests.post(
                self.base_url + "/analyze_image",
                files=files,
                timeout=self.timeout,
            )
        return self._handle_response(resp)

    def parse_demo(self, url: str) -> Dict[str, Any]:
        return self._post_json("/parse_demo", {"url": url})

    def history(self) -> Dict[str, Any]:
        resp = requests.get(self.base_url + "/history", timeout=self.timeout)
        return self._handle_response(resp)

    # ----------------------- Внутренние методы ----------------------- #
    def _post_json(self, path: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        resp = requests.post(
            self.base_url + path,
            json=payload,
            timeout=self.timeout,
            headers={"Content-Type": "application/json"},
        )
        return self._handle_response(resp)

    @staticmethod
    def _handle_response(resp: requests.Response) -> Dict[str, Any]:
        try:
            resp.raise_for_status()
        except requests.HTTPError as exc:
            detail = ""
            try:
                detail = resp.json().get("detail")  # type: ignore[assignment]
            except Exception:
                detail = resp.text
            raise RuntimeError(f"HTTP {resp.status_code}: {detail}") from exc
        try:
            return resp.json()
        except ValueError as exc:
            raise RuntimeError("Не удалось распарсить ответ как JSON") from exc


