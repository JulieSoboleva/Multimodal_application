import time
from contextlib import contextmanager
from typing import Generator, Optional, Tuple

from selenium import webdriver
from selenium.common.exceptions import TimeoutException, WebDriverException
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from webdriver_manager.chrome import ChromeDriverManager

from ..config import Settings, settings as app_settings


class BrowserService:
    """Инкапсулирует запуск headless Chrome для парсинга страниц конкурентов."""

    def __init__(self, settings: Optional[Settings] = None) -> None:
        self.settings = settings or app_settings

    def _build_options(self) -> Options:
        options = Options()
        if self.settings.selenium_headless:
            options.add_argument("--headless=new")
        options.add_argument("--disable-gpu")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--window-size=1440,900")
        options.add_argument(
            "--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        return options

    def _create_driver(self) -> webdriver.Chrome:
        service = Service(ChromeDriverManager().install())
        return webdriver.Chrome(service=service, options=self._build_options())

    @contextmanager
    def session(self) -> Generator[webdriver.Chrome, None, None]:
        driver = self._create_driver()
        try:
            yield driver
        finally:
            driver.quit()

    def capture(self, url: str) -> Tuple[str, str, bytes]:
        """Открывает страницу, ждёт загрузки и возвращает (plain_text, html, screenshot)."""
        try:
            with self.session() as driver:
                driver.set_page_load_timeout(self.settings.request_timeout)
                driver.get(url)
                WebDriverWait(driver, self.settings.selenium_wait_timeout).until(
                    lambda d: d.execute_script("return document.readyState") == "complete"
                )
                WebDriverWait(driver, self.settings.selenium_wait_timeout).until(
                    lambda d: bool(d.find_elements("tag name", "body"))
                )
                time.sleep(0.5)  # даём странице стабилизироваться перед чтением текста
                plain_text = driver.execute_script("return document.body.innerText || ''") or ""
                html = driver.page_source or ""
                screenshot = driver.get_screenshot_as_png()
                return plain_text, html, screenshot
        except TimeoutException as exc:
            raise RuntimeError(f"Selenium timeout while loading {url}") from exc
        except WebDriverException as exc:
            raise RuntimeError(f"Selenium error while loading {url}: {exc}") from exc


