# Implementation Plan - Network AI Assistant MVP

This plan outlines the design and development steps to implement the "Network AI Assistant" MVP, an internal chatbot for a Network Operations Center (NOC) team that translates natural language queries into real-time network data insights safely and auditably without executing dynamic SQL.

## User Review Required

> [!IMPORTANT]
> **No Dynamic SQL**: The LLM will perform Intent Extraction (Call 1) to return structured JSON. The backend will map this intent to a predefined, static, parameterized SQLAlchemy Core query. The LLM will then format the raw DB query output into a markdown response (Call 2).
> This guarantees SQL injection safety and prevents hallucinated queries.

> [!NOTE]
> **Database Credentials & Roles**:
> We will configure three connections:
> 1. Administrative (`DATABASE_URL`): For migrations and database seeding.
> 2. Read-Only Query (`DATABASE_URL_RO`): For general data fetching queries.
> 3. Audit Logging (`DATABASE_URL_AUDIT`): Strictly limited to `INSERT` operations on the `audit_log` table.
> In our Docker Compose environment, these roles and permissions will be configured automatically upon database initialization.

## Proposed Changes

We will implement the complete project structure as specified. Below is the file outline grouped by component:

### Root Configurations
* [NEW] [docker-compose.yml](file:///d:/Task/NOC/docker-compose.yml): Orchestrates the FastAPI backend, React frontend (via Nginx), and PostgreSQL database containers.
* [NEW] [.env.example](file:///d:/Task/NOC/.env.example): Reference configuration file for environments variables (database credentials, Gemini API key, JWT secrets, etc.).
* [NEW] [README.md](file:///d:/Task/NOC/README.md): Setup and usage instructions.

---

### Backend
The backend is a FastAPI application structured with strict typing and modules for query parsing, database interaction, and Gemini LLM calls.

* [NEW] [Dockerfile](file:///d:/Task/NOC/backend/Dockerfile): Backend build instruction using python:3.11-slim.
* [NEW] [pyproject.toml](file:///d:/Task/NOC/backend/pyproject.toml): Declares dependencies including FastAPI, SQLAlchemy, asyncpg, Pydantic, google-genai, Pytest, Ruff, and Mypy.
* [NEW] [alembic.ini](file:///d:/Task/NOC/backend/alembic.ini): Database migration configuration.

#### App Core & Config
* [NEW] [config.py](file:///d:/Task/NOC/backend/app/config.py): Configuration parsing using Pydantic BaseSettings.
* [NEW] [main.py](file:///d:/Task/NOC/backend/app/main.py): FastAPI app initialization, middleware registration (CORS, rate limiting, logging), and router mounting.
* [NEW] [dependencies.py](file:///d:/Task/NOC/backend/app/dependencies.py): Shared dependencies (DB sessions, current user, rate limiting).

#### Auth
* [NEW] [middleware.py](file:///d:/Task/NOC/backend/app/auth/middleware.py): Handles JWT verification with corporation SSO patterns, and checks for an fallback `X-API-Key` header for local development / API testing.

#### DB Layer
* [NEW] [models.py](file:///d:/Task/NOC/backend/app/db/models.py): Defines SQLAlchemy Core Table Metadata for the 7 schemas (`locations`, `devices`, `interfaces`, `device_metrics`, `config_changes`, `alerts`, `audit_log`) and includes necessary database indexes.
* [NEW] [session.py](file:///d:/Task/NOC/backend/app/db/session.py): Manages session engines and pools (Admin/Migration pool, Read-Only pool, Audit-Insert-Only pool).
* [NEW] [seed.py](file:///d:/Task/NOC/backend/app/db/seed.py): Mock database seeder code that populates exactly 50 devices, 4 locations, and hundreds of corresponding interfaces, alerts, metrics, and config changes.

#### LLM Layer
* [NEW] [client.py](file:///d:/Task/NOC/backend/app/llm/client.py): Initializes the Google Gen AI client with the Gemini API key.
* [NEW] [prompts.py](file:///d:/Task/NOC/backend/app/llm/prompts.py): System prompts for Call 1 (structured JSON extraction with strict schemas) and Call 2 (raw row markdown formatting).
* [NEW] [intent_extractor.py](file:///d:/Task/NOC/backend/app/llm/intent_extractor.py): Executes Call 1 against Gemini using structured outputs with `response_mime_type="application/json"` and temperature `0.0`.
* [NEW] [response_formatter.py](file:///d:/Task/NOC/backend/app/llm/response_formatter.py): Executes Call 2 against Gemini to turn raw sql results + original question into clean, conversational Markdown text.

#### Query Orchestration Layer
* [NEW] [intent_validator.py](file:///d:/Task/NOC/backend/app/query/intent_validator.py): Declares Pydantic models for intent validation. Validates filters and raises exceptions or short-circuits to "sorry, I can only help with network stuff" if validation fails or `out_of_scope` is identified.
* [NEW] [sql_templates.py](file:///d:/Task/NOC/backend/app/query/sql_templates.py): Static, parameterized SQLAlchemy Core select statements matching the whitelisted intents.
* [NEW] [sql_builder.py](file:///d:/Task/NOC/backend/app/query/sql_builder.py): Binds validated filters safely to the appropriate static SQLAlchemy select query.
* [NEW] [executor.py](file:///d:/Task/NOC/backend/app/query/executor.py): Executes SQLAlchemy select statements via the read-only session pool, logs execution details, and handles the query timeouts.
* [NEW] [orchestrator.py](file:///d:/Task/NOC/backend/app/query/orchestrator.py): Coordinates the pipeline steps: Call 1 -> Validation -> Query building -> Database execution (via read-only role) -> Call 2 -> Audit logging (via audit role) -> Response.

#### API Routes
* [NEW] [query.py](file:///d:/Task/NOC/backend/app/api/query.py): Query endpoint `POST /api/v1/query`.
* [NEW] [health.py](file:///d:/Task/NOC/backend/app/api/health.py): Health check.
* [NEW] [intents.py](file:///d:/Task/NOC/backend/app/api/intents.py): Endpoint to fetch the list of whitelisted intents and description metadata.

#### Tests
* [NEW] [test_intent_validation.py](file:///d:/Task/NOC/backend/tests/test_intent_validation.py): Verifies Pydantic intent schema checks and out-of-scope handling.
* [NEW] [test_sql_builder.py](file:///d:/Task/NOC/backend/tests/test_sql_builder.py): Tests SQLAlchemy query compilation and safety bindings.
* [NEW] [test_query_api.py](file:///d:/Task/NOC/backend/tests/test_query_api.py): Mocks LLM responses to test the full orchestrator execution loop.

---

### Frontend
A React single-page application built on Vite, Tailwind CSS, and vanilla CSS styling, using hooks for state management.

* [NEW] [Dockerfile](file:///d:/Task/NOC/frontend/Dockerfile): Frontend build and package container.
* [NEW] [package.json](file:///d:/Task/NOC/frontend/package.json): Defines React 18, Tailwind CSS, Heroicons, and Vite dev configuration.
* [NEW] [vite.config.js](file:///d:/Task/NOC/frontend/vite.config.js): Configures server port, aliases, and API proxy routing.
* [NEW] [tailwind.config.js](file:///d:/Task/NOC/frontend/tailwind.config.js): Dynamic dashboard styling configuration.
* [NEW] [index.css](file:///d:/Task/NOC/frontend/src/index.css): Design system with typography, gradients, animations, and scrollbars.
* [NEW] [main.jsx](file:///d:/Task/NOC/frontend/src/main.jsx): React application root.
* [NEW] [App.jsx](file:///d:/Task/NOC/frontend/src/App.jsx): Shell UI integrating components, theme toggle, and auth wrapper.

#### Components
* [NEW] [Header.jsx](file:///d:/Task/NOC/frontend/src/components/Header.jsx): Premium navbar displaying agent name, status, and API key configurations.
* [NEW] [ChatContainer.jsx](file:///d:/Task/NOC/frontend/src/components/ChatContainer.jsx): Handles scrolling, message loading, and structure layouts.
* [NEW] [ChatInput.jsx](file:///d:/Task/NOC/frontend/src/components/ChatInput.jsx): Input fields supporting multiline text and send buttons.
* [NEW] [MessageList.jsx](file:///d:/Task/NOC/frontend/src/components/MessageList.jsx): Thread for user questions and agent answers.
* [NEW] [AssistantMessage.jsx](file:///d:/Task/NOC/frontend/src/components/AssistantMessage.jsx): Beautifully formats markdown answers, timing statistics, and data tables.
* [NEW] [DataTable.jsx](file:///d:/Task/NOC/frontend/src/components/DataTable.jsx): Clean, scrollable, sorting-friendly grid view for raw SQL records.
* [NEW] [SuggestedQueries.jsx](file:///d:/Task/NOC/frontend/src/components/SuggestedQueries.jsx): List of predefined quick-click questions (e.g. status, alerts, CPU).
* [NEW] [TypingIndicator.jsx](file:///d:/Task/NOC/frontend/src/components/TypingIndicator.jsx): Smooth loading animations indicating backend query processing.

#### Hooks & Services
* [NEW] [useChat.js](file:///d:/Task/NOC/frontend/src/hooks/useChat.js): Custom hook managing the message list, API queries, loadings, and error states.
* [NEW] [useAuth.js](file:///d:/Task/NOC/frontend/src/hooks/useAuth.js): Custom hook managing local session variables (like API key authentication / headers).
* [NEW] [api.js](file:///d:/Task/NOC/frontend/src/services/api.js): Lightweight fetch client targeting backend endpoints.

---

### Nginx
* [NEW] [nginx.conf](file:///d:/Task/NOC/nginx/nginx.conf): Serves the built frontend files and forwards `/api/` traffic to the backend server seamlessly.

## Verification Plan

### Automated Tests
We will write and run tests using Pytest:
- Run `pytest backend/tests` to verify:
  - Intent validation rules (validating out-of-bounds metrics thresholds, invalid enum filters).
  - SQL builder checks (compilation of raw SQL with bindings).
  - API endpoint responses (mocking the Gemini LLM responses).

### Manual Verification
- Deploy using `docker compose up --build`.
- Run database seeding and verify database entries.
- Launch the UI dashboard on `http://localhost`.
- Execute test queries to verify the full flow:
  1. Whitelisted query: "Show me all active switch devices that are down" -> outputs table.
  2. Out-of-bounds query: "Delete all devices" -> returns canned response: "sorry, I can only help with network stuff".
  3. Out-of-bounds filters: "Show me devices with CPU usage > 500%" -> returns canned response: "sorry, I can only help with network stuff".
