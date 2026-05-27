# Network AI Assistant Frontend

[![React](https://img.shields.io/badge/React-18-blue.svg)](https://react.dev/)
[![Vite](https://img.shields.io/badge/Vite-5-blue.svg)](https://vitejs.dev/)
[![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-3-blue.svg)](https://tailwindcss.com/)

This folder contains the single-page React frontend dashboard for the Network Operations Center (NOC) AI Assistant. The dashboard provides an interactive chat interface allowing network operators to trigger real-time telemetry lookups, view assistant answers formatted in clean Markdown, and inspect raw database records through collapsible, sortable grids.

---

## 🎨 Design & Theme

The frontend is styled using **Tailwind CSS** combined with customized animations and layout directives defined in [index.css](file:///d:/Task/NOC/frontend/src/index.css). 

### UI Features:
- **Interactive Chat Interface**: Dynamic, scroll-locked discussion threads with message bubbles matching corporate design systems.
- **Suggested Prompts**: Prominent quick-click network telemetry queries to assist NOC engineers on shift.
- **Micro-Animations**: Custom loading dots ([TypingIndicator.jsx](file:///d:/Task/NOC/frontend/src/components/TypingIndicator.jsx)) that animate while the backend runs the two-call LLM query pipeline.
- **Collapsible Data Grids**: The assistant output renders markdown text, but also attaches a collapsible [DataTable.jsx](file:///d:/Task/NOC/frontend/src/components/DataTable.jsx) containing the actual raw query records returned by PostgreSQL. Operators can search, sort, and inspect data rows directly inside the browser.
- **Configuration Panel**: A toggleable options modal in the header allows developers/operators to specify JWT SSO session keys or override fallback `X-API-Key` values for API testing.

---

## 📁 Directory Structure

```directory
frontend/
├── Dockerfile                  # Production build config (multi-stage Nginx)
├── package.json                # Project details, script runners, and dependency lists
├── tailwind.config.js          # Design token definitions (colors, grids, transitions)
├── vite.config.js              # Bundler configuration and backend server proxy rules
└── src/
    ├── main.jsx                # React app mount file
    ├── App.jsx                 # Dashboard shell, user authentication, and layouts
    ├── index.css               # Font imports, scrollbar styles, and core animation rules
    │
    ├── components/             # Reusable UI components
    │   ├── Header.jsx          # Top navigation bar containing developer api configurations
    │   ├── ChatContainer.jsx   # Layout element maintaining scroll bounds and margins
    │   ├── ChatInput.jsx       # Multi-line query textarea with validation and key bindings
    │   ├── MessageList.jsx     # Conversational stream builder
    │   ├── AssistantMessage.jsx# Formats Gemini markdown response and handles data tables
    │   ├── DataTable.jsx       # Custom, sortable, paginated grid for raw database rows
    │   ├── SuggestedQueries.jsx# Quick-tap telemetry questions
    │   └── TypingIndicator.jsx # Micro-animated dot indicator showing backend progress
    │
    ├── hooks/                  # Custom React Hooks
    │   ├── useChat.js          # Handles message queues, loading states, and API interaction
    │   └── useAuth.js          # Synchronizes authentication credentials and API keys with localStorage
    │
    └── services/
        └── api.js              # Fetch client wrapper mapping backend queries
```

---

## 🚀 Setup & Execution

### Running Locally
1.  **Install Node Modules**:
    Make sure you have Node.js (version 18+ recommended) installed.
    ```bash
    npm install
    ```
2.  **Start Dev Server**:
    ```bash
    npm run dev
    ```
    This spins up Vite locally on `http://localhost:5173`.

3.  **Backend Proxy**:
    Vite is pre-configured ([vite.config.js](file:///d:/Task/NOC/frontend/vite.config.js)) to proxy requests matching `/api/*` to the local backend running at `http://localhost:8000`. Ensure the backend server is running while testing.

### Building for Production
To bundle assets for a static site release:
```bash
npm run build
```
This builds optimized HTML, CSS, and JS artifacts into the `dist/` directory, ready to be served by Nginx.
