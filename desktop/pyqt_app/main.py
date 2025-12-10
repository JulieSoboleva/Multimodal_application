import json
import os
import sys
from pathlib import Path
from typing import Any, Callable, Dict, Optional

from PyQt6.QtCore import QRunnable, QThreadPool, pyqtSignal, QObject, Qt
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QApplication,
    QFileDialog,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from api_client import ApiClient


class WorkerSignals(QObject):
    finished = pyqtSignal(dict)
    error = pyqtSignal(str)


class Worker(QRunnable):
    def __init__(self, fn: Callable, *args: Any, **kwargs: Any) -> None:
        super().__init__()
        self.fn = fn
        self.args = args
        self.kwargs = kwargs
        self.signals = WorkerSignals()

    def run(self) -> None:
        try:
            result = self.fn(*self.args, **self.kwargs)
        except Exception as exc:  # noqa: BLE001
            self.signals.error.emit(str(exc))
        else:
            self.signals.finished.emit(result)


class MainWindow(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Мониторинг конкурентов — Desktop")
        self.resize(960, 720)

        self.api_base = os.getenv("API_BASE", "http://127.0.0.1:8000")
        self.client = ApiClient(base_url=self.api_base)
        self.thread_pool = QThreadPool()

        self.text_input = QTextEdit()
        self.url_input = QLineEdit()
        self.image_path_label = QLabel("Файл не выбран")
        self.output = QTextEdit()
        self.output.setReadOnly(True)
        self.output.setFont(QFont("Consolas", 10))
        self.status_label = QLabel("Готов")

        self._build_ui()

    # -------------------- UI Layout -------------------- #
    def _build_ui(self) -> None:
        layout = QVBoxLayout()

        api_row = QHBoxLayout()
        api_row.addWidget(QLabel("API_BASE:"))
        self.api_input = QLineEdit(self.api_base)
        api_row.addWidget(self.api_input)
        apply_api_btn = QPushButton("Применить")
        apply_api_btn.clicked.connect(self._apply_api_base)
        api_row.addWidget(apply_api_btn)
        layout.addLayout(api_row)

        text_group = QVBoxLayout()
        text_group.addWidget(QLabel("Текст конкурента:"))
        self.text_input.setPlaceholderText("Вставьте описание/оффер конкурента...")
        text_group.addWidget(self.text_input)
        analyze_text_btn = QPushButton("Анализ текста")
        analyze_text_btn.clicked.connect(self._on_analyze_text)
        text_group.addWidget(analyze_text_btn)
        layout.addLayout(text_group)

        grid = QGridLayout()

        # Изображение
        grid.addWidget(QLabel("Изображение (баннер/скриншот):"), 0, 0)
        choose_btn = QPushButton("Выбрать файл")
        choose_btn.clicked.connect(self._choose_image)
        grid.addWidget(choose_btn, 0, 1)
        grid.addWidget(self.image_path_label, 1, 0, 1, 2)
        analyze_img_btn = QPushButton("Анализ изображения")
        analyze_img_btn.clicked.connect(self._on_analyze_image)
        grid.addWidget(analyze_img_btn, 2, 0, 1, 2)

        # URL
        grid.addWidget(QLabel("URL для парсинга (Selenium):"), 3, 0)
        self.url_input.setPlaceholderText("https://example.com")
        grid.addWidget(self.url_input, 3, 1)
        parse_btn = QPushButton("Парсинг + анализ")
        parse_btn.clicked.connect(self._on_parse_demo)
        grid.addWidget(parse_btn, 4, 0, 1, 2)

        # История
        history_btn = QPushButton("Показать историю")
        history_btn.clicked.connect(self._on_history)
        grid.addWidget(history_btn, 5, 0, 1, 2)

        layout.addLayout(grid)

        layout.addWidget(QLabel("Результаты:"))
        layout.addWidget(self.output)
        layout.addWidget(self.status_label)

        self.setLayout(layout)

    # -------------------- Actions -------------------- #
    def _apply_api_base(self) -> None:
        new_base = self.api_input.text().strip()
        if new_base:
            self.api_base = new_base
            self.client = ApiClient(base_url=new_base)
            self._set_status(f"API_BASE изменён на {new_base}")

    def _choose_image(self) -> None:
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Выберите изображение",
            str(Path.home()),
            "Images (*.png *.jpg *.jpeg *.webp *.bmp);;All files (*.*)",
        )
        if file_path:
            self.image_path_label.setText(file_path)

    def _on_analyze_text(self) -> None:
        text = self.text_input.toPlainText().strip()
        if not text:
            self._set_status("Введите текст для анализа", is_error=True)
            return
        self._run_task(self.client.analyze_text, text, title="Ответ /analyze_text")

    def _on_analyze_image(self) -> None:
        path = self.image_path_label.text().strip()
        if not path or path == "Файл не выбран":
            self._set_status("Выберите файл изображения", is_error=True)
            return
        if not Path(path).exists():
            self._set_status("Файл не найден", is_error=True)
            return
        self._run_task(self.client.analyze_image, path, title="Ответ /analyze_image")

    def _on_parse_demo(self) -> None:
        url = self.url_input.text().strip()
        if not url:
            self._set_status("Введите URL", is_error=True)
            return
        self._run_task(self.client.parse_demo, url, title="Ответ /parse_demo")

    def _on_history(self) -> None:
        self._run_task(self.client.history, title="Ответ /history")

    # -------------------- Helpers -------------------- #
    def _run_task(self, fn: Callable, *args: Any, title: str) -> None:
        self._set_status("Выполняется...")
        worker = Worker(fn, *args)
        worker.signals.finished.connect(lambda res, t=title: self._handle_success(res, t))
        worker.signals.error.connect(self._handle_error)
        self.thread_pool.start(worker)

    def _handle_success(self, result: Dict[str, Any], title: str) -> None:
        pretty = json.dumps(result, ensure_ascii=False, indent=2)
        self.output.setPlainText(f"{title}\n\n{pretty}")
        self._set_status("Готово")

    def _handle_error(self, message: str) -> None:
        self.output.setPlainText(f"Ошибка: {message}")
        self._set_status(message, is_error=True)

    def _set_status(self, message: str, is_error: bool = False) -> None:
        color = "red" if is_error else "black"
        self.status_label.setText(f"<font color='{color}'>{message}</font>")


def main() -> None:
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()

