# Desktop-приложение (PyQt6)

Небольшой клиент, повторяющий функциональность веб-UI, но в виде десктопа на PyQt6. Требуется запущенный backend FastAPI (по умолчанию `http://127.0.0.1:8000`).

## Возможности
- Анализ текста через `/analyze_text`.
- Анализ изображения (загрузка файла) через `/analyze_image`.
- Демо-парсинг URL (Selenium на бекенде) через `/parse_demo`.
- Просмотр истории `/history`.
- Переключаемый `API_BASE` в UI.

## Установка зависимостей
```bash
python -m venv .venv
./venv/scripts/activate
pip install -r desktop/pyqt_app/requirements-desktop.txt
```

## Запуск
```bash
cd desktop/pyqt_app
python main.py
```
При необходимости укажите API: `set API_BASE=http://127.0.0.1:8000` (или задайте в поле в интерфейсе).

## Сборка .exe (Windows, PyInstaller)
Минимальный вариант без иконки:
```bash
cd desktop/pyqt_app
pyinstaller --clean --onedir main.py --name competitor-assistant --collect-all PyQt6
```
- Готовый exe будет в `dist/competitor-assistant/competitor-assistant.exe`.
- Убедитесь, что backend запущен на нужном порту (по умолчанию 8000).

### Если нужна иконка
Положите валидный `.ico` (например, `assets/myicon.ico`) и собирайте так:
```bash
pyinstaller --clean --onedir main.py --name competitor-assistant ^
  --icon assets/myicon.ico ^
  --add-data "assets/myicon.ico;assets" ^
  --collect-all PyQt6
```
На Windows в `--add-data` используется разделитель `;`.

## Примечания
- Для корректной работы endpoints `/parse_demo` нужен Chrome/Chromium и доступ из бекенда к интернету.
- В UI отображаются результаты в формате prettified JSON; ошибки выводятся в статусной строке и области вывода.

