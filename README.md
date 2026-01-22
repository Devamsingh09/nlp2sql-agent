```md
# NLP → SQL Agent (FastAPI + LangChain + LangGraph + Gemini 2.5 Flash)

An AI-powered backend service that converts **natural language questions** into **safe SQL SELECT queries** and returns answers from an **EdTech** database.

This project satisfies the assignment requirements:
- SQLite DB with required tables + seeded data
- FastAPI backend with `POST /query` and `GET /stats`
- NLP-to-SQL using an LLM (Gemini 2.5 Flash)
- Only **SELECT** queries allowed (no DELETE/DROP/UPDATE)
- Safe SQL execution with error handling
- Basic unit tests using pytest
- Dockerfile + Kubernetes Pod YAML
- Documentation + examples

---

## Tech Stack
- **Python**
- **FastAPI**
- **SQLite** (SQLAlchemy)
- **LangChain + LangGraph**
- **Gemini 2.5 Flash** via `ChatGoogleGenerativeAI`
- **pytest**
- Docker + Kubernetes YAML (provided)

---

## Project Structure

```

nl_to_sql/
app/
**init**.py
main.py          # FastAPI routes: /query, /stats
agent.py         # LangGraph workflow (generate → validate → execute + retry)
db.py            # SQLAlchemy engine + safe query functions
seed.py          # Create tables + seed students/courses/enrollments
schemas.py       # Pydantic request/response models
stats.py         # In-memory analytics store
config.py        # Env config (API key, DB URL, limits)
tests/
**init**.py
conftest.py      # loads .env for tests
test_nlp2sql.py
test_api.py
screenshots/       # Swagger/test screenshots (proof)
Dockerfile
k8s-pod.yaml
requirements.txt
pytest.ini
.gitignore
.env.example
README.md

````

---

## Database Schema

Tables:
- `students(id, name, grade, created_at)`
- `courses(id, name, category)`
- `enrollments(id, student_id, course_id, enrolled_at)`

Seeded minimum:
- 10 students
- 5 courses
- 20 enrollments

The DB is auto-created and seeded on first run.

---

## Setup (Local)

### 1) Create virtual environment (recommended)
**Windows PowerShell**
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
````

### 2) Install dependencies

```powershell
pip install -r requirements.txt
```

### 3) Configure environment variables

Copy the example env:

```powershell
copy .env.example .env
```

Edit `.env` and add your API key:

```env
GOOGLE_API_KEY=your_key_here
DB_URL=sqlite:///./edtech.db
MAX_RETRIES=3
MAX_ROWS=50
```

> **Important:** Do NOT commit `.env` to GitHub (it contains secrets).
> The repo includes `.env.example` only.

---

## Run the API

```powershell
uvicorn app.main:app --reload
```

Open Swagger UI:

* `http://127.0.0.1:8000/docs`

---

## API Endpoints

### 1) POST `/query`

Converts question → SQL → executes SQL → returns answer.

**Request**

```json
{
  "question": "How many students enrolled in Python courses in 2024?"
}
```

**Response**

```json
{
  "question": "...",
  "sql": "SELECT ...",
  "result": [{ "...": "..." }],
  "execution_time_ms": 123.45,
  "retries": 0,
  "error": null
}
```

### 2) GET `/stats`

Returns analytics:

* total queries served
* common keywords
* slowest query

**Response**

```json
{
  "total_queries": 12,
  "common_keywords": [
    { "keyword": "students", "count": 5 }
  ],
  "slowest_query": {
    "question": "...",
    "sql": "...",
    "time_ms": 2056.12
  }
}
```

---

## NLP → SQL Approach (Core Logic)

Implemented using **LangGraph** with a 3-stage pipeline:

1. **SQL Generation Node**

   * Uses Gemini 2.5 Flash to convert the natural language question into SQL.
   * Prompt includes database schema and strict rules (SELECT only).

2. **Validation Node**

   * Ensures query starts with `SELECT`
   * Blocks unsafe keywords: `DELETE`, `DROP`, `UPDATE`, `INSERT`, etc.
   * Performs a dry-run parse check using `EXPLAIN QUERY PLAN` (SQLite) to catch invalid SQL.

3. **Execution Node**

   * Executes the validated SQL safely using SQLAlchemy.
   * Returns results as JSON.

### Regeneration Loop

If validation fails or SQL errors, the agent retries (up to `MAX_RETRIES`) by regenerating SQL using the error feedback.

---

## Example Questions (Manual Tests)

1. `How many total enrollments happened in 2024?`
2. `List the names of students who enrolled in Machine Learning.`
3. `Show top 3 courses with the highest enrollments, with course name and enrollment count.`

(Proof screenshots are available in the `screenshots/` folder.)

---

## Running Tests

```powershell
pytest -q
```

Expected:

* `2 passed`

---

## Docker (Provided)

### Build

```powershell
docker build -t nlp2sql-agent .
```

### Run

```powershell
docker run --rm -p 8000:8000 --env-file ".\.env" nlp2sql-agent
```

Then open:

* `http://127.0.0.1:8000/docs`

> Note: Docker Desktop must be running to execute these commands locally.

---

## Kubernetes (Provided)

A Pod manifest is included:

* `k8s-pod.yaml`
  Includes resource requests/limits.

Apply (example):

```bash
kubectl apply -f k8s-pod.yaml
```

---

## Limitations

* **SQLite** is used for simplicity; cloud deployments may need Postgres for persistence.
* Output quality depends on LLM correctness; validation reduces unsafe/invalid queries.
* Schema changes require updating the prompt/schema context.
* Designed for **SELECT-only** queries by requirement.

---

## Notes on Security

* The service blocks non-SELECT queries.
* `.env` is ignored via `.gitignore` (secrets are not committed).
* For production, add authentication, rate limiting, and stronger SQL sandboxing.

---

```
::contentReference[oaicite:0]{index=0}
```
