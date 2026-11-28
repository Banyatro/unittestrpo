# Unit Testing Lab

Лабораторная работа «Модульное тестирование»: pytest, pytest-cov, измерение покрытия строк и ветвей.

**Результат:** 36 тестовых функций, 56 параметризованных сценариев; все проходят. Покрытие: **50/50 строк (100%)**, **24/24 ветвей (100%)**, частично покрытых ветвей — 0. Требуемый порог 85% превышен.

## Состав проекта

```text
unit-testing-lab/
├── src/
│   ├── __init__.py
│   └── inventory.py             # исходный модуль, сохранён без изменений
├── tests/
│   ├── __init__.py
│   └── test_inventory.py        # 36 функций / 56 сценариев
├── .github/workflows/tests.yml  # конфигурация CI (удалённо не запускалась)
├── .coveragerc
├── .gitignore
├── pytest.ini
├── requirements.txt
├── README.md
├── REPORT.md                   # полный отчёт по лабораторной
├── REPORT.pdf                  # PDF-версия отчёта
├── coverage.xml                # машинный отчёт для CI
├── coverage.json               # точные счётчики покрытия
├── htmlcov/index.html           # интерактивный HTML-отчёт
├── docs/
│   ├── screenshots/            # снимки HTML и визуализации вывода консоли
│   └── verification.md         # проверка исходников и распакованного архива
└── results/                    # полные текстовые логи реальных запусков
```

## Запуск

Нужен Python 3.10+ (проверено на 3.11.2). Команды выполнять из корня проекта.

### Linux / macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -c "from src.inventory import Inventory; print(Inventory().total_value())"
pytest -v
```

### Windows (PowerShell)

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -c "from src.inventory import Inventory; print(Inventory().total_value())"
pytest -v
```

Если PowerShell запрещает активацию окружения, используйте `.\.venv\Scripts\python.exe -m pytest -v` без активации. Виртуальное окружение в архив не включено: создайте его заново.

## Выборочные запуски

```bash
pytest -k discount -v
pytest tests/test_inventory.py::test_remove_unknown_item_raises -v
```

Ожидаются соответственно `12 passed, 44 deselected` и `1 passed`.

## Отчёт о покрытии

Команды генерации:

```bash
pytest --cov=src --cov-report=term-missing
pytest --cov=src --cov-report=xml
pytest --cov=src --cov-report=html
pytest --cov=src --cov-report=term-missing --cov-fail-under=85
```

Последняя команда завершается с кодом 0 только при покрытии не ниже 85%. Для одновременного создания всех отчётов:

```bash
pytest --cov=src --cov-report=term-missing --cov-report=xml --cov-report=html --cov-report=json --cov-fail-under=85
```

| Метрика | Результат |
|---|---:|
| Строки | 50 / 50 — 100% |
| Ветви | 24 / 24 — 100% |
| Частично покрытые ветви | 0 |
| Непокрытые строки | 0 |
| Исключённые строки | 0 |
| Тестовые сценарии | 56 passed |

Непокрытых участков нет. Правила `exclude_lines` в `.coveragerc` оставлены из шаблона, но фактически ни одна строка исходного модуля ими не исключена.

### Скриншот htmlcov/index.html

![HTML-отчёт покрытия](docs/screenshots/coverage_html.png)

Откройте `htmlcov/index.html` в браузере после распаковки. Для просмотра исходника с подсветкой нажмите `src/inventory.py`. Готовые HTML- и XML-отчёты уже включены в проект.

### Консольный отчёт

![Консольный отчёт покрытия](docs/screenshots/coverage_console.png)

Снимки консоли — визуализация сохранённого ANSI-вывода реальных запусков, а не вручную составленная таблица. Полные логи находятся в `results/`. В снимках нормализованы только абсолютные пути окружения.

## Тестовые приёмы

- Две фикстуры: подготовленный и пустой склад; новая копия на каждый сценарий.
- `@pytest.mark.parametrize` для валидации Item, количеств, порогов и скидок.
- `pytest.raises` с проверкой типа и сообщения исключения.
- `pytest.approx` для результатов вычислений с плавающей точкой.
- Позитивные, негативные и граничные проверки; контроль неизменности склада при ошибках.
- Проверки удаления последней единицы, сортировки, пустого склада и округления.

## CI

`.github/workflows/tests.yml` запускает тесты на Python 3.11 при push и pull request, проверяет порог 85% и публикует `coverage.xml` как артефакт `coverage`. Конфигурация включена для выполнения дополнительного задания; удалённый GitHub-репозиторий не создавался, поэтому фактический прогон в GitHub Actions не заявляется. Локально выполнена эквивалентная команда проверки покрытия.

## Полный отчёт

См. [REPORT.md](REPORT.md) или [REPORT.pdf](REPORT.pdf). ФИО и группа не были предоставлены: на титульном листе оставлены явно обозначенные поля для заполнения.
