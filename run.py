"""
Комбинированный запуск backend (FastAPI) и frontend (статические файлы).
"""

import asyncio
import os
import threading
import time
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import uvicorn

from backend.config import settings

FRONTEND_HOST = os.getenv("FRONTEND_HOST", "0.0.0.0")
FRONTEND_PORT = int(os.getenv("FRONTEND_PORT", "8080"))
FRONTEND_DIR = Path(__file__).resolve().parent / "frontend"


def create_backend_server() -> uvicorn.Server:
    config = uvicorn.Config(
        "backend.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=False,
        log_level="info",
    )
    server = uvicorn.Server(config)
    server.install_signal_handlers = False
    return server


def run_backend(server: uvicorn.Server) -> None:
    asyncio.run(server.serve())


def create_frontend_server() -> ThreadingHTTPServer:
    if not FRONTEND_DIR.exists():
        raise FileNotFoundError(f"Каталог с фронтендом не найден: {FRONTEND_DIR}")
    handler = partial(SimpleHTTPRequestHandler, directory=str(FRONTEND_DIR))
    return ThreadingHTTPServer((FRONTEND_HOST, FRONTEND_PORT), handler)


def run_frontend(server: ThreadingHTTPServer) -> None:
    try:
        server.serve_forever(poll_interval=0.5)
    finally:
        server.server_close()


def main() -> None:
    backend_server = create_backend_server()
    frontend_server = create_frontend_server()

    backend_thread = threading.Thread(
        target=run_backend, args=(backend_server,), name="backend-server", daemon=True
    )
    frontend_thread = threading.Thread(
        target=run_frontend, args=(frontend_server,), name="frontend-server", daemon=True
    )

    print("Запускаем Мониторинг конкурентов...")
    print(f"- Backend:   http://{settings.api_host}:{settings.api_port}")
    print(f"- Docs:      http://{settings.api_host}:{settings.api_port}/docs")
    print(f"- Frontend:  http://{FRONTEND_HOST}:{FRONTEND_PORT}")
    print("Нажмите Ctrl+C для остановки.\n")

    backend_thread.start()
    frontend_thread.start()

    try:
        while backend_thread.is_alive() and frontend_thread.is_alive():
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nОстановка...")
    finally:
        backend_server.should_exit = True
        frontend_server.shutdown()
        backend_thread.join(timeout=5)
        frontend_thread.join(timeout=5)
        print("Серверы остановлены.")


if __name__ == "__main__":
    main()