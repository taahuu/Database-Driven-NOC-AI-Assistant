# Network AI Assistant MVP

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)
[![Python Version](https://img.shields.io/badge/Python-3.11-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.136.3-green.svg)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-18-blue.svg)](https://react.dev/)
[![Docker](https://img.shields.io/badge/Docker-Compose-blue.svg)](https://www.docker.com/)

An internal, production-grade, secure chat interface for Network Operations Center (NOC) teams to query database-driven network telemetry, inventory, alerts, and package details. Powered by **Gemini 3.5 Flash** using the **Google Gen AI SDK**.

---

## 📖 Project Overview

Network Operations Center (NOC) teams need real-time, read-only access to network data. Writing raw SQL is error-prone, and granting direct database access is a security risk. Letting an LLM execute dynamic SQL or write its own queries introduces severe security threats like SQL injection and hallucinated tables.

The **Network AI Assistant** solves this by using a **secure, parameter-validated, two-call LLM pipeline**. Instead of generating SQL, the LLM extracts the user's intent and parameters into a structured schema. The backend validates these filters using Pydantic and executes pre-defined, parameterized SQLAlchemy Core queries. This database-driven flow ensures database operations are 100% safe, fast, and fully auditable.

---

## 🔒 Security Architecture

### 1. Two-Call LLM Pipeline & Routing
The application guarantees SQL injection safety by completely avoiding dynamic SQL generation. It executes the following pipeline:

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant FE as React Frontend
    participant BE as FastAPI Backend
    participant Gemini as Gemini 3.5 Flash
    participant DB as PostgreSQL
 
    User->>FE: Ask: "Show down routers"
    FE->>BE: POST /api/v1/query (User Question + JWT/API Key)
    Note over BE: Validate User Session & Rate Limits
    BE->>Gemini: LLM Call 1: Extract Intent & Filters (temperature=0)
    Gemini-->>BE: Returns Structured JSON (e.g., Intent: device_status, status: "down")
    Note over BE: Validate Intent Filters using Pydantic<br/>(Short-circuits if out-of-bounds or malicious)
    BE->>DB: Execute Parameterized static SQL (noc_readonly connection)
    DB-->>BE: Returns raw rows
    BE->>Gemini: LLM Call 2: Synthesize raw rows + original question
    Gemini-->>BE: Returns clean, friendly Markdown response
    BE->>DB: Write to audit_log (noc_audit connection)
    BE-->>FE: Return Markdown + Raw DB rows JSON + Latency stats
    FE->>User: Display Chat bubble + Interactive Data Grid
```

*   **Call 1 (Intent Extraction)**: Takes the user's query and maps it to a strict Pydantic schema representing whitelisted intents (e.g. `device_inventory`, `ping_issues`, `network_metrics`).
*   **Filter Validation**: Pydantic models validate constraints (e.g., preventing CPU threshold limits > 100%, sanitizing inputs).
*   **Static Query Building**: Backend maps the validated intent to a static, pre-written parameterized SQLAlchemy Core query.
*   **Call 2 (Response Formatting)**: Formats the raw DB query output and original question into a user-friendly Markdown response.

### 2. Multi-Role Database Security (Least Privilege)
The database enforces three distinct user roles to isolate operations:

| Role Name | Scope / Permissions | Usage in Project |
| :--- | :--- | :--- |
| **`postgres`** (Admin) | Owner / Full read-write privileges | Running Alembic migrations and database seeding. |
| **`noc_readonly`** | `SELECT` privileges only on all schema tables | Executing user queries via backend API requests. |
| **`noc_audit`** | `INSERT` privileges strictly limited to `audit_log` table | Recording query audit logs. |

---

## 📁 Repository Structure

```directory
NOC/
├── .env.example              # Template for system environment variables
├── docker-compose.yml        # Multi-container orchestration (DB, backend, frontend)
├── req.txt                   # Frozen python dependencies for local development
├── implementation_plan.md    # Reference implementation plan
│
├── backend/                  # FastAPI Web Application
│   ├── Dockerfile
│   ├── pyproject.toml        # Declarative python config (ruff, mypy, pytest)
│   ├── alembic.ini           # Alembic database migrations config
│   ├── app/
│   │   ├── main.py           # Application entrypoint & middleware registrations
│   │   ├── config.py         # Pydantic BaseSettings config parser
│   │   ├── dependencies.py   # FastAPI dependency injections (auth, sessions, rate limits)
│   │   ├── api/              # Route controllers (health, query, intents metadata, REST endpoints)
│   │   ├── auth/             # JWT SSO validation & fallback API Key middleware
│   │   ├── db/               # SQLAlchemy metadata, database repository, seeding, session managers
│   │   ├── llm/              # Google Gen AI client wrapper, intent extraction & formatting
│   │   └── query/            # Validation, static SQL templates, execution engine, orchestrator
│   └── tests/                # Unit test suites (Pytest)
│
├── frontend/                 # React Single Page App (SPA)
│   ├── Dockerfile
│   ├── package.json          # Project details & npm script configuration
│   ├── tailwind.config.js    # Styling design system config
│   ├── vite.config.js        # Bundling server settings and dev proxy
│   └── src/
│       ├── main.jsx          # React app mount point
│       ├── App.jsx           # App layout container, theme controls, and API auth context
│       ├── index.css         # Styling directives and visual dashboard design
│       └── components/       # UI Components (Header, Messages, suggested prompts, data tables)
```

---

## 📊 Database Schema

The database contains **6 tables** modeling the NOC environment:

```mermaid
erDiagram
    devices ||--o{ packages : "installed"
    devices ||--o{ ping_issues : "monitored"
    devices ||--o{ network_metrics : "recorded"
    devices ||--o{ alerts : "raised"

    devices {
        int device_id PK
        string hostname UK
        string ip_address
        string device_type
        string vendor
        string model
        string location
        string status
        datetime last_seen
        datetime created_at
        datetime updated_at
    }

    packages {
        int package_id PK
        int device_id FK
        string package_name
        string package_type
        string version
        string status
        boolean issue_detected
        text issue_description
        datetime last_checked
        datetime created_at
        datetime updated_at
    }

    ping_issues {
        int ping_id PK
        int device_id FK
        string ip_address
        string ping_status
        numeric latency_ms
        numeric packet_loss_percentage
        string issue_type
        text issue_description
        datetime checked_at
    }

    network_metrics {
        int metric_id PK
        int device_id FK
        numeric cpu_usage
        numeric memory_usage
        numeric bandwidth_usage
        bigint uptime
        numeric temperature
        datetime recorded_at
    }

    alerts {
        int alert_id PK
        int device_id FK
        string alert_type
        string severity
        text message
        boolean is_active
        datetime created_at
        datetime resolved_at
    }

    audit_log {
        int audit_id PK
        text user_question
        string detected_intent
        json filters_used
        text response_summary
        int row_count
        datetime created_at
        string user_id
    }
```

---

## ⚡ Quickstart (Running with Docker)

### 📋 Prerequisites
- **Docker & Docker Compose** installed.
- **Google Gemini API Key** (obtain from [Google AI Studio](https://aistudio.google.com/)).

### 🔧 Configuration
1.  Copy the environment template:
    ```bash
    cp .env.example .env
    ```
2.  Open `.env` and fill in your Gemini API key:
    ```env
    GEMINI_API_KEY=your_actual_gemini_api_key
    ```

### 🚀 Running the System
Start the services in the background:
```bash
docker compose up --build -d
```

This coordinates and runs three containers:
1.  **`noc_db`**: Postgres database. Automatically runs seeding code on startup to provision roles, configure tables, and seed **50 devices (including router R1), packages, ping records, and telemetry alerts**.
2.  **`noc_backend`**: Uvicorn running the FastAPI web app on port `8000`.
3.  **`noc_frontend`**: Nginx serving the React SPA on port `80`.

To monitor startup status:
```bash
docker compose logs -f
```

---

## 🛠️ Local Development (Without Docker)

### Backend Setup
1.  Navigate to the backend folder:
    ```bash
    cd backend
    ```
2.  Create and activate virtual environment:
    ```bash
    python -m venv .venv
    # Windows:
    .venv\Scripts\activate
    # macOS/Linux:
    source .venv/bin/activate
    ```
3.  Install development requirements:
    ```bash
    pip install -r ../req.txt
    ```
4.  Configure local environment variables. Add them to your environment or create a `.env` in `backend/`:
    ```env
    DATABASE_URL=postgresql+asyncpg://postgres:admin_password_here@localhost:5432/network_noc
    DATABASE_URL_RO=postgresql+asyncpg://noc_readonly:readonly_password_here@localhost:5432/network_noc
    DATABASE_URL_AUDIT=postgresql+asyncpg://noc_audit:audit_password_here@localhost:5432/network_noc
    GEMINI_API_KEY=your_gemini_api_key
    ```
5.  Run database migrations:
    ```bash
    .venv\Scripts\alembic.exe upgrade head
    ```
6.  Seed the database:
    ```bash
    python -m app.db.seed
    ```
7.  Start the FastAPI server:
    ```bash
    uvicorn app.main:app --reload --port 8000
    ```

### Frontend Setup
1.  Navigate to the frontend folder:
    ```bash
    cd frontend
    ```
2.  Install packages:
    ```bash
    npm install
    ```
3.  Start Vite development server:
    ```bash
    npm run dev
    ```
    The frontend will run on `http://localhost:5173`. Vite is pre-configured to proxy API requests from `http://localhost:5173/api/` to `http://localhost:8000`.

---

## 🧪 Testing

### Running Backend Unit Tests
The test suite validates intent mappings, filters, safe query building, and new REST endpoints using **Pytest**:

```bash
cd backend
# Make sure virtualenv is active and backend is installed:
pytest tests/ -v
```

This runs:
- `test_intent_validation.py`: Verifies Pydantic intent schema checks and out-of-scope filters.
- `test_sql_builder.py`: Verifies that SQLAlchemy Core queries compile properly and map parameters safely.
- `test_query_api.py`: Integrates and tests the full query pipeline with LLM mocks.
- `test_endpoints.py`: Verifies health and individual REST endpoint operations.

---

## 🧩 Whitelisted Intents

The assistant supports a defined set of 9 user intents:

1.  **`device_inventory`**: Find inventory lists, search by vendor/type/status/site.
2.  **`device_status`**: Fetch specific device status, vendor info, hardware model.
3.  **`package_status`**: Check status and versions of packages on devices.
4.  **`package_issues`**: Fetch packages that have active issues (`issue_detected = true`).
5.  **`ping_status`**: Check latency, packet loss, and ping health metrics.
6.  **`ping_issues`**: Audit packet loss, latency spikes, or offline checks.
7.  **`network_metrics`**: Check recorded performance metrics (CPU, Memory, Bandwidth, Uptime).
8.  **`active_alerts`**: Retrieve critical/warning active alerts.
9.  **`alert_summary`**: Summarize alert counts by severity level.

---

## 📝 License
Distributed under the MIT License. See `LICENSE` for details.
