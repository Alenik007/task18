# Проект 18: Исследовательский агент для углублённых исследований

Автономный ИИ-агент, который по заданной теме самостоятельно выполняет полный цикл исследования: веб-поиск → извлечение фактов из страниц → дедупликация → синтез структурированного отчёта с разделами и источниками.

**Пример:** «Квантовые вычисления» → агент ищет, читает и формирует отчёт.

---

## Содержание

- [Быстрый старт](#быстрый-старт)
- [Требования](#требования)
- [Установка](#установка)
- [Настройка API-ключей](#настройка-api-ключей)
- [Запуск](#запуск)
- [Структура проекта](#структура-проекта)
- [Архитектура агента](#архитектура-агента)
- [Соответствие ТЗ](#соответствие-тз)
- [Устранение неполадок](#устранение-неполадок)

---

## Быстрый старт

```bash
# 1. Перейти в папку проекта
cd projectai18

# 2. Создать виртуальное окружение (Python 3.10+)
python3 -m venv .venv

# 3. Активировать окружение
source .venv/bin/activate   # Linux/macOS
# или .venv\Scripts\activate  # Windows

# 4. Установить зависимости
pip install -r requirements.txt

# 5. Настроить ключи (скопировать из ../projectai1/.env или создать свой)
cp .env.example .env
# Отредактируйте .env: OPENAI_API_KEY (обязательно), SERPER_API_KEY (рекомендуется)

# 6. Запустить веб-приложение
streamlit run app.py
```

Откройте в браузере **http://localhost:8501**, введите тему (например: «Квантовые вычисления») и нажмите «Исследовать».

---

## Требования

- **Python 3.10+**
- **OpenAI API key** — обязателен для LLM
- **Serper API key** — рекомендуется для веб-поиска (бесплатно). Без него используется DuckDuckGo (менее стабильно)

---

## Установка

### 1. Виртуальное окружение

```bash
python3 -m venv .venv
source .venv/bin/activate   # Linux/macOS
.venv\Scripts\activate     # Windows
```

### 2. Зависимости

```bash
pip install -r requirements.txt
```

### 3. Настройка API-ключей

```bash
cp .env.example .env
```

Откройте `.env` и добавьте:

```env
OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxxxxxxxxxxxxx
SERPER_API_KEY=xxxxxxxxxxxxxxxxxxxxxxxx
```

**Где получить ключи:**

- **OpenAI**: https://platform.openai.com/api-keys
- **Serper** (бесплатно, 2500 запросов): https://serper.dev

**Копирование из соседнего проекта:** если в `../projectai1/.env` уже есть `OPENAI_API_KEY`, можно скопировать файл: `cp ../projectai1/.env .env` и при необходимости добавить `SERPER_API_KEY`.

---

## Запуск

### Веб-интерфейс (Streamlit)

```bash
source .venv/bin/activate
streamlit run app.py
```

Откроется браузер на http://localhost:8501. Введите тему, нажмите «Исследовать», дождитесь отчёта (2–5 минут).

**Параметры запуска:**
- `streamlit run app.py --server.port 8502` — другой порт
- `streamlit run app.py --server.headless true` — без автозапуска браузера

### CLI (командная строка)

```bash
python main.py "Квантовые вычисления"
```

или с интерактивным вводом:

```bash
python main.py
# Введите тему исследования: ...
```

Отчёт сохраняется в `output/`.

### Демо (2–3 тестовые темы)

```bash
python demo.py
```

Запускает исследование по предустановленным темам и сохраняет отчёты в `output/`.

### Проверка настройки

```bash
python -c "
from dotenv import load_dotenv
load_dotenv()
import os
keys = ['OPENAI_API_KEY', 'SERPER_API_KEY']
for k in keys:
    val = os.getenv(k)
    print(f'{k}: {\"✓\" if val else \"✗ не задан\"}')
"
```

---

## Структура проекта

```
projectai18/
├── README.md           # Документация (этот файл)
├── AGENTS.md           # Инструкции для AI-агентов Composer
├── requirements.txt   # Зависимости Python
├── .env.example       # Шаблон переменных
├── .env               # Ваши ключи (создать из .env.example)
├── .gitignore
├── tools.py           # Инструменты: web_search, extract_page_content
├── agent.py           # ИИ-агент (LangGraph create_react_agent)
├── app.py             # Streamlit веб-интерфейс
├── main.py            # CLI: python main.py "Тема"
├── demo.py            # Демонстрация (2–3 темы)
└── output/            # Сгенерированные отчёты (.md)
```

---

## Архитектура агента

```mermaid
flowchart TB
    subgraph Input [Ввод]
        User[Пользователь вводит тему]
    end
    
    subgraph Agent [Агент LangGraph]
        LLM[LLM GPT-4o-mini]
        Search[web_search: 3-5 запросов]
        Extract[extract_page_content: парсинг URL]
        Synthesize[Синтез отчёта]
    end
    
    subgraph Output [Выход]
        Report[Markdown отчёт]
        Sources[Список источников]
    end
    
    User --> Agent
    Agent --> Report
    Agent --> Sources
```

**Инструменты:**
- **web_search** — веб-поиск через Serper API (или DuckDuckGo при отсутствии ключа)
- **extract_page_content** — извлечение текста со страницы (trafilatura, fallback: BeautifulSoup)

**Агентный цикл:** LangGraph `create_react_agent` с ReAct-рассуждениями. Агент сам решает, когда вызывать поиск и парсинг, выполняет 3–5 поисковых запросов по теме, извлекает контент с релевантных страниц, дедуплицирует факты и формирует отчёт.

---

## Соответствие ТЗ

| Требование | Статус |
|------------|--------|
| Принимает тему текстовым запросом | ✓ (веб + CLI) |
| Веб-поиск 3–5 разных запросов | ✓ (промпт агента) |
| Извлечение фактов из страниц | ✓ (extract_page_content) |
| Дедупликация и выявление противоречий | ✓ (промпт агента) |
| Структурированный отчёт (введение, разделы, источники) | ✓ |
| Инструмент веб-поиска | ✓ (Serper / DuckDuckGo) |
| Инструмент извлечения содержимого | ✓ (trafilatura / BeautifulSoup) |
| Агентный цикл LangGraph | ✓ (create_react_agent) |
| Обработка ошибок | ✓ (таймауты, недоступные сайты, пустые результаты) |
| Веб-интерфейс | ✓ (Streamlit) |
| CLI | ✓ (main.py) |
| Демо | ✓ (demo.py) |
| README | ✓ |

---

## Устранение неполадок

| Проблема | Решение |
|----------|---------|
| `ModuleNotFoundError` | Активируйте venv: `source .venv/bin/activate` и выполните `pip install -r requirements.txt` |
| `OPENAI_API_KEY не найден` | Добавьте ключ в `.env` в корне projectai18 |
| Порт 8501 занят | Запустите с другим портом: `streamlit run app.py --server.port 8502` |
| Пустые результаты поиска | Добавьте SERPER_API_KEY в `.env` (бесплатно: https://serper.dev). Без него используется DuckDuckGo |
| Агент зацикливается | Установлен recursion_limit=20; при необходимости уменьшите в agent.py |
| Сайт недоступен при парсинге | Агент пропускает недоступные URL и продолжает с другими |

---

## Полезные ссылки

- [LangGraph](https://langchain-ai.github.io/langgraph/)
- [Serper API](https://serper.dev)
- [Trafilatura](https://trafilatura.readthedocs.io/)
