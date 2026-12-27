# Multi-Agent Data Analyst Orchestrator

## Project Overview

An AI-powered data analyst system that allows users to ask business questions in natural language. The system aims to make data analysis easier by using specialized AI agents to explore structured data, analyze results, and generate visualizations.

## Current Project Status

**Milestone 1 — Foundation: Completed**

> **Note:** The project currently uses a single agent. Multi-agent orchestration, specialized agents, and the frontend are planned for future development.

## Architecture

The current architecture follows this workflow:

```text
User
  |
  v
Terminal Interface
  |
  v
Data Analyst Agent
  |
  +-----------------------+
  |                       |
  v                       v
Groq LLM              Database Tools
(Qwen Model)          |
                      +-- Get Database Schema
                      |
                      +-- Run SQL Query
                              |
                              v
                       SQL Validator
                              |
                              v
                       Query Executor
                              |
                              v
                       PostgreSQL
                       (Northwind)
```

The agent uses the LLM to understand business questions and select the appropriate database tools. SQL queries are validated and executed through the read-only database connection.

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python 3.12 |
| LLM Provider | Groq |
| LLM Model | `qwen/qwen3.8-27b` |
| Backend Framework | FastAPI |
| Database | PostgreSQL 17 |
| SQL Validation | SQLGlot |
| Configuration | Pydantic Settings |
| Database Driver | Psycopg 3 |
| Containerization | Docker Compose |
| Testing | Pytest |

## Project Structure

```text
Data Analyst/
│
├── backend/
│   ├── app/
│   │   ├── agents/
│   │   │   └── agent.py
│   │   │
│   │   ├── core/
│   │   │   ├── config.py
│   │   │   └── llm.py
│   │   │
│   │   ├── db/
│   │   │   ├── connection.py
│   │   │   └── query_executor.py
│   │   │
│   │   ├── security/
│   │   │   └── sql_validator.py
│   │   │
│   │   ├── tools/
│   │   │   └── database_tools.py
│   │   │
│   │   ├── cli.py
│   │   └── main.py
│   │
│   ├── tests/
│   │   ├── conftest.py
│   │   ├── test_agent.py
│   │   ├── test_cli.py
│   │   ├── test_database_tools.py
│   │   ├── test_database_tool_calling.py
│   │   ├── test_llm.py
│   │   ├── test_main.py
│   │   ├── test_query_executor.py
│   │   ├── test_sql_validator.py
│   │   └── test_tool_calling.py
│   │
│   └── requirements.txt
│
├── db/
│   └── init/
│       ├── 01_create_readonly_role.sh
│       ├── 02_northwind_schema.sql
│       └── 03_northwind_data.sql
│
├── docker-compose.yml
├── .env.example
├── .gitignore
├── pytest.ini
└── README.md
```

## Database Setup

### PostgreSQL with Docker

The project uses PostgreSQL 17 through Docker Compose.

**Configuration:**

| Setting | Value |
|---|---|
| Database image | `postgres:17` |
| Database name | `northwind` |
| Database administrator | `postgres` |

Start the database:

```powershell
docker compose up -d
```

Check the container status:

```powershell
docker compose ps
```

### Database Schema

The Northwind database contains 14 related tables.

The schema is stored in:

```text
db/init/02_northwind_schema.sql
```

**Load the schema manually:**

```powershell
docker compose exec -T db psql -U postgres -d northwind -v ON_ERROR_STOP=1 -f /docker-entrypoint-initdb.d/02_northwind_schema.sql
```

**List database tables:**

```powershell
docker compose exec db psql -U postgres -d northwind -c "\dt"
```

**Result:** All 14 tables were created successfully.

### Northwind Sample Data

After creating the schema, we load the Northwind sample dataset.

**Data source:**

[YugabyteDB – Northwind Sample Database](https://github.com/yugabyte/yugabyte-db/wiki/Northwind-Sample-Database)

The raw SQL data file is available at:

```text
https://raw.githubusercontent.com/yugabyte/yugabyte-db/master/sample/northwind_data.sql
```

#### 1. Download the Dataset

We use PowerShell `Invoke-WebRequest` to download the SQL file:

```powershell
Invoke-WebRequest `
    -Uri "https://raw.githubusercontent.com/yugabyte/yugabyte-db/master/sample/northwind_data.sql" `
    -OutFile "db/init/03_northwind_data.sql"
```

#### 2. Prepare the SQL File

We use PowerShell commands to read and update the downloaded file.

`Get-Content -Raw` reads the complete file as one string.

The `-replace` operator removes an outdated PostgreSQL setting that is not supported in PostgreSQL 17.

```powershell
$content = Get-Content "db/init/03_northwind_data.sql" -Raw

$content = $content -replace '(?m)^SET default_with_oids = false;\r?\n', ''

Set-Content "db/init/03_northwind_data.sql" -Value $content -Encoding utf8
```

#### 3. Load the Data into PostgreSQL

```powershell
docker compose exec -T db psql -U postgres -d northwind -v ON_ERROR_STOP=1 -f /docker-entrypoint-initdb.d/03_northwind_data.sql
```

**Result:** The sample records were inserted successfully.

### Read-Only Database Access

The project uses a dedicated PostgreSQL role:

```text
agent_readonly
```

This role follows the principle of least privilege.

**Allowed permissions:**

- Connect to the database.
- Use the public schema.
- Read database tables using `SELECT`.

**Restricted permissions:**

- `INSERT`
- `UPDATE`
- `DELETE`
- Creating or modifying database objects.
- Administrative and privileged database operations.

The role configuration is stored in:

```text
db/init/01_create_readonly_role.sh
```

**Execute the role configuration manually:**

```powershell
docker compose exec db bash /docker-entrypoint-initdb.d/01_create_readonly_role.sh
```

**Verify the role:**

```powershell
docker compose exec db psql -U agent_readonly -d northwind -c "SELECT current_user, current_database();"
```

**Verify read-only access:**

```powershell
docker compose exec db psql -U agent_readonly -d northwind -c "SELECT COUNT(*) FROM customers;"
```

An attempt to insert data should fail because the role does not have write permissions.

> **Important:** The PostgreSQL Docker image automatically executes initialization scripts when initializing a new, empty database data directory. These scripts are not automatically executed on every container restart. The manual schema, data, and role commands above are intended for cases where you need to apply those steps manually. Do not execute them repeatedly against an already initialized database. The persistent Docker volume retains the database data.

## Backend Setup

### 1. Create a Virtual Environment

From the project root:

```powershell
python -m venv backend\.venv
```

Activate it:

```powershell
.\backend\.venv\Scripts\Activate.ps1
```

### 2. Install Dependencies

```powershell
python -m pip install -r backend\requirements.txt
```

### 3. Configure Environment Variables

Create a local `.env` file from the example:

```powershell
Copy-Item .env.example .env
```

Update `.env` with your actual credentials and API keys.

## Running the Application

### Start the Database

```powershell
docker compose up -d
```

### Start the Terminal Interface

Activate the virtual environment, then run:

```powershell
python -m backend.app.cli
```

The terminal interface allows users to submit natural-language business questions.

**Example questions:**

```text
How many customers are in the database?

Which products have the highest unit prices?

What are the top five customers by number of orders?

How many orders were placed by each customer?
```

The agent uses the database tools to retrieve actual data and formulate its answers.

### FastAPI Application

The project also includes a FastAPI application with an asynchronous lifespan that manages database connection pool startup and shutdown.

The API foundation is prepared for future integration. HTTP endpoints are not part of the current milestone.

To start the application:

```powershell
uvicorn backend.app.main:app --reload
```

## SQL Safety and Query Execution

Database access is protected through multiple layers.

### 1. SQL Validation

SQLGlot parses and validates SQL statements using the PostgreSQL dialect.

The validator:

- Allows read-only queries such as `SELECT`.
- Supports set operations such as `UNION`, `INTERSECT`, and `EXCEPT`.
- Rejects write operations and database modifications.
- Rejects multiple SQL statements.
- Rejects invalid or empty SQL.
- Rejects row-locking clauses such as `FOR UPDATE`.

### 2. Read-Only Database Role

The application connects using `agent_readonly`, which does not have permission to modify database records or database structure.

### 3. Maximum Row Limit

Query results are restricted by the `MAX_ROWS` configuration.

The executor retrieves an additional row when necessary to determine whether the result was truncated.

### 4. Query Timeout

The `QUERY_TIMEOUT` configuration controls the maximum execution time for a query through PostgreSQL's statement timeout.

### 5. Safe Query Execution

Queries execute within read-only transactions, providing an additional database-level safeguard.

## Testing

The project uses Pytest for automated testing.

The test suite covers:

- Agent creation.
- Terminal interface behavior.
- Database connection lifecycle.
- Database schema retrieval.
- Database permissions.
- SQL query execution.
- Maximum row limits.
- Query timeouts and connection reuse.
- SQL validation and rejection of unsafe queries.
- Groq model integration.
- Agent tool calling.

### Run Unit Tests

From the project root:

```powershell
python -m pytest backend\tests -m "not integration" -v
```

This excludes tests marked as integration tests, which require external services or API access.

### Run Integration Tests

```powershell
python -m pytest backend\tests -m integration -v
```

Integration tests may require a running PostgreSQL database and a valid Groq API key.

### Run All Tests

```powershell
python -m pytest backend\tests -v
```