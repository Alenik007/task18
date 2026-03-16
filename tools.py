"""
Инструменты для исследовательского агента: веб-поиск и извлечение содержимого страниц.

По ТЗ: Tavily/SerpAPI/Serper/DuckDuckGo для поиска, trafilatura/BeautifulSoup для парсинга.
"""

import os

import requests
from langchain_core.tools import tool

REQUEST_TIMEOUT = 15


def _get_serper_key() -> str | None:
    """Возвращает ключ Serper из переменных окружения."""
    return os.getenv("SERPER_API_KEY")


def _serper_search(query: str, num: int = 8) -> str:
    """Выполняет поиск через Serper API."""
    api_key = _get_serper_key()
    if not api_key:
        return "Ошибка: SERPER_API_KEY не настроен. Добавьте ключ в .env (бесплатно: https://serper.dev)"

    query = (query or "").strip()
    if not query:
        return "Ошибка: укажите поисковый запрос"

    try:
        url = "https://google.serper.dev/search"
        headers = {
            "X-API-KEY": api_key,
            "Content-Type": "application/json",
        }
        payload = {"q": query, "num": num}

        resp = requests.post(url, headers=headers, json=payload, timeout=REQUEST_TIMEOUT)

        if resp.status_code == 401:
            return "Ошибка: неверный API-ключ Serper. Проверьте SERPER_API_KEY в .env"
        resp.raise_for_status()
        data = resp.json()

        organic = data.get("organic", [])
        if not organic:
            return f"По запросу «{query}» результатов не найдено."

        lines = [f"Результаты поиска по запросу «{query}»:"]
        for i, item in enumerate(organic[:8], 1):
            title = item.get("title", "Без заголовка")
            link = item.get("link", "")
            snippet = item.get("snippet", "")
            lines.append(f"\n{i}. {title}")
            lines.append(f"   URL: {link}")
            if snippet:
                lines.append(f"   {snippet[:300]}{'...' if len(snippet) > 300 else ''}")

        return "\n".join(lines)

    except requests.exceptions.Timeout:
        return "Ошибка: таймаут при запросе к Serper API. Попробуйте позже."
    except requests.exceptions.RequestException as e:
        if hasattr(e, "response") and e.response is not None:
            try:
                err = e.response.json()
                msg = err.get("message", str(e))
                return f"Ошибка Serper API: {msg}"
            except Exception:
                pass
        return f"Ошибка при запросе поиска: {e}"
    except (KeyError, TypeError) as e:
        return f"Ошибка при разборе ответа: {e}"


def _duckduckgo_search(query: str, max_results: int = 8) -> str:
    """Выполняет поиск через DuckDuckGo (без API-ключа)."""
    query = (query or "").strip()
    if not query:
        return "Ошибка: укажите поисковый запрос"

    try:
        from duckduckgo_search import DDGS

        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=max_results))

        if not results:
            return f"По запросу «{query}» результатов не найдено."

        lines = [f"Результаты поиска по запросу «{query}»:"]
        for i, item in enumerate(results[:8], 1):
            title = item.get("title", "Без заголовка")
            link = item.get("href", item.get("link", ""))
            body = item.get("body", "")
            lines.append(f"\n{i}. {title}")
            lines.append(f"   URL: {link}")
            if body:
                lines.append(f"   {body[:300]}{'...' if len(body) > 300 else ''}")

        return "\n".join(lines)

    except ImportError:
        return "Ошибка: установите duckduckgo-search: pip install duckduckgo-search"
    except Exception as e:
        return f"Ошибка DuckDuckGo поиска: {e}"


@tool
def web_search(query: str) -> str:
    """Веб-поиск по заданному запросу.

    Используйте этот инструмент для поиска актуальной информации в интернете.
    Выполните 3–5 разных поисковых запросов по теме (разные аспекты, синонимы).
    Аргумент query — поисковый запрос (например: квантовые вычисления, quantum computing applications).
    """
    if _get_serper_key():
        return _serper_search(query)
    return _duckduckgo_search(query)


def _extract_with_trafilatura(url: str) -> str | None:
    """Извлекает текст страницы через trafilatura."""
    try:
        import trafilatura

        resp = requests.get(
            url,
            timeout=REQUEST_TIMEOUT,
            headers={"User-Agent": "Mozilla/5.0 (compatible; ResearchBot/1.0)"},
        )
        if resp.status_code not in (200,):
            return None
        html = resp.text
        text = trafilatura.extract(html, include_comments=False, include_tables=True)
        return text
    except Exception:
        return None


def _extract_with_bs4(url: str) -> str | None:
    """Извлекает текст страницы через BeautifulSoup (fallback)."""
    try:
        from bs4 import BeautifulSoup

        resp = requests.get(
            url,
            timeout=REQUEST_TIMEOUT,
            headers={"User-Agent": "Mozilla/5.0 (compatible; ResearchBot/1.0)"},
        )
        if resp.status_code != 200:
            return None
        soup = BeautifulSoup(resp.text, "html.parser")
        for tag in soup(["script", "style", "nav", "footer", "header"]):
            tag.decompose()
        text = soup.get_text(separator="\n", strip=True)
        return text[:15000] if text else None
    except Exception:
        return None


@tool
def extract_page_content(url: str) -> str:
    """Извлечь текстовое содержимое веб-страницы по URL.

    Используйте этот инструмент для получения полного текста страницы по ссылке из результатов поиска.
    Аргумент url — полный URL страницы (например: https://example.com/article).
    """
    url = (url or "").strip()
    if not url:
        return "Ошибка: укажите URL страницы"

    if not url.startswith(("http://", "https://")):
        return "Ошибка: URL должен начинаться с http:// или https://"

    try:
        text = _extract_with_trafilatura(url)
        if not text:
            text = _extract_with_bs4(url)

        if not text or len(text.strip()) < 50:
            return f"Не удалось извлечь содержимое страницы {url}. Возможные причины: сайт недоступен, требует JavaScript, или блокирует ботов."

        return f"Содержимое страницы {url}:\n\n{text[:12000]}{'...[обрезано]' if len(text) > 12000 else ''}"

    except requests.exceptions.Timeout:
        return f"Ошибка: таймаут при загрузке {url}. Сайт не ответил вовремя."
    except requests.exceptions.RequestException as e:
        return f"Ошибка при загрузке {url}: {e}"
    except Exception as e:
        return f"Ошибка при извлечении содержимого: {e}"


def get_all_tools() -> list:
    """Возвращает список инструментов для агента."""
    return [web_search, extract_page_content]
