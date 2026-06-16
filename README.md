<p align="center">
  <img src="assets/banner.svg" alt="SQL Chatbot — Query your database in plain English" width="100%">
</p>

<h1 align="center">SQL Chatbot</h1>

<p align="center"><em>Talk to your AWS RDS database in plain English — the LLM writes the SQL.</em></p>

<p align="center">
  <img alt="status" src="https://img.shields.io/badge/status-MVP%20working-1b9c85">
  <img alt="python" src="https://img.shields.io/badge/Python-3.8%2B-0d1b2a">
  <img alt="streamlit" src="https://img.shields.io/badge/Streamlit-1.28-125a4d">
  <img alt="llm" src="https://img.shields.io/badge/LLM-Google%20Gemini-e9c46a">
  <img alt="databases" src="https://img.shields.io/badge/DB-SQL%20Server%20%C2%B7%20MySQL%20%C2%B7%20PostgreSQL-1b9c85">
</p>

**SQL Chatbot** is a **Streamlit** web app that turns natural-language questions into runnable SQL against an **AWS RDS** relational database. It uses **Google Gemini** to read your live schema (and optional sample rows) and generate dialect-correct SQL for **SQL Server (T-SQL)**, **MySQL**, or **PostgreSQL**. Beyond AI querying, it also seeds tables with realistic **Faker** dummy data, browses table contents, and runs custom SQL with one-click CSV export — all from a single `main.py`.

> Stop hand-writing SELECTs. Ask "Top 10 customers by orders" and get executable SQL back, schema-aware, in the right dialect.

---

## ✨ Features

- **AI SQL chat** — ask in plain English; Gemini generates schema-aware SQL you can run inline.
- **Dialect-aware** — emits correct syntax per engine (`TOP`/square brackets for SQL Server, `LIMIT`/backticks for MySQL, `LIMIT`/double quotes for PostgreSQL).
- **Multi-database** — connects to SQL Server, MySQL, or PostgreSQL via SQLAlchemy.
- **Dummy data generator** — type-aware fake data via Faker (ints, floats, strings, dates, bools, UUIDs, JSON), then bulk-insert.
- **Table viewer** — browse rows with `describe()` statistics.
- **SQL tester** — run arbitrary SELECT / INSERT / UPDATE / DELETE, with CSV download of results.
- **Cached connections** — single SQLAlchemy engine and connection per session via `st.cache_resource`.

## 🏗️ Architecture

```
  You (plain English)
        │
        ▼
┌──────────────────────┐     introspect schema      ┌──────────────────────┐
│  Streamlit UI        │ ──────────────────────────▶ │  AWS RDS database    │
│  (main.py, 4 tabs)   │     + optional sample rows  │  SQLSrv / MySQL / PG  │
└──────────┬───────────┘                             └──────────┬───────────┘
           │ prompt (schema + dialect rules + Q)               ▲
           ▼                                                   │ run generated SQL
┌──────────────────────┐     SQL text                          │
│  Google Gemini       │ ──────────────────────────────────────┘
│  (gemini-pro)        │
└──────────────────────┘
```

The prompt to Gemini bundles the introspected schema, dialect-specific syntax rules, and (optionally) sample rows, then asks for SQL only — no markdown, no prose. The returned SQL is executed through SQLAlchemy and rendered as a dataframe.

## 🚀 Run it

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Create a .env in the project root (see Config below)

# 3. Launch the app
streamlit run main.py
```

Then open `http://localhost:8501`.

**Prerequisites**
- Python 3.8+
- An AWS RDS database (SQL Server, MySQL, or PostgreSQL)
- A Google Gemini API key — [get one here](https://makersuite.google.com/app/apikey)
- For SQL Server: [ODBC Driver 17 for SQL Server](https://learn.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server)

## 🔧 Config

Create a `.env` file in the project root:

```env
DB_ENGINE=sqlserver        # sqlserver | mysql | postgresql
DB_HOST=your-instance.region.rds.amazonaws.com
DB_PORT=1433               # SQL Server 1433 · MySQL 3306 · PostgreSQL 5432
DB_NAME=database_name
DB_USERNAME=admin
DB_PASSWORD=password
GEMINI_API_KEY=your_api_key
```

`DB_PORT` is optional — if omitted, the app defaults to the standard port for the chosen engine.

## 📦 Stack

| Layer | Tech |
|-------|------|
| UI | Streamlit |
| LLM | Google Gemini (`gemini-pro`) via `google-generativeai` |
| DB access | SQLAlchemy + `pyodbc` / `pymysql` / `psycopg2` |
| Data | pandas, Faker |
| Config | python-dotenv |

## 🔒 Security notes

- Never commit your `.env` — it holds DB credentials and your API key.
- Restrict your AWS Security Group to known IPs and enable SSL/TLS for production.
- The SQL Tester and AI-generated SQL can modify data; review queries before executing against production.
