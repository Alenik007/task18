#!/usr/bin/env python
"""
CLI для исследовательского агента.
Запуск: python main.py "Тема исследования"
"""

import re
import sys
from pathlib import Path

from dotenv import load_dotenv

# Загрузка ключей из projectai1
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


def main() -> None:
    if len(sys.argv) > 1:
        topic = " ".join(sys.argv[1:])
    else:
        topic = input("Введите тему исследования: ").strip()

    if not topic:
        print("Ошибка: укажите тему исследования.")
        sys.exit(1)

    print(f"Исследование по теме: {topic}")
    print("Агент выполняет поиск и анализ... Это может занять 2–5 минут.\n")

    try:
        report = run_agent(topic, verbose=False)
        print(report)

        output_dir = Path("output")
        output_dir.mkdir(exist_ok=True)
        slug = _slugify(topic)
        output_path = output_dir / f"{slug}.md"
        output_path.write_text(report, encoding="utf-8")
        print(f"\nОтчёт сохранён: {output_path}")

    except ValueError as e:
        print(f"Ошибка: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nПрервано пользователем.")
        sys.exit(130)


if __name__ == "__main__":
    main()
