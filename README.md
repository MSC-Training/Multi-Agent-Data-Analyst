# Multi-Agent Data Analyst Orchestrator

## Project Overview

An AI-powered data analyst system that allows users to ask business questions in natural language. The system aims to make data analysis easier by using specialized AI agents to explore structured data, analyze results, and generate visualizations.

## Current Project Structure

```text
Data Analyst/
│
├── db/
│   └── init/
│       ├── 01_create_readonly_role.sh
│       ├── 02_northwind_schema.sql
│       └── 03_northwind_data.sql
│
├── docker-compose.yml
├── .gitignore
├── .env
└── README.md
```

**File descriptions:**

| File | Responsibility |
|---|---|
| `docker-compose.yml` | Configures and runs the PostgreSQL container. |
| `.env` | Stores database passwords and environment variables. |
| `.gitignore` | Prevents sensitive and unnecessary files from being committed. |
| `01_create_readonly_role.sh` | Creates and configures the read-only database role. |
| `02_northwind_schema.sql` | Creates the Northwind database tables and relationships. |
| `03_northwind_data.sql` | Inserts the Northwind sample data. |
| `README.md` | Documents the project setup and progress. |

> The `.env` file is excluded from Git and must not be committed.

---

## 1. Database Initialization

### PostgreSQL with Docker Compose

We use Docker Compose to run PostgreSQL 17 inside a container.

**Configuration:**

| Setting | Value |
|---|---|
| Database image | `postgres:17` |
| Database name | `northwind` |
| Database user | `postgres` |
| Host port | `5433` |
| Container port | `5432` |
| Container service | `db` |
| Persistent volume | `pgdata` |

**Why Docker Compose?**

- Provides a consistent database environment.
- Keeps PostgreSQL isolated from the local machine.
- Uses a persistent Docker volume to preserve database data.
- Makes it easier to start and manage the database.

**Start the database:**

```powershell
docker compose up -d
```

**Check container status:**

```powershell
docker compose ps
```

---

## 2. Database Schema

We use the Northwind sample database, which contains 14 related tables.

The schema is stored separately in:

`db/init/02_northwind_schema.sql`

**Load the schema:**

```powershell
docker compose exec -T db psql -U postgres -d northwind -v ON_ERROR_STOP=1 -f /docker-entrypoint-initdb.d/02_northwind_schema.sql
```

**List database tables:**

```powershell
docker compose exec db psql -U postgres -d northwind -c "\dt"
```

**Created tables:**

1. categories
2. customer_customer_demo
3. customer_demographics
4. customers
5. employee_territories
6. employees
7. order_details
8. orders
9. products
10. region
11. shippers
12. suppliers
13. territories
14. us_states

**Result:** All 14 tables were created successfully.

---

## 3. Northwind Sample Data

After creating the schema, we loaded the Northwind sample dataset.

**Data source:**

[YugabyteDB – Northwind Sample Database](https://github.com/yugabyte/yugabyte-db/wiki/Northwind-Sample-Database)

The SQL data file was downloaded from:

```text
https://raw.githubusercontent.com/yugabyte/yugabyte-db/master/sample/northwind_data.sql
```

### Download the dataset

We used PowerShell `Invoke-WebRequest` to download the SQL file:

```powershell
Invoke-WebRequest `
  -Uri "https://raw.githubusercontent.com/yugabyte/yugabyte-db/master/sample/northwind_data.sql" `
  -OutFile "db/init/03_northwind_data.sql"
```

### Prepare the SQL file

We used PowerShell commands to read and update the downloaded file.

`Get-Content -Raw` reads the complete file as one string.

The `-replace` operator removes an outdated PostgreSQL setting that is not supported in PostgreSQL 17.

```powershell
$content = Get-Content "db/init/03_northwind_data.sql" -Raw

$content = $content -replace '(?m)^SET default_with_oids = false;\r?\n', ''

Set-Content "db/init/03_northwind_data.sql" -Value $content -Encoding utf8
```

### Load the data into PostgreSQL

```powershell
docker compose exec -T db psql -U postgres -d northwind -v ON_ERROR_STOP=1 -f /docker-entrypoint-initdb.d/03_northwind_data.sql
```

**Result:** The sample records were inserted successfully.

---

## 4. Read-Only Database Access

AI agents should be able to read business data without modifying the database.

To achieve this, we created a dedicated PostgreSQL role:

`agent_readonly`

The configuration is stored in:

`db/init/01_create_readonly_role.sh`

### Permissions

The role has the following permissions:

- Can connect to the `northwind` database.
- Can access the `public` schema.
- Can execute `SELECT` queries on existing tables.
- Cannot insert, update, or delete records.
- Cannot create tables or perform administrative operations.

We also configured default privileges to grant `SELECT` access to future tables created by the `postgres` role.

### Execute the role configuration

```powershell
docker compose exec db bash /docker-entrypoint-initdb.d/01_create_readonly_role.sh
```

### Verify the role

```powershell
docker compose exec db psql -U agent_readonly -d northwind -c "SELECT current_user, current_database();"
```

---

## 5. Database Verification

We performed database tests to verify that the schema, sample data, and read-only permissions work correctly.

### Verify sample data

The following queries were used to check the number of records in important tables:

```sql
SELECT 'customers' AS table_name, COUNT(*) FROM customers
UNION ALL
SELECT 'orders', COUNT(*) FROM orders
UNION ALL
SELECT 'products', COUNT(*) FROM products
UNION ALL
SELECT 'employees', COUNT(*) FROM employees
UNION ALL
SELECT 'suppliers', COUNT(*) FROM suppliers
UNION ALL
SELECT 'categories', COUNT(*) FROM categories
UNION ALL
SELECT 'order_details', COUNT(*) FROM order_details;
```

**Verified records:**

| Table | Records |
|---|---:|
| Customers | 91 |
| Orders | 830 |
| Products | 77 |
| Employees | 9 |
| Suppliers | 29 |
| Categories | 8 |
| Order Details | 2,155 |

### Verify read-only access

**Test 1 – Read data:**

```powershell
docker compose exec db psql -U agent_readonly -d northwind -c "SELECT COUNT(*) FROM customers;"
```

Result: Successfully returned 91 customers.

**Test 2 – Attempt to insert data:**

```powershell
docker compose exec db psql -U agent_readonly -d northwind -c "INSERT INTO customers DEFAULT VALUES;"
```

Result:

```text
ERROR: permission denied for table customers
```

This is the expected behavior. The database prevents the read-only role from inserting records.

---

## 6. Current Implementation Status

The following components have been implemented and verified:

- [x] PostgreSQL 17 setup with Docker Compose.
- [x] Persistent database storage.
- [x] Northwind database creation.
- [x] Database schema with 14 tables.
- [x] Northwind sample data loaded.
- [x] Dedicated read-only database role.
- [x] Database connection verification.
- [x] Sample data verification.
- [x] Read-only permission verification.
- [x] Insert operation blocked for the read-only role.

**Current status:** Database initialization, sample data loading, and read-only database access have been completed and tested.