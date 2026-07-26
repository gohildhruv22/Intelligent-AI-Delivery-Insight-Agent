# 🚀 Intelligent Delivery Insight Agent

> A production-grade, standalone Agentic AI system for delivery management intelligence — powered by LangChain, Groq, and a modern React UI.

![Python](https://img.shields.io/badge/Python-3.11+-blue?logo=python)
![React](https://img.shields.io/badge/React-18-blue?logo=react)
![LangChain](https://img.shields.io/badge/LangChain-0.3-green)
![Groq](https://img.shields.io/badge/Groq-LLM-orange)
![License](https://img.shields.io/badge/License-MIT-yellow)

---

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Architecture](#architecture)
- [Project Structure](#project-structure)
- [Setup Instructions](#setup-instructions)
- [Running Locally](#running-locally)
- [Environment Variables](#environment-variables)
- [Groq Resilience & Fallbacks](#groq-resilience--fallbacks)
- [Troubleshooting](#troubleshooting)
- [Screenshots](#screenshots)
- [API Reference](#api-reference)
- [Future Improvements](#future-improvements)
- [License](#license)

---

## 🎯 Overview

The **Intelligent Delivery Insight Agent** is a multi-agent AI system that answers business queries about project delivery health, risks, and performance. It uses a LangChain-based agentic architecture with Groq for fast LLM inference and ChromaDB for vector-based retrieval.

### What can it do?

- 👉 *"What is the health of our projects?"*
- 👉 *"Which projects are at risk?"*
- 👉 *"Give me a summarized report with insights and recommendations."*
- 👉 *"Show sprint performance analysis"*
- 👉 *"Compare budget utilization across projects"*

---

## ✨ Features

### Core
- 🤖 **Multi-Agent Architecture** — 6 specialized agents (Intake, Orchestrator, Data Retrieval, Insight, Report, Memory)
- 🧠 **Agentic Reasoning** — Perception → Planning → Action → Reflection loop
- 📊 **RAG Pipeline** — Hybrid retrieval with ChromaDB vector search + BM25
- 💬 **ChatGPT-like Interface** — Natural language queries with streaming responses
- 📈 **Rich Visualizations** — Interactive charts, KPI cards, health score rings

### UI Features
- 🎨 Modern glassmorphism design with dark/light mode
- ✨ Smooth Framer Motion animations
- 📱 Fully responsive layout
- 📊 Dashboard with KPIs, charts, and project tables
- 💬 Chat interface with quick query suggestions
- 🔍 Insights panel with filtering
- 📄 Report generation and HTML export

### Intelligence
- 🎯 Role-based responses (Manager / Employee / Executive)
- ⚡ Risk scoring and health score calculation
- 📉 Trend detection and anomaly identification
- 💡 Actionable recommendations generation
- 🧾 HTML report generation with export
- 🛡️ **Data-grounded fallbacks** — If Groq is rate-limited, offline, or misconfigured, the app still returns portfolio KPIs, per-project health, and natural-language answers computed from your CSV/JSON files (see [Groq Resilience & Fallbacks](#groq-resilience--fallbacks))

---

## 🛠️ Tech Stack

| Layer       | Technology                                            |
|-------------|-------------------------------------------------------|
| **LLM**     | Groq API (default: `llama-3.3-70b-versatile`, configurable) |
| **Agents**  | LangChain 0.3, Agent Executor                        |
| **Backend** | Python 3.11+, FastAPI, Uvicorn                       |
| **Vector DB** | ChromaDB with sentence-transformers embeddings     |
| **Frontend**| React 18 (Vite), Tailwind CSS, Framer Motion         |
| **Charts**  | Recharts                                              |
| **State**   | Zustand                                               |
|            |

---

## 🏗️ Architecture

```
┌──────────────────────────────────────────────────────┐
│                    FRONTEND (React)                    │
│  Dashboard │ Chat │ Insights │ Reports                │
└──────────────┬──────────────────────────┬─────────────┘
               │ HTTP/SSE                 │
┌──────────────▼──────────────────────────▼─────────────┐
│                  FastAPI Backend                        │
│  ┌─────────────────────────────────────────────────┐   │
│  │            Orchestrator Agent (Brain)            │   │
│  │     Perception → Planning → Action → Reflection  │   │
│  └──────┬──────────┬──────────┬──────────┬─────────┘   │
│         │          │          │          │              │
│  ┌──────▼──┐ ┌─────▼────┐ ┌──▼───┐ ┌───▼────────┐    │
│  │ Intake  │ │  Data    │ │Insight│ │  Report    │    │
│  │ Agent   │ │ Retrieval│ │Agent  │ │  Generator │    │
│  └─────────┘ │ Agent    │ └──────┘ └────────────┘    │
│              └─────┬────┘                              │
│         ┌──────────┼──────────┐                        │
│    ┌────▼───┐ ┌────▼───┐ ┌───▼────┐                   │
│    │CSV/JSON│ │ChromaDB│ │Memory  │                   │
│    │ Files  │ │Vector  │ │Manager │                   │
│    └────────┘ │Search  │ └────────┘                   │
│               └────────┘                               │
└────────────────────────────────────────────────────────┘
```

---

## 📁 Project Structure

```
backend/
├── app/
│   ├── agents/
│   │   ├── intake_agent.py          # Query parsing & intent extraction
│   │   ├── orchestrator_agent.py    # Central brain & agent coordination
│   │   ├── data_retrieval_agent.py  # Data fetching & vector search
│   │   ├── insight_agent.py         # Analysis & insight generation
│   │   └── report_agent.py          # Report & response generation
│   ├── api/
│   │   └── routes.py                # FastAPI endpoints
│   ├── chains/
│   │   └── analysis_chain.py        # LangChain chains
│   ├── core/
│   │   ├── config.py                # Application configuration
│   │   ├── logging_config.py        # Logging setup
│   │   └── exceptions.py            # Custom exceptions
│   ├── memory/
│   │   └── conversation_memory.py   # Session & conversation state
│   ├── models/
│   │   └── schemas.py               # Pydantic models
│   ├── tools/
│   │   ├── project_tools.py         # LangChain tools for data access
│   │   └── search_tools.py          # Semantic search tool
│   └── utils/
│       ├── data_loader.py           # CSV/JSON data loading
│       ├── helpers.py               # Health score & utilities
│       └── natural_fallback.py      # Human-style fallback system when Groq is unavailable
├── data/
│   ├── projects.csv                 # 12 sample projects
│   ├── sprints.json                 # 10 sprint records
│   └── timesheets.csv               # 46 timesheet entries
├── main.py                          # Application entry point
├── requirements.txt
└── .env.example

frontend/
├── src/
│   ├── components/
│   │   ├── Layout.jsx               # App layout with sidebar
│   │   ├── Cards.jsx                # KPI cards, badges, glass cards
│   │   ├── Charts.jsx               # Recharts visualizations
│   │   ├── ChatComponents.jsx       # Chat messages & input
│   │   └── InsightComponents.jsx    # Insight cards & project rows
│   ├── pages/
│   │   ├── Dashboard.jsx            # Portfolio overview
│   │   ├── Chat.jsx                 # AI chat interface
│   │   ├── Insights.jsx             # Insights panel
│   │   └── Reports.jsx              # Report generator
│   ├── hooks/
│   │   └── useStreamingResponse.js  # SSE streaming hook
│   ├── services/
│   │   └── api.js                   # API client
│   └── store/
│       ├── chatStore.js             # Chat state (Zustand)
│       ├── projectStore.js          # Project data state
│       └── themeStore.js            # Theme state
├── index.html
├── package.json
├── vite.config.js
├── tailwind.config.js
└── postcss.config.js

docs/
├── README.md
└── PROJECT_EXPLANATION.md
```

---

## 🚀 Setup Instructions

### Prerequisites

- **Python 3.11+**
- **Node.js 18+** and **npm**
- **Groq API key** (free at [console.groq.com](https://console.groq.com))

### Step 1: Clone & Navigate

```bash
cd "Dhruv - Capstone"
```

### Step 2: Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (macOS/Linux)
source venv/bin/activate

# Install dependencies (use python -m pip if pip.exe has path issues)
python -m pip install -r requirements.txt

# Configure environment
copy .env.example .env
# Edit .env and add your GROQ_API_KEY

# If you copied the project from another machine, recreate the venv (do not reuse an old venv folder):
#   deactivate  (if active)
#   rmdir /s /q venv   # Windows — or delete the venv folder in Explorer
#   python -m venv venv
#   python -m pip install -r requirements.txt
```

### Step 3: Frontend Setup

```bash
cd frontend

# Install dependencies
npm install
```

### Step 4: Configure Groq API Key

Edit `backend/.env`:
```
GROQ_API_KEY=gsk_your_actual_groq_api_key_here
```

Get your free API key at: https://console.groq.com/keys

---

## ▶️ Running Locally

Default **backend port is 8002** (see `PORT` in `backend/.env`) so it does not clash with other apps that often use 8001. The Vite dev server proxies `/api` to that port.

### Start Backend (Terminal 1)

```bash
cd backend
venv\Scripts\activate      # Windows
# Or call Python directly without activating:
#   .\venv\Scripts\python.exe main.py
python main.py
```

Backend listens on the host/port in `.env` (default **http://localhost:8002**).  
API docs: **http://localhost:8002/docs** (adjust the port if you changed `PORT`).

### Start Frontend (Terminal 2)

```bash
cd frontend
npm run dev
```

The UI is usually **http://localhost:5173**. If 5173 is already in use, Vite picks the next free port (for example **5174**). The dev server proxies **`/api`** to **`VITE_API_PROXY_TARGET`**, which defaults to **`http://127.0.0.1:8002`**. You can override it by creating `frontend/.env` or `.env.local`:

```env
VITE_API_PROXY_TARGET=http://127.0.0.1:8002
```

Keep this URL in sync with `PORT` in `backend/.env`.


---

## 🔐 Environment Variables

| Variable           | Description                | Default                    |
|--------------------|----------------------------|----------------------------|
| `GROQ_API_KEY`     | Groq API key (required for full LLM features) | —              |
| `GROQ_MODEL`       | Groq model name            | `llama-3.3-70b-versatile`  |
| `DEBUG`            | Uvicorn reload / debug     | `false`                    |
| `HOST`             | Server bind host           | `0.0.0.0`                  |
| `PORT`             | Server port (local dev)    | `8002`                     |
| `EMBEDDING_MODEL`  | Sentence-transformers model | `all-MiniLM-L6-v2`        |

Frontend (optional, Vite):

| Variable                 | Description                                      |
|--------------------------|--------------------------------------------------|
| `VITE_API_PROXY_TARGET`  | Where Vite proxies `/api` (default `http://127.0.0.1:8002`) |

---

## Groq Resilience & Fallbacks

When Groq returns errors (rate limits, downtime, invalid key) or JSON parsing fails:

- **Insight Agent** falls back to metrics computed from `backend/data` (health scores, KPI buckets that sum to the full portfolio, named risk insights).
- **Report Agent** composes a conversational Markdown answer via `natural_fallback.py` instead of a generic error string; streaming falls back to chunked text from the same narrative.
- **Intake Agent** can route common questions with **keyword-based intent** if the intent LLM call fails.
- **Orchestrator** does not repeatedly call Groq when the answer is too short; it substitutes the data-grounded narrative instead.

You still get useful portfolio answers without a working Groq connection, though phrasing is template-driven rather than fully generative.

---

## Troubleshooting

| Issue | What to try |
|-------|-------------|
| `Fatal error in launcher` / pip broken inside `venv` | Delete the `backend/venv` folder and recreate with `python -m venv venv`, then `python -m pip install -r requirements.txt`. This often happens after copying the project from another PC or user profile. |
| Dashboard empty or API errors | Ensure the backend is running and **Vite’s proxy** (`VITE_API_PROXY_TARGET`) matches `PORT` in `backend/.env`. Open `http://localhost:<PORT>/api/dashboard-data` (replace `<PORT>` with your `PORT` value) — you should see JSON with `projects` and `sprints`. |
| PowerShell blocks `activate` | Run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, or invoke `.\venv\Scripts\python.exe` directly. |
| CORS in browser | Dev mode uses the Vite proxy (same origin). If you call the API from another origin, add it to `CORS_ORIGINS` in `app/core/config.py`. |

---



## 📡 API Reference

Base URL: `http://localhost:<PORT>/api` (default **8002** for local Python runs).

| Method | Endpoint                          | Description                   |
|--------|-----------------------------------|-------------------------------|
| POST   | `/api/query`                      | Process a natural language query |
| POST   | `/api/query/stream`               | Streaming query (SSE-style)   |
| GET    | `/api/dashboard-data`             | **Projects + sprints in one response** (with health scores on projects) — used by the dashboard |
| GET    | `/api/projects`                   | Get all projects (with health scores) |
| GET    | `/api/projects/{name}`            | Get project by name           |
| GET    | `/api/sprints`                    | Get all sprints               |
| GET    | `/api/timesheets`                 | Get all timesheets            |
| GET    | `/api/sessions`                   | List active sessions          |
| GET    | `/api/sessions/{id}/history`      | Get session conversation      |
| DELETE | `/api/sessions/{id}`              | Delete a session              |
| GET    | `/api/health`                     | Health check                  |

Interactive docs: **`/docs`** (Swagger UI) on the same host/port as the API.

---





**Full documentation:** [docs/README.md](docs/README.md)  
**Architecture deep dive:** [docs/PROJECT_EXPLANATION.md](docs/PROJECT_EXPLANATION.md)

**Quick start:** Backend defaults to **port 8002**; run `python main.py` from `backend/`, then `npm run dev` from `frontend/`. Configure `GROQ_API_KEY` in `backend/.env` and align `VITE_API_PROXY_TARGET` with your backend port.
