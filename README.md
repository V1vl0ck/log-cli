# LogCLI

LogCLI — консольная утилита для обработки и анализа
логов веб-сервера, разработанная на Python.

Программа позволяет фильтровать записи, анализировать HTTP-ошибки,
рассчитывать статистику запросов и сохранять результаты в JSON.

## Возможности

- Парсинг и валидация логов.
- Фильтрация по уровню логирования, HTTP-статусу, пути запроса и дате.
- Последовательное применение нескольких фильтров.
- Анализ клиентских и серверных HTTP-ошибок.
- Расчёт статистики запросов и среднего времени ответа.
- Вывод результатов в терминал и сохранение в JSON.
- Логирование работы приложения.
- Обработка ошибок входных данных и файловых операций.

## Установка

Требования: Python 3.11 или выше.

Клонирование репозитория:

```bash
git clone https://github.com/V1vl0ck/log-cli.git
cd log-cli
```

Создание виртуального окружения:

```bash
python -m venv .venv
```

Активация в Windows (PowerShell):

```powershell
.\.venv\Scripts\Activate.ps1
```

Активация в Linux и macOS:

```bash
source .venv/bin/activate
```

Установка зависимостей и пакета:

```bash
python -m pip install -r requirements.txt
python -m pip install -e .
```

## Формат входных данных

Программа принимает текстовый файл в кодировке UTF-8.
Каждая строка представляет отдельную запись в формате:

```text
[YYYY-MM-DD HH:MM:SS] [LEVEL] PATH STATUS DURATIONms
```

Пример файла `data/server.log`:

```text
[2026-12-01 10:00:00] [INFO] /api/users 200 120ms
[2026-12-03 12:30:00] [ERROR] /api/users 500 234ms
[2026-12-05 14:00:00] [WARNING] /api/products 404 45ms
[2026-12-07 16:15:00] [ERROR] /api/orders 500 312ms
[2026-12-09 23:59:59] [INFO] /api/products 200 88ms
[2026-12-11 18:45:00] [DEBUG] /health 200 15ms
```

| Поле | Описание |
|---|---|
| `timestamp` | Дата и время запроса |
| `level` | Уровень логирования |
| `path` | Путь HTTP-запроса |
| `code` | HTTP-статус от 100 до 599 |
| `duration_ms` | Время ответа в миллисекундах |

Поддерживаемые уровни логирования:
`DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`.

Пустые строки пропускаются. Некорректные записи вызывают ошибку.

## Режимы работы

| Режим | Назначение |
|---|---|
| `process` | Фильтрация и сохранение записей |
| `analyze` | Анализ HTTP-ошибок 4xx и 5xx |
| `stats` | Расчёт общей статистики запросов |

Фильтры применяются перед анализом во всех режимах.
При указании нескольких фильтров запись должна удовлетворять каждому из них.

## Аргументы CLI

| Аргумент | Короткий | Обязательный | Назначение |
|---|---|---|---|
| `--input` | `-i` | Да | Путь к входному файлу |
| `--output` | `-o` | Да | Путь к выходному JSON-файлу |
| `--mode` | `-m` | Да | Режим: process, analyze, stats |
| `--verbose` | `-v` | Нет | Включение DEBUG-логирования |
| `--level` | — | Нет | Фильтрация по уровню логирования |
| `--status` | — | Нет | Фильтрация по HTTP-статусу |
| `--path` | — | Нет | Фильтрация по точному пути запроса |
| `--start` | — | Нет | Начальная дата (YYYY-MM-DD) |
| `--end` | — | Нет | Конечная дата (YYYY-MM-DD) |
| `--help` | `-h` | Нет | Справка по аргументам |

Границы диапазона дат включаются в результат.

## Примеры использования

Просмотр справки:

```bash
python main.py --help
```

Фильтрация записей с уровнем ERROR:

```bash
python main.py -i data/server.log -o data/process.json -m process --level ERROR
```

Анализ HTTP-ошибок:

```bash
python main.py -i data/server.log -o data/analyze.json -m analyze
```

Общая статистика:

```bash
python main.py -i data/server.log -o data/stats.json -m stats
```

Статистика конкретного пути с подробным логированием:

```bash
python main.py -i data/server.log -o data/filtered_stats.json -m stats --path /api/users -v
```

Фильтрация по диапазону дат и HTTP-статусу:

```bash
python main.py -i data/server.log -o data/process.json -m process --start 2026-12-01 --end 2026-12-08 --status 500
```

## Пример результата

Режим `stats` для файла `data/server.log`:

```text
LOGCLI | Statistics

Total requests:        6
HTTP errors:           3
Average response:      135.67 ms
Most frequent path:    /api/users

HTTP STATUS DISTRIBUTION
------------------------
200    3      50.00%
404    1      16.67%
500    2      33.33%

Saved to: data/stats.json
```

## Архитектура проекта

```text
log-cli/
├── src/
│   └── logcli/
│       ├── analyzers/
│       │   ├── __init__.py
│       │   └── log_analyzer.py
│       ├── decorators/
│       │   ├── __init__.py
│       │   └── tools.py
│       ├── factories/
│       │   ├── __init__.py
│       │   └── filters.py
│       ├── pipeline/
│       │   ├── __init__.py
│       │   └── log_pipeline.py
│       ├── __init__.py
│       ├── exceptions.py
│       ├── file_io.py
│       ├── logger.py
│       ├── models.py
│       └── parser.py
├── tests/
├── data/
│   └── server.log
├── examples/
│   └── demo_usage.sh
├── main.py
├── pyproject.toml
├── requirements.txt
├── README.md
├── LICENSE
└── .gitignore
```

| Модуль | Назначение |
|---|---|
| `analyzers` | Хранение записей и расчёт статистики |
| `decorators` | Логирование, подсчёт вызовов и измерение времени |
| `factories` | Фабрики фильтров на основе замыканий |
| `pipeline` | Последовательное применение фильтров |
| `parser.py` | Парсинг и валидация записей |
| `models.py` | Типы данных |
| `file_io.py` | Чтение файлов и сохранение JSON |
| `logger.py` | Настройка логирования |
| `exceptions.py` | Пользовательские исключения |
| `main.py` | Интерфейс командной строки |
| `tests` | Модульные и интеграционные тесты |

## Логирование

Для логирования используется стандартный модуль `logging`.

Сообщения выводятся в консоль и сохраняются в `data/app.log`.
По умолчанию в консоли отображаются сообщения уровня INFO и выше.
Аргумент `--verbose` включает отображение DEBUG-сообщений.

В файл записываются сообщения уровня DEBUG и выше.

## Коды завершения

| Код | Значение |
|---|---|
| 0 | Успешное выполнение |
| 1 | Ошибка чтения файла |
| 2 | Ошибка аргументов, записи файла или настройки логирования |
| 3 | Некорректный формат записи |

## Тестирование

Для тестирования используется `pytest`.

```bash
python -m pytest tests/ -v
```

Проверка покрытия кода:

```bash
python -m coverage run --source=. -m pytest tests/
python -m coverage report -m --include="src/logcli/*,main.py"
```

Полученный на этапе тестирования результат покрытия — 87%.

## Профилирование

Для анализа производительности используются стандартные
модули Python `cProfile` и `timeit`.

Создание файла на 60 000 записей:

```bash
python -c "from pathlib import Path; text = Path('data/server.log').read_text(encoding='utf-8'); Path('data/profile.log').write_text((text.rstrip() + '\n') * 10000, encoding='utf-8')"
```

Запуск профилирования:

```bash
python -m cProfile -o profile.prof main.py -i data/profile.log -o data/profile_output.json -m stats
```

Просмотр пяти наиболее затратных функций:

```bash
python -c "import pstats; pstats.Stats('profile.prof').strip_dirs().sort_stats('time').print_stats(5)"
```

Измерение производительности преобразования даты:

```bash
python -m timeit -n 100000 -r 5 -s "from datetime import datetime; timestamp = '2026-12-01 10:00:00'" "datetime.strptime(timestamp, '%Y-%m-%d %H:%M:%S')"
```

```bash
python -m timeit -n 100000 -r 5 -s "from datetime import datetime; timestamp = '2026-12-01 10:00:00'" "datetime.fromisoformat(timestamp)"
```

### Результаты оптимизации

В ходе профилирования было выявлено узкое место
в преобразовании даты через `datetime.strptime()`.

Замена на `datetime.fromisoformat()` позволила сократить
время обработки файла на 60 000 записей.

| Режим | До, с | После, с |
|---|---:|---:|
| process | 2.148 | 1.352 |
| analyze | 1.777 | 1.007 |
| stats | 1.348 | 0.475 |

Результаты получены на одном запуске каждого режима до
и после оптимизации. Время выполнения зависит от оборудования
и окружения.

## Автор

- Автор: Даниил Чудинов
- Группа: ИТ-2
- GitHub: [V1vl0ck](https://github.com/V1vl0ck)
- Репозиторий: [log-cli](https://github.com/V1vl0ck/log-cli)

## Лицензия

Проект распространяется под лицензией [MIT](LICENSE).