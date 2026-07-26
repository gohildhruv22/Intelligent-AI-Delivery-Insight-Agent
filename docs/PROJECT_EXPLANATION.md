# Intelligent Delivery Insight Agent

> Deep technical documentation of the architecture, agent system, data flow, and design decisions.

---

## 📋 Table of Contents

1. [Architecture Overview](#1-architecture-overview)
2. [Agent Flow Diagram](#2-agent-flow-diagram)
3. [Agent Responsibilities](#3-agent-responsibilities)
4. [Data Flow Explanation](#4-data-flow-explanation)
5. [RAG Pipeline](#5-rag-pipeline-explanation)
6. [Design Decisions](#6-design-decisions)
7. [Scalability Discussion](#7-scalability-discussion)
8. [Security Considerations](#8-security-considerations)
9. [Limitations](#9-limitations)
10. [Agentic Behavior Details](#10-agentic-behavior-details)

---

## 1. Architecture Overview

The system follows a **multi-agent architecture** where specialized agents handle discrete tasks, orchestrated by a central brain. This mirrors how a real delivery management team operates: someone receives the query, another gathers data, analysts provide insights, and a writer compiles the report.

### Three-Tier Architecture

```
┌──────────────────────────────────────────────────┐
│              PRESENTATION LAYER                  │
│  React 18 + Tailwind CSS + Framer Motion         │
│  Pages: Dashboard, Chat, Insights, Reports       │
├──────────────────────────────────────────────────┤
│              APPLICATION LAYER                   │
│  FastAPI + LangChain Agent System                │
│  6 Agents: Intake, Orchestrator, Data,           │
│            Insight, Report, Memory               │
├──────────────────────────────────────────────────┤
│              DATA LAYER                          │
│  CSV/JSON Files + ChromaDB Vector Store          │
│  Sentence-Transformers Embeddings                │
└──────────────────────────────────────────────────┘
```

### Component Interaction

```
User Query → Frontend (React)
         → API (FastAPI) 
         → Intake Agent (parse intent)
         → Orchestrator Agent (plan execution)
         → Data Retrieval Agent (fetch + vector search)
         → Insight Agent (analyze + score)
         → Report Agent (generate response)
         → Memory Agent (store conversation)
         → API Response → Frontend (render)
```

---

## 2. Agent Flow Diagram

```
                    ┌──────────────────┐
                    │   USER QUERY     │
                    │ "Which projects  │
                    │  are at risk?"   │
                    └────────┬─────────┘
                             │
                    ┌────────▼─────────┐
                    │  INTAKE AGENT    │
                    │                  │
                    │ • Parse NL query │
                    │ • Extract intent │
                    │ • Identify       │
                    │   entities       │
                    │                  │
                    │ Output:          │
                    │ intent:          │
                    │  "risk_analysis" │
                    │ filters:         │
                    │  risk: "high"    │
                    └────────┬─────────┘
                             │
                    ┌────────▼─────────┐
                    │  ORCHESTRATOR    │
                    │  AGENT (Brain)   │
                    │                  │
                    │ PERCEPTION:      │
                    │  Read intent     │
                    │                  │
                    │ PLANNING:        │
                    │  Create plan     │
                    │  Select agents   │
                    │                  │
                    │ ACTION:          │
                    │  Execute plan    │
                    │                  │
                    │ REFLECTION:      │
                    │  Validate output │
                    │  Retry if needed │
                    └──┬────┬────┬─────┘
                       │    │    │
            ┌──────────▼┐ ┌▼────▼──────────┐
            │   DATA     │ │  (parallel)    │
            │ RETRIEVAL  │ │                │
            │ AGENT      │ │                │
            │            │ │                │
            │ • Load CSV │ │                │
            │ • Load JSON│ │                │
            │ • Vector   │ │                │
            │   search   │ │                │
            │ • Filter   │ │                │
            │   results  │ │                │
            └──────┬─────┘ │                │
                   │       │                │
            ┌──────▼───────▼──┐             │
            │  INSIGHT AGENT   │             │
            │                  │             │
            │ • Analyze data   │             │
            │ • Detect risks   │             │
            │ • Score health   │             │
            │ • Find trends    │             │
            │ • Find anomalies │             │
            └──────┬───────────┘             │
                   │                         │
            ┌──────▼─────────────────────────▼──┐
            │         REPORT AGENT               │
            │                                    │
            │ • Generate NL response             │
            │ • Create HTML report               │
            │ • Stream tokens                    │
            │ • Format for user role             │
            └──────┬─────────────────────────────┘
                   │
            ┌──────▼──────────┐
            │  MEMORY AGENT   │
            │                 │
            │ • Store query   │
            │ • Store response│
            │ • Maintain      │
            │   session       │
            └──────┬──────────┘
                   │
            ┌──────▼──────────┐
            │  STRUCTURED     │
            │  RESPONSE       │
            │                 │
            │ • answer (text) │
            │ • insights []   │
            │ • projects []   │
            │ • kpi_summary   │
            │ • report_html   │
            └─────────────────┘
```

---

## 3. Agent Responsibilities

### 1️⃣ Intake Agent (`intake_agent.py`)
- **Purpose**: Natural language understanding and intent classification
- **Input**: Raw user query string + user role
- **Output**: Structured JSON with intent, entities, filters, output_format
- **Technology**: Groq LLM with JSON output parser
- **Intents Supported**:
  - `project_health` — Overall health queries
  - `risk_analysis` — Risk-focused queries
  - `report_generation` — Full report requests
  - `project_detail` — Specific project queries
  - `team_analysis` — Team performance queries
  - `sprint_analysis` — Sprint-focused queries
  - `general_query` — Fallback for unclassified queries
  - `comparison` — Comparative analysis

### 2️⃣ Orchestrator Agent (`orchestrator_agent.py`)
- **Purpose**: Central brain that coordinates all agents
- **Reasoning Loop**:
  1. **Perception**: Receives parsed intent from Intake Agent
  2. **Planning**: Creates execution plan (which agents to invoke, what data to fetch)
  3. **Action**: Executes the plan by invoking agents sequentially
  4. **Reflection**: Validates output quality; retries if response is too short or missing insights
- **Error Handling**: Catches failures at each stage, provides fallback responses
- **Streaming**: Supports Server-Sent Events for real-time token delivery

### 3️⃣ Data Retrieval Agent (`data_retrieval_agent.py`)
- **Purpose**: Fetches and prepares data from all sources
- **Data Sources**:
  - `projects.csv` — 12 projects with 20 fields each
  - `sprints.json` — 10 sprint records with goals, blockers
  - `timesheets.csv` — 46 employee timesheet entries
- **Vector Search**: ChromaDB with sentence-transformers (`all-MiniLM-L6-v2`)
- **Indexing**: Auto-indexes all data on startup into vector chunks
- **Filtering**: Applies intent-based filters (risk level, project name, etc.)

### 4️⃣ Insight Agent (`insight_agent.py`)
- **Purpose**: Deep analysis and insight generation
- **Outputs**:
  - Health scores per project (0-100 calculated score)
  - Insights categorized as: risk, trend, anomaly, recommendation
  - KPI summary (total projects, at-risk count, avg velocity, etc.)
- **Health Score Formula**:
  - Schedule adherence: 25%
  - Budget adherence: 20%
  - Team utilization: 20%
  - Sprint velocity: 20%
  - Quality (defect rate): 15%
- **Role Adaptation**: Adjusts analysis depth based on user role

### 5️⃣ Report Agent (`report_agent.py`)
- **Purpose**: Generates human-readable responses and reports
- **Output Formats**:
  - Markdown text response (for chat)
  - HTML report (for report viewer/export)
  - Streaming tokens (for typing animation)
- **Role-Based Formatting**:
  - Manager: Project-level metrics, team performance, actionable recommendations
  - Employee: Sprint tasks, blockers, individual contributions
  - Executive: Portfolio KPIs, budget overview, strategic risks

### 6️⃣ Memory Agent (`conversation_memory.py`)
- **Purpose**: Session management and conversation persistence
- **Features**:
  - Per-session conversation history
  - Configurable history limit (default: 20 messages)
  - Session timeout (default: 30 minutes)
  - Automatic expired session cleanup
  - Session metadata storage

---

## 4. Data Flow Explanation

### Query Processing Pipeline

```
1. Frontend sends POST /api/query
   Body: { query, session_id, role }

2. API route validates request (Pydantic schema)

3. Memory Manager stores user message

4. Orchestrator begins processing:
   a. Intake Agent parses query → structured intent
   b. Orchestrator creates execution plan
   c. Data Retrieval Agent:
      - Loads CSV/JSON from disk (cached)
      - Applies filters from intent
      - Performs vector similarity search
      - Returns combined data context
   d. Insight Agent:
      - Receives all data + query context
      - LLM analyzes for risks, trends, anomalies
      - Calculates deterministic health scores
      - Returns structured insights + KPIs
   e. Report Agent:
      - Receives analysis results
      - Generates role-adapted response
      - Optionally generates HTML report
   f. Orchestrator reflects on output quality

5. Memory Manager stores assistant response

6. API returns AgentResponse with all components
```

When Groq fails at the Insight or Report step, steps 4d–4e still return useful output: **fallback insights** and **Markdown answers** are built from the same retrieved data via `app/utils/natural_fallback.py`. If the Intake LLM fails, **keyword intent hints** may still classify the question.

### Dashboard data loading

The React dashboard calls **`GET /api/dashboard-data`** once (projects with health scores + sprints) through the Vite dev proxy to avoid duplicate requests and proxy timing issues. The Vite **`VITE_API_PROXY_TARGET`** must match the backend **`PORT`** (default local development: **8002**).

### Streaming Flow

```
1. Frontend sends POST /api/query/stream

2. Server returns SSE (Server-Sent Events) stream:
   - type: "kpi"      → KPI summary (sent first)
   - type: "project"   → Individual project health
   - type: "insight"   → Individual insight items
   - type: "token"     → Response text tokens
   - type: "done"      → Stream complete
   - type: "error"     → Error occurred
```

---

## 5. RAG Pipeline Explanation

### Retrieval-Augmented Generation (RAG)

The system uses a **hybrid RAG pipeline** combining structured data retrieval with semantic vector search.

### Indexing Phase (Startup)

```
CSV/JSON Data
      │
      ▼
Convert to Documents (LangChain Document objects)
      │
      ▼
Text Splitter (chunk_size=500, overlap=50)
      │
      ▼
Sentence-Transformers Embedding (all-MiniLM-L6-v2)
      │
      ▼
ChromaDB Vector Store (persisted to disk)
```

### Retrieval Phase (Per Query)

```
User Query
      │
      ├──► Structured Retrieval
      │    (Direct CSV/JSON loading + filtering)
      │
      └──► Semantic Retrieval
           (ChromaDB similarity_search, top-k=5)
           │
           ▼
      Combined Context
           │
           ▼
      LLM Analysis (Groq - Llama 3.1 70B)
           │
           ▼
      Structured Response
```

### Why Hybrid RAG?

1. **Structured retrieval** ensures we always have accurate numerical data
2. **Semantic search** catches contextually relevant information that filters might miss
3. **Combined context** gives the LLM both precise data and related background

---

## 6. Design Decisions

### Why LangChain?
- Industry-standard framework for building agentic AI systems
- Native support for tool calling, chains, and agent executors
- Rich ecosystem of integrations (Groq, ChromaDB, etc.)
- Built-in output parsers for structured responses

### Why Groq?
- **Free tier** with generous rate limits
- **Fastest LLM inference** available (sub-second responses)
- Supports Llama 3.1 70B — powerful enough for complex analysis
- No paid API dependency

### Why ChromaDB?
- **Lightweight, embedded** vector database — no server needed
- Persistent storage to disk
- Simple API, excellent LangChain integration
- Perfect for local/standalone deployment

### Why FastAPI?
- Native async support (critical for LLM streaming)
- Automatic API documentation (Swagger UI)
- Pydantic integration for request/response validation
- High performance with Uvicorn

### Why Zustand over Redux?
- Minimal boilerplate for a focused application
- Simple, hook-based API
- No action creators, reducers, or middleware needed
- Smaller bundle size

### Why Glassmorphism Design?
- Modern, premium aesthetic matching SaaS standards
- Creates visual depth and hierarchy
- Works excellently with dark mode
- Paired with Tailwind CSS for consistent styling

---

## 7. Security Considerations

### Implemented
- **Input sanitization**: All user inputs sanitized before processing
- **Length limits**: Query length capped at 2000 characters
- **Control character stripping**: Removes potential injection characters
- **CORS configuration**: Restricted to known origins
- **Pydantic validation**: All API inputs validated with strict schemas
- **No credential exposure**: API keys loaded from environment variables
- **Session isolation**: Each session has independent state



### LLM-Specific Security
- **Prompt injection defense**: System prompts are separated from user input
- **Output validation**: LLM outputs parsed through strict JSON schemas
- **Fallback handling**: Malformed LLM responses caught with fallback generators
- **Token limits**: Max tokens configured to prevent runaway generation

---



## 8. Agentic Behavior Details

### Tool Calling
The system implements LangChain tools that agents can invoke:
- `get_all_projects` — Retrieves all project data
- `get_project_details` — Gets specific project info
- `get_at_risk_projects` — Filters high/critical risk projects
- `get_sprint_data` — Retrieves sprint information
- `get_timesheet_summary` — Aggregated timesheet data
- `semantic_search` — Vector similarity search

### Multi-Step Reasoning
The Orchestrator implements a 4-phase reasoning loop:

1. **Perception**: Understanding what the user is asking
2. **Planning**: Deciding which agents and tools to use
3. **Action**: Executing the plan with error handling
4. **Reflection**: Validating output quality and retrying if needed



