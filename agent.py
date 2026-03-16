"""
Исследовательский агент для углублённых исследований.

По ТЗ: принимает тему, выполняет веб-поиск (3–5 запросов), извлекает факты,
дедуплицирует, выявляет противоречия, генерирует структурированный отчёт.
Использует LangGraph create_react_agent.
"""

import os

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import AIMessage, HumanMessage
from langgraph.prebuilt import create_react_agent

from tools import get_all_tools

load_dotenv()

# Загрузка ключей из соседнего проекта projectai1
from pathlib import Path

_projectai1_env = Path(__file__).resolve().parent.parent / "projectai1" / ".env"
if _projectai1_env.exists():
    load_dotenv(_projectai1_env)

SYSTEM_PROMPT = """Ты — автономный исследовательский агент. Твоя задача — провести углублённое исследование по заданной теме и сформировать структурированный отчёт.

У тебя есть два инструмента:
1. web_search(query) — веб-поиск. Выполни минимум 3–5 РАЗНЫХ поисковых запросов по теме (разные аспекты, синонимы, уточняющие формулировки).
2. extract_page_content(url) — извлечение текста со страницы по URL. Используй для релевантных ссылок из результатов поиска.

Алгоритм работы:
1. Сформируй 3–5 разных поисковых запросов по теме (например: «тема overview», «тема applications», «тема 2024»).
2. Вызови web_search для каждого запроса, собери URL из результатов.
3. Для наиболее релевантных URL (5–10 страниц) вызови extract_page_content.
4. Проанализируй извлечённый контент: выдели ключевые факты, дедуплицируй повторяющуюся информацию, отметь противоречия между источниками.
5. Сгенерируй финальный отчёт в формате Markdown со структурой:
   - Введение (краткий обзор темы)
   - Основные разделы (2–4 раздела с подзаголовками)
   - Выводы
   - Источники (список URL с кратким описанием)

Отвечай на русском языке. Отчёт должен быть информативным, структурированным и содержать ссылки на все использованные источники."""


def _get_llm() -> ChatOpenAI:
    """Создаёт LLM с поддержкой function calling."""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENAI_API_KEY не найден. Добавьте ключ в .env")
    return ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0,
        api_key=api_key,
    )


def create_agent(verbose: bool = False):
    """Создаёт исследовательского агента с инструментами."""
    llm = _get_llm()
    tools = get_all_tools()
    agent = create_react_agent(llm, tools, prompt=SYSTEM_PROMPT)
    return agent


def run_agent(topic: str, verbose: bool = False) -> str:
    """
    Выполняет исследование по теме и возвращает структурированный отчёт.

    Args:
        topic: Тема исследования (например: «Квантовые вычисления»)
        verbose: Выводить ли отладочную информацию

    Returns:
        Markdown-отчёт с разделами и источниками
    """
    agent = create_agent(verbose=verbose)
    config = {"configurable": {"recursion_limit": 20}}

    result = agent.invoke(
        {"messages": [HumanMessage(content=f"Проведи исследование по теме: {topic}")]},
        config=config,
    )

    messages = result.get("messages", [])
    if not messages:
        return "Агент не вернул ответ."

    for msg in reversed(messages):
        if isinstance(msg, AIMessage) and msg.content:
            return str(msg.content)

    return "Агент завершил работу без текстового ответа."
