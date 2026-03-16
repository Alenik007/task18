#!/usr/bin/env python
"""
Веб-приложение для исследовательского агента.
Запуск: streamlit run app.py
"""

import re
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

# Загрузка ключей: сначала из projectai1, затем из .env текущего
_projectai1_env = Path(__file__).resolve().parent.parent / "projectai1" / ".env"
if _projectai1_env.exists():
    load_dotenv(_projectai1_env)
load_dotenv()

from agent import run_agent


def _slugify(text: str) -> str:
    """Преобразует строку в slug для имени файла."""
    text = text.strip()
    text = re.sub(r'[/\\:*?"<>|]', "", text)
    text = re.sub(r"\s+", "-", text)
    return text[:80] if len(text) > 80 else text or "report"


st.set_page_config(
    page_title="Исследовательский агент",
    page_icon="🔬",
    layout="centered",
)

if not __import__("os").getenv("OPENAI_API_KEY"):
    st.warning(
        "Добавьте OPENAI_API_KEY в .env. "
        "Ключ можно скопировать из ../projectai1/.env"
    )

st.title("🔬 Исследовательский агент")
st.markdown(
    "Введите тему — агент самостоятельно выполнит веб-поиск, извлечёт факты "
    "из нескольких источников и сформирует структурированный отчёт с разделами и ссылками. "
    "Например: «Квантовые вычисления», «Влияние ИИ на образование»."
)

topic = st.text_input(
    "Тема исследования",
    placeholder="Например: Квантовые вычисления",
    help="Введите тему для углублённого исследования",
)

if st.button("Исследовать", type="primary"):
    if not topic or not topic.strip():
        st.error("Введите тему исследования.")
    else:
        with st.spinner("Агент проводит исследование... Это может занять 2–5 минут."):
            try:
                report = run_agent(topic.strip())
                st.success("Отчёт готов!")

                st.subheader("Результат")
                st.markdown(report)

                output_dir = Path("output")
                output_dir.mkdir(exist_ok=True)
                slug = _slugify(topic)
                output_path = output_dir / f"{slug}.md"
                output_path.write_text(report, encoding="utf-8")

                st.download_button(
                    label="Скачать отчёт (Markdown)",
                    data=report,
                    file_name=f"{slug}.md",
                    mime="text/markdown",
                )

            except ValueError as e:
                st.error(str(e))
                st.info("Проверьте настройку OPENAI_API_KEY в .env")
            except Exception as e:
                st.error(f"Ошибка: {e}")
                st.info(
                    "Проверьте OPENAI_API_KEY в .env. "
                    "Для веб-поиска добавьте SERPER_API_KEY (бесплатно: https://serper.dev)"
                )
