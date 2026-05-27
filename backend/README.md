# Network AI Assistant Backend

[![FastAPI](https://img.shields.io/badge/FastAPI-0.136.3-green.svg)](https://fastapi.tiangolo.com/)
[![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0.50-red.svg)](https://www.sqlalchemy.org/)
[![Pydantic](https://img.shields.io/badge/Pydantic-2.13.4-red.svg)](https://docs.pydantic.dev/)
[![Google Gen AI SDK](https://img.shields.io/badge/Google--GenAI-2.6.0-blue.svg)](https://github.com/google/generative-ai-python)

This directory contains the FastAPI-based backend for the Network AI Assistant MVP. The backend handles session authentication, rate limiting, request parsing, secure LLM intent extraction, validation, and safe query routing against a PostgreSQL database, followed by natural-language response formatting.

---

## 🔒 Security Principles

1.  **Strict SQL Injection Prevention (No Dynamic SQL)**:
    - The client's query is never appended, formatted, or interpolated directly into SQL text.
    - Instead, Gemini 3.5 Flash acts strictly as an **Intent & Parameter Extractor** in a structured schema.
    - The backend routes the extracted intent to a static, pre-written, parameterized SQLAlchemy Core `select()` query.
    - The extracted filters are parsed and validated by **Pydantic** before execution, rejecting any out-of-bounds metrics (e.g. CPU > 100%) or malicious inputs.
2.  **Least-Privilege Database Access**:
    - The backend uses three distinct database connection engines/pools:
        - **Admin Connection (`DATABASE_URL`)**: Utilized strictly for Alembic database migrations and seeding.
        - **Read-Only Connection (`DATABASE_URL_RO`)**: Utilized for standard data fetches. The SQL user `noc_readonly` only has read privileges.
        - **Audit Connection (`DATABASE_URL_AUDIT`)**: Utilized to log queries into `audit_log`. The SQL user `noc_audit` is locked down to `INSERT` operations on the `audit_log` table only.

---

## 📁 Directory Structure

```directory
backend/
├── Dockerfile                  # Slim-based docker configuration
├── pyproject.toml              # Project dependencies, Ruff configuration, Mypy, and Pytest configs
├── alembic.ini                 # Alembic configuration for migrations
├── app/
│   ├── main.py                 # FastAPI application initialization & middleware setup
│   ├── config.py               # Pydantic BaseSettings class loading environment variables
│   ├── dependencies.py         # Shared dependencies (SSO user validation, session pools, rate-limiters)
│   ├── api/                    # API Route definitions
│   │   ├── health.py           # /health - Health check endpoint
│   │   ├── intents.py          # /api/v1/intents - Fetches whitelisted query intents details
│   │   └── query.py            # /api/v1/query - Main query orchestrator endpoint
│   ├── auth/
│   │   └── middleware.py       # JWT corporate SSO validator with an X-API-Key fallback
│   ├── db/
│   │   ├── models.py           # SQLAlchemy metadata tables (7 schemas) & indexes definition
│   │   ├── session.py          # Session managers for the 3 distinct connection pools
│   │   └── seed.py             # Database seed code to populate 50 devices & thousands of metrics
│   ├── llm/
│   │   ├── client.py           # Google Gen AI client initializer
│   │   ├── prompts.py          # System prompts for intent extraction & Markdown response formatting
│   │   ├── intent_extractor.py # Gemini Call 1 wrapper (JSON intent extraction)
│   │   └── response_formatter.py # Gemini Call 2 wrapper (Markdown formatter)
│   └── query/
│       ├── executor.py         # Asynchronous query execution with timeouts
│       ├── intent_validator.py # Pydantic schemas validating filters & checking constraints
│       ├── sql_builder.py      # Binds validated parameters to static SQLAlchemy statements
│       ├── sql_templates.py    # Whitelisted, static SQLAlchemy Core query definitions
│       └── orchestrator.py     # Pipeline coordinator (Extract -> Validate -> Build -> Exec -> Format -> Audit)
└── tests/                      # Testing directory
    ├── test_intent_validation.py # Validates Pydantic constraints & out-of-scope filters
    ├── test_sql_builder.py       # Validates parameterized query compilers
    └── test_query_api.py         # Full integration tests utilizing mock LLM responses
```

---

## ⚙️ Configuration Variables

The application is configured using environment variables defined in Pydantic BaseSettings ([config.py](file:///d:/Task/NOC/backend/app/config.py)):

| Variable | Default Value | Description |
| :--- | :--- | :--- |
| `DATABASE_URL` | `postgresql+asyncpg://postgres:admin_password_here@db:5432/network_noc` | Administrative database connection string. |
| `DATABASE_URL_RO` | `postgresql+asyncpg://noc_readonly:readonly_password_here@db:5432/network_noc` | Read-only connection string for querying telemetry. |
| `DATABASE_URL_AUDIT` | `postgresql+asyncpg://noc_audit:audit_password_here@db:5432/network_noc` | Connection string restricted to writing to `audit_log`. |
| `GEMINI_API_KEY` | *None (Required)* | Developer API Key from Google AI Studio. |
| `JWT_SECRET` | `noc_secret_signing_key_default_123` | Signing secret used to decrypt/verify JWT auth tokens. |
| `JWT_ALGORITHM` | `HS256` | Token encryption algorithm. |
| `X_API_KEY` | `noc-dev-secret-key-12345` | Fallback developer API key header verification key. |
| `RATE_LIMIT_PER_MINUTE` | `10` | Rate limiter threshold for user API requests. |
| `QUERY_TIMEOUT_SECONDS` | `5.0` | Execution timeout limit for database queries. |

---

## 🚀 Setup & Execution

Ensure your environment variables are configured in `.env` (refer to `.env.example` in the root).

### Running Locally (With Virtual Environment)
1.  **Initialize Virtualenv**:
    ```bash
    python -m venv .venv
    # Windows:
    .venv\Scripts\activate
    # macOS/Linux:
    source .venv/bin/activate
    ```
2.  **Install Dependencies**:
    ```bash
    pip install -r ../req.txt
    ```
3.  **Run Database Seed Code** (Checks for tables, creates roles, and inserts mock telemetry data):
    ```bash
    python -m app.db.seed
    ```
4.  **Start Uvicorn Server**:
    ```bash
    uvicorn app.main:app --reload --port 8000
    ```

API docs will be interactive and accessible at `http://localhost:8000/docs`.

---

## 🧪 Testing

The backend includes a comprehensive unit testing suite using **Pytest**:

```bash
# Execute within the backend directory:
pytest tests/ -v
```

### Test Suite Structure
*   **[test_intent_validation.py](file:///d:/Task/NOC/backend/tests/test_intent_validation.py)**:
    - Asserts that valid inputs map properly to intents.
    - Confirms that out-of-scope requests or values that violate constraints (e.g. CPU > 100%, negative limits, SQL keywords in text parameters) trigger a validation exception or map to `out_of_scope = True`.
*   **[test_sql_builder.py](file:///d:/Task/NOC/backend/tests/test_sql_builder.py)**:
    - Tests parameter injection safety.
    - Asserts that compiled SQLAlchemy select queries produce valid parameterized SQL rather than dynamically interpolated text strings.
*   **[test_query_api.py](file:///d:/Task/NOC/backend/tests/test_query_api.py)**:
    - Tests the REST controller endpoint `POST /api/v1/query`.
    - Mocks the Gemini LLM endpoints to test the full orchestrator sequence from input parsing, verification, DB routing, to auditing logs.
