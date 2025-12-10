from typing import Dict, Tuple

from bs4 import BeautifulSoup

from ..config import settings as app_settings
from .browser import BrowserService

browser_service = BrowserService(settings=app_settings)


def capture_page_artifacts(url: str) -> Tuple[Dict[str, str], str, bytes]:
    """
    Запускает Chrome через Selenium, делает скриншот и собирает контент страницы.

    Возвращает кортеж:
    (
        {"title": ..., "h1": ..., "first_paragraph": ...},
        plain_text,  # тело страницы без HTML
        screenshot_bytes
    )
    """
    try:
        url_str = str(url)
        plain_text, html, screenshot = browser_service.capture(url_str)
    except RuntimeError:
        # Пробрасываем выше для обработки в FastAPI
        raise

    soup = BeautifulSoup(html, "html.parser")

    title = soup.title.string.strip() if soup.title and soup.title.string else ""
    h1 = ""
    first_paragraph = ""

    h1_tag = soup.find("h1")
    if h1_tag:
        h1 = h1_tag.get_text(strip=True)

    for p_tag in soup.find_all("p"):
        text = p_tag.get_text(strip=True)
        if text:
            first_paragraph = text
            break

    extracted = {
        "title": title,
        "h1": h1,
        "first_paragraph": first_paragraph,
    }

    body_text = plain_text.strip() or soup.get_text(" ", strip=True)
    return extracted, body_text, screenshot

