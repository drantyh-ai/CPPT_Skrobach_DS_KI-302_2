# Лабораторна робота №7

## Об'єктно-орієнтована обробка даних у Python

- **Курс:** Кросплатформні засоби програмування
- **Варіант:** 17 — спортивна ліга
- **Мова:** Python 3.11+
- **Середовище:** Windows

## Мета

Перетворити словникові записи матчів на об'єкти з власною поведінкою:
перевіряти стан через властивості, обчислювати очки поліморфно для двох
підтипів, формувати турнірну таблицю та зберігати сумісний звіт.

## Правила варіанта 17

CSV-схема та поля попереднього формату не змінюються:

```csv
home,away,date,home_score,away_score,round
```

`home` і `away` — непорожні назви команд; `date` має формат `YYYY-MM-DD`;
рахунки й номер туру — невід'ємні цілі числа. Коми в назвах екрануються
стандартним CSV-форматом.

Оскільки у збереженій схемі немає поля виду матчу, тип визначається за туром:
тури 1–3 — групові (`GroupMatch`), решта невід'ємних номерів туру —
плей-оф (`PlayoffMatch`). Нульовий тур залишається допустимим за попереднім
контрактом CSV і відноситься до плей-оф як номер поза груповим діапазоном.
Групова перемога/нічия/поразка дає 3/1/0 очок; у плей-оф переможець отримує
2 очки, а за нічиєї очки не нараховуються. Це явне правило цієї реалізації,
а не поле або формула, задані в методичці.

У `data/lab07_input.csv` є сім матчів, обидва підтипи, повтори команд,
нульові значення та назва команди з комою. Основний файл
`reports/lab07_summary.txt` зберігає формат попереднього звіту. Таблиця
очок записується окремо в `reports/lab07_standings.txt`.

## Структура

- `src/kzp_lab07/models.py` — `Match`, `GroupMatch`, `PlayoffMatch`,
  `PointScorer`, `Standing` і незмінний `LeagueSummary`;
- `src/kzp_lab07/loader.py` — читання CSV, валідація та створення підтипу;
- `src/kzp_lab07/analysis.py` — відбір, агрегати й таблиця через протокол;
- `src/kzp_lab07/reporting.py` — сумісний звіт і окрема турнірна таблиця;
- `src/kzp_lab07/errors.py` — помилка вхідних даних `DataError`;
- `src/kzp_lab07/cli.py` — аргументи CLI та коди завершення;
- `tests/` — поведінкові тести моделі, аналізу, loader, звітів і CLI.

## Встановлення та запуск у Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe -m kzp_lab07.cli data\lab07_input.csv reports\lab07_summary.txt --round 2 --standings-report reports\lab07_standings.txt
```

`--round` задає тур основного звіту (типово `2`). `--standings-report` є
необов'язковим шляхом до окремого файла турнірної таблиці. У разі успіху CLI
повертає `0`; помилки даних або файлових операцій — `2`.

## Перевірки та пакетування

```powershell
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\ruff.exe check .
.\.venv\Scripts\ruff.exe format --check .
.\.venv\Scripts\python.exe -m build --wheel
```

Workflow `.github/workflows/ci.yml` налаштований на pytest, Ruff і wheel для
Windows, macOS та Ubuntu, з публікацією wheel як GitHub Actions artifact.
