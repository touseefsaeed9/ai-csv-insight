![AI CSV Insight cover](cover.png)

# AI CSV Insight

**Day 2 of building and sharing one small AI/Python project every day.**

Understand any CSV file in seconds — no API key, no internet, no dependencies.

Before you feed a dataset to a model, a dashboard, or a database, you need to
know what's actually in it. AI CSV Insight profiles a CSV file instantly:
its shape, the type of every column, missing values, numeric statistics,
most common values, duplicate rows, and simple data-quality warnings.

## ✨ Features

- 📐 **Instant shape** — row count, column count, duplicate rows
- 🔍 **Type inference** — integer, number, date, boolean, text, or empty, per column
- 🪪 **Leading-zero ID detection** — values like `007` are flagged as identifiers, never merged with `7`, so the importer can choose
- 🕳️ **Missing-value report** — count and percentage for every column
- 📊 **Numeric statistics** — min, max, mean, and median
- 🏆 **Top values** — the most common entries in text and boolean columns
- ⚠️ **Data-quality warnings** — empty columns, heavily-missing columns, constant columns, duplicates
- 🧾 **JSON output** — pipe the profile into other tools with `--json`
- 🔀 **Delimiter detection** — comma, semicolon, tab, and pipe files all work

## 🚀 Quick start

```bash
git clone https://github.com/touseefsaeed9/ai-csv-insight.git
cd ai-csv-insight
python ai_csv_insight.py sample.csv
python ai_csv_insight.py sample.csv --json
cat sample.csv | python ai_csv_insight.py
```

Requires Python 3.9+. Zero dependencies — standard library only.

## 📋 Example output

```
AI CSV Insight
========================================
Rows: 8   Columns: 6   Duplicate rows: 1

name  (text)
  missing: 0 (0.0%)   unique: 7
  top values: Ali (2), Sara (1), Bilal (1)
age  (integer)
  missing: 1 (12.5%)   unique: 6
  min: 24   max: 41   mean: 30.14   median: 29
city  (text)
  missing: 0 (0.0%)   unique: 4
  top values: Lahore (3), Karachi (2), Islamabad (2)
joined  (date)
  missing: 0 (0.0%)   unique: 7
  range: 2026-01-05 to 2026-05-09
score  (number)
  missing: 1 (12.5%)   unique: 6
  min: 73   max: 95.5   mean: 86   median: 88.5
active  (boolean)
  missing: 0 (0.0%)   unique: 2
  top values: true (6), false (2)

Warnings:
  ! 1 duplicate row(s) found.
```

## 🧠 How it works

The tool reads the file with Python's `csv` module (sniffing the delimiter
first), then profiles each column independently. Type inference tries, in
order: boolean, identifier (digit columns containing leading zeros like
`007`, which must not merge with `7`), integer/number, date, and falls back
to text. Leading-zero columns also raise a warning so the person importing
the file can decide. Missing values
recognise common placeholders (`null`, `N/A`, `NaN`, `-`, empty). Statistics
come from the `statistics` module, duplicates from counting identical rows.

It's deliberately transparent and offline — a fast first look at a dataset
before the heavier tools (pandas, an LLM, a BI dashboard) get involved, not a
replacement for them.

## ✅ Tests

```bash
python -m unittest -v
```

## 🗂️ Project structure

```
ai-csv-insight/
├── ai_csv_insight.py        # the whole toolkit + CLI
├── test_ai_csv_insight.py   # unit tests
├── sample.csv               # demo input
├── generate_cover.py        # builds cover.png
├── cover.png
├── pyproject.toml
└── LICENSE
```

## 🛣️ Roadmap

Tomorrow: Day 3 — a new small project. Follow along!

## 📄 License

MIT
