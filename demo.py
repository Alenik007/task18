#!/usr/bin/env python
"""
Демонстрация исследовательского агента: 2–3 тестовые темы.
Запуск: python demo.py
"""

from pathlib import Path

from dotenv import load_dotenv

_projectai1_env = Path(__file__).resolve().parent.parent / "projectai1" / ".env"
if _projectai1_env.exists():
    load_dotenv(_projectai1_env)
load_dotenv()

from agent import run_agent

DEMO_TOPICS = [
    "Квантовые вычисления: основы и перспективы",
    "Влияние больших языковых моделей на образование",
]


def main() -> None:
    output_dir = Path("output")
    output_dir.mkdir(exist_ok=True)

    for i, topic in enumerate(DEMO_TOPICS, 1):
        print(f"\n{'='*60}")
        print(f"Демо {i}/{len(DEMO_TOPICS)}: {topic}")
        print("=" * 60)

        try:
            report = run_agent(topic, verbose=False)
            print(report[:500] + "..." if len(report) > 500 else report)

            slug = topic.lower().replace(" ", "-")[:50]
            slug = "".join(c for c in slug if c.isalnum() or c == "-")
            output_path = output_dir / f"demo-{slug}.md"
            output_path.write_text(report, encoding="utf-8")
            print(f"\nОтчёт сохранён: {output_path}")

        except Exception as e:
            print(f"Ошибка: {e}")

    print("\nДемонстрация завершена.")


if __name__ == "__main__":
    main()
