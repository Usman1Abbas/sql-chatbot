# 🤖 AWS RDS AI Assistant

Optimized AI-powered database tool for AWS RDS. Generate dummy data, explore tables, and query databases using natural language.

## Features

- **Dummy Data Generation** - Generate realistic test data with Faker
- **Table Viewer** - Browse and analyze table contents
- **AI SQL Chat** - Natural language to SQL using Google Gemini
- **Manual SQL Tester** - Execute custom queries with CSV export
- **Multi-Database** - Supports SQL Server, MySQL, and PostgreSQL
- **Optimized Code** - Clean, efficient, production-ready

## Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Environment
Copy `env_template.txt` to `.env`:
```bash
cp env_template.txt .env  # Linux/Mac
copy env_template.txt .env  # Windows
```

Edit `.env`:
```env
DB_ENGINE=sqlserver
DB_HOST=your-instance.region.rds.amazonaws.com
DB_PORT=1433
DB_NAME=database_name
DB_USERNAME=admin
DB_PASSWORD=password
GEMINI_API_KEY=your_api_key
```

**Ports:** SQL Server (1433), MySQL (3306), PostgreSQL (5432)

### 3. Run Application
```bash
streamlit run frontend/main.py
```

Open browser at `http://localhost:8501`

## Project Structure

```
testing/
├── frontend/
│   └── main.py           # Optimized Streamlit app (359 lines)
├── .env                  # Config (create from template)
├── env_template.txt      # Environment template
├── requirements.txt      # Dependencies
└── README.md
```

## Prerequisites

- Python 3.8+
- AWS RDS Database (SQL Server/MySQL/PostgreSQL)
- Google Gemini API Key ([Get here](https://makersuite.google.com/app/apikey))
- ODBC Driver 17 for SQL Server ([Download](https://learn.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server))

## Dependencies

```
streamlit==1.28.0
pyodbc==5.0.1
pymysql==1.1.0
psycopg2-binary==2.9.9
sqlalchemy==2.0.23
pandas==2.1.1
python-dotenv==1.0.0
faker==19.13.0
google-generativeai==0.3.1
```

## Usage

1. **Dummy Data Tab** - Select table, set rows, generate & insert data
2. **Table Viewer Tab** - Load and view table data with statistics
3. **AI SQL Tab** - Ask questions, get AI-generated SQL, execute
4. **SQL Tester Tab** - Write custom SQL, execute, download results

## Code Optimization

The codebase is highly optimized:
- **37% fewer lines** - Concise, readable code
- **Dictionary mappings** - No repetitive if/elif chains
- **Constants** - Reusable type definitions at top
- **List comprehensions** - Efficient data generation
- **Cached connections** - Single engine instance
- **Minimal dependencies** - Only essential packages

## Troubleshooting

**Connection Failed**
- Check AWS Security Group allows your IP on database port
- Verify RDS endpoint and credentials in `.env`
- Ensure RDS instance is publicly accessible

**ODBC Driver Not Found** (SQL Server only)
- Install ODBC Driver 17 for SQL Server from Microsoft

**API Key Error**
- Verify `GEMINI_API_KEY` is set correctly in `.env`
- Test API key at [Google AI Studio](https://makersuite.google.com/app/apikey)

**Import Errors**
- Ensure virtual environment is activated
- Run `pip install -r requirements.txt`

## Security

- Never commit `.env` to version control
- Use strong passwords for database
- Restrict AWS Security Groups by IP
- Enable SSL/TLS for production
- Consider AWS Secrets Manager for credentials
- Regularly rotate API keys

## Performance Tips

- Use row limits when viewing large tables
- Disable schema/samples in AI for faster queries
- Index frequently queried columns
- Use appropriate RDS instance size
- Monitor AWS CloudWatch metrics

## License

Open source - Free for personal and commercial use

---

**Built with Streamlit, AWS RDS & Google Gemini**
