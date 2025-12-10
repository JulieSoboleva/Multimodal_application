import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List


class HistoryService:
    """Простое файловое хранилище последних запросов пользователя."""

    def __init__(self, storage_path: Path, max_items: int = 10) -> None:
        self.storage_path = storage_path
        self.max_items = max_items
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        if not self.storage_path.exists():
            self.storage_path.write_text("[]", encoding="utf-8")

    def _read(self) -> List[Dict[str, Any]]:
        try:
            data = json.loads(self.storage_path.read_text(encoding="utf-8"))
            if isinstance(data, list):
                return data
        except json.JSONDecodeError:
            pass
        return []

    def _write(self, entries: List[Dict[str, Any]]) -> None:
        self.storage_path.write_text(
            json.dumps(entries, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    def append(self, interaction_type: str, payload_preview: str, result_summary: str) -> None:
        """Добавляет новую запись в историю."""
        entries = self._read()
        new_entry = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "interaction_type": interaction_type,
            "payload_preview": str(payload_preview)[:300],
            "result_summary": str(result_summary)[:300],
        }
        entries.insert(0, new_entry)
        entries = entries[: self.max_items]
        self._write(entries)

    def list_entries(self) -> List[Dict[str, Any]]:
        """Возвращает сохранённую историю."""
        return self._read()


