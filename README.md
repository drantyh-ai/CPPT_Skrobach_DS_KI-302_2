# Лабораторна робота №6

## Обробка даних засобами Python

## Розділення проєктів і гілок

Java- та Python-проєкти підтримуються окремо:

- `main` — Java-проєкт;
- `main-python` — основна гілка Python-проєкту;
- `LAB_06` — гілка лабораторної роботи №6, Python-only.

Код Java не входить до Python-гілок, а Python-пакет і його залежності не
входять до Java-гілки. Python-залежності встановлюються з `pyproject.toml`
лише для цього проєкту; сторонні бібліотеки в репозиторій не копіюються.

**Курс:** Кросплатформні засоби програмування

**Варіант:** 17 — спортивна ліга

**Мова:** Python 3.11+

**Середовище розробки:** Windows

## Мета

Програма читає CSV із матчами спортивної ліги, перетворює дані на типізовані
записи, виконує аналіз для заданого туру та створює детермінований текстовий
звіт. Завантаження, аналіз, форматування звіту й CLI розділені на модулі.

## Завдання варіанта 17

CSV містить поля `home`, `away`, `date`, `home_score`, `away_score`, `round`.
Програма:

- відбирає матчі заданого туру;
- підраховує кількість матчів за кожним туром;
- формує множину унікальних команд;
- обчислює загальну кількість голів і найбільшу різницю рахунку;
- записує звіт у текстовий файл UTF-8.

## Формат CSV

Заголовок:

```csv
home,away,date,home_score,away_score,round
```

`home` і `away` — непорожні назви команд; `date` — дата `YYYY-MM-DD`;
`home_score`, `away_score` та `round` — невід'ємні цілі числа. Кома в назві
команди екранується стандартним CSV-форматом:

```csv
"Динамо, ветерани",Рух,2026-03-13,3,1,2
```

Порожній файл і файл лише із заголовком означають відсутність матчів.
Некоректний заголовок, відсутнє значення, некоректна дата або число,
від'ємний рахунок/тур та зайві значення в рядку повідомляються як помилка.

Тестовий файл [data/lab06_input.csv](data/lab06_input.csv) містить сім
відтворюваних записів, зокрема нульовий рахунок, повтори команд і назву з комою.

## Структура

- [src/kzp_lab06/loader.py](src/kzp_lab06/loader.py) — читання CSV через
  `csv.DictReader`, типізація та валідація;
- [src/kzp_lab06/analysis.py](src/kzp_lab06/analysis.py) — відбір за туром,
  агрегати, унікальні команди й метрики;
- [src/kzp_lab06/reporting.py](src/kzp_lab06/reporting.py) — форматування та
  запис звіту через `Path.open` і `with`;
- [src/kzp_lab06/errors.py](src/kzp_lab06/errors.py) — виняток `DataError`;
- [src/kzp_lab06/cli.py](src/kzp_lab06/cli.py) — командний інтерфейс;
- [tests/](tests/) — тести завантаження, аналізу, звіту та CLI;
- [reports/lab06_summary.txt](reports/lab06_summary.txt) — приклад звіту для
  тестових даних і туру 2.

## Встановлення та запуск у Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe -m kzp_lab06.cli data\lab06_input.csv reports\lab06_summary.txt --round 2
```

`--round` задає тур для відбору; типове значення — `2`. У разі успіху CLI
повертає код `0`, у разі помилки даних або файла — `2`.

## Перевірки та пакетування

```powershell
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\ruff.exe check .
.\.venv\Scripts\ruff.exe format --check .
.\.venv\Scripts\python.exe -m build
```

Для перевірки зібраного wheel в окремому середовищі:

```powershell
python -m venv .venv-wheel
.\.venv-wheel\Scripts\python.exe -m pip install --no-deps dist\kzp_data_report-0.1.0-py3-none-any.whl
.\.venv-wheel\Scripts\python.exe -m kzp_lab06.cli data\lab06_input.csv reports\wheel-summary.txt
```

Локально перевірено 23 тести, Ruff, складання wheel і запуск пакета після
встановлення в окреме середовище. Python-only workflow запускає перевірки
на Ubuntu, Windows і macOS та завантажує wheel як окремий artifact для
кожної ОС після успішного складання.

Успішний [CI #70](https://github.com/drantyh-ai/CPPT_Skrobach_DS_KI-302_2/actions/runs/46743922194)
створив wheel-артефакти для трьох ОС:
[Ubuntu](https://github.com/drantyh-ai/CPPT_Skrobach_DS_KI-302_2/actions/runs/46743922194/artifacts/15538683435),
[Windows](https://github.com/drantyh-ai/CPPT_Skrobach_DS_KI-302_2/actions/runs/46743922194/artifacts/15537364563)
і [macOS](https://github.com/drantyh-ai/CPPT_Skrobach_DS_KI-302_2/actions/runs/46743922194/artifacts/15538813200).
GitHub зберігає ці artifacts 90 днів. Нові успішні запуски завантажують
wheel як `python-wheel-<os>-<run_number>`.

Детальний опис вимог, алгоритму, прикладу повного звіту, помилок і відповідей
на контрольні питання наведений у [REPORT.md](REPORT.md).
