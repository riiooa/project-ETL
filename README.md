# 📚 Project ETL – Book Data Pipeline with Apache Airflow

This project is a simple **ETL (Extract, Transform, Load)** pipeline that fetches book data from the public [Open Library](https://openlibrary.org/) API, cleans the data, and loads it into a PostgreSQL database. The pipeline is orchestrated and managed using **Apache Airflow**.

---

## 🏗️ Pipeline Architecture

```
Open Library API
      │
      ▼
[Task 1] extract_cleaning_data
  - Fetch data from Open Library API
  - Filter & clean top 10 books
  - Push to Airflow XCom
      │
      ▼
[Task 2] create_table
  - Create `books` table in PostgreSQL (if not exists)
      │
      ▼
[Task 3] insert_data
  - Pull data from XCom
  - Insert into PostgreSQL table
```

---

## 📁 Project Structure

```
project-etl/
├── airflow/
│   ├── dags/
│   │   ├── dag_etl.py              # Main Airflow DAG definition
│   │   └── files/
│   │       └── create_table.sql    # SQL script to create the books table
│   ├── airflow.cfg                 # Airflow configuration
│   └── logs/                       # DAG execution logs
├── extract_and_cleaning_data.py    # Standalone script for testing extraction
├── compose.yml                     # Docker Compose (Airflow + PostgreSQL)
└── myvenv/                         # Python virtual environment
```

---

## ⚙️ Tech Stack

| Technology | Version | Purpose |
|---|---|---|
| Apache Airflow | 2.9.2 | Pipeline orchestration / task scheduler |
| PostgreSQL | 13 | Book data storage |
| Docker Compose | v3 | Service containerization |
| Python | 3.12 | Primary programming language |
| Requests | 2.31.0 | HTTP client for API calls |

---

## 🔄 DAG Details

**DAG ID:** `dag_project_de_etl_v04`

| Task ID | Operator | Description |
|---|---|---|
| `extract_cleaning_data` | `PythonOperator` | Fetches book data from the Open Library API, retrieves the top 10 results with fields: `title`, `author_name`, `first_publish_year` |
| `create_table` | `PostgresOperator` | Executes SQL to create the `books` table in PostgreSQL |
| `insert_data` | `PythonOperator` | Pulls book data from XCom and inserts it into PostgreSQL, handling duplicates with `ON CONFLICT DO NOTHING` |

**Task flow:** `extract_cleaning_data` → `create_table` → `insert_data`

---

## 🗄️ Database Schema

```sql
CREATE TABLE IF NOT EXISTS books (
    id                 SERIAL PRIMARY KEY,
    title              TEXT UNIQUE,
    author_name        TEXT,
    first_publish_year INT
);
```

---

## 🚀 Getting Started

### Prerequisites
- [Docker](https://www.docker.com/) and Docker Compose installed
- Port `8080` (Airflow UI) and `5432` (PostgreSQL) available

### Steps

**1. Clone the repository**
```bash
git clone <repository-url>
cd project-etl
```

**2. Start services with Docker Compose**
```bash
docker compose up -d
```

This will spin up two containers:
- **airflow** – Airflow standalone on port `8080`
- **postgres** – PostgreSQL database on port `5432`

**3. Access Airflow Web UI**

Open your browser and go to: `http://localhost:8080`

> Default Airflow standalone credentials are stored in `airflow/standalone_admin_password.txt`

**4. Add a PostgreSQL connection in Airflow**

In the Airflow UI, go to **Admin → Connections** and create a new connection:

| Field | Value |
|---|---|
| Connection ID | `books_connection` |
| Connection Type | `Postgres` |
| Host | `postgres` |
| Database | `airflow` |
| Username | `airflow` |
| Password | `airflow` |
| Port | `5432` |

**5. Enable and trigger the DAG**

Find the DAG named `dag_project_de_etl_v04` in the Airflow UI, toggle it on, then click **Trigger DAG**.

---

## 🧪 Standalone Testing (without Airflow)

To test the data extraction process locally:

```bash
# Activate virtual environment (Windows)
myvenv\Scripts\activate

# Run the script
python extract_and_cleaning_data.py
```

This script will print the top 10 "Data Engineering" books from the Open Library API directly to the terminal.

---

## 📡 Data Source

- **API:** [Open Library Search API](https://openlibrary.org/developers/api)
- **Query:** `"Data Engineering"`
- **Endpoint:** `https://openlibrary.org/search.json?q=Data+Engineering`
- **Fields used:** `title`, `author_name`, `first_publish_year`

---

## 📝 Notes

- The DAG is configured with `schedule_interval=None`, meaning it only runs when triggered manually.
- If a book with the same title already exists in the database, the record will be skipped (`ON CONFLICT DO NOTHING`).
- The virtual environment (`myvenv/`) already includes the `requests` library and its dependencies.

---

## 👤 Author

**Rio Al Fandi** – Data Engineer  
DAG Owner: `rio`
