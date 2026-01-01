# AI-Powered Returns & Warranty Intelligence Platform

**End-to-End System Design + Agentic Implementation Plan**

---

docker compose build
docker compose up

UI → http://localhost:8501

API → http://localhost:8000/docs


## Section A — Problem Framing & Solution Design

---

## 1. Product Requirements & Solution Scope

### 1.1 Core Pain Points (Root Causes, Not Symptoms)

| Area         | Root Cause                                                 |
| ------------ | ---------------------------------------------------------- |
| Data quality | Return reasons are free-text, multilingual, inconsistent   |
| Operations   | Manual data entry + Excel reporting does not scale         |
| Intelligence | No structured analytics or forecasting                     |
| Risk         | High-value returns lack early-warning signals              |
| CX           | Support agents spend time summarizing instead of resolving |

---

### 1.2 Problem Decomposition

We split the problem into **six orthogonal sub-systems**:

1. **Data Ingestion**

   * CSV ingestion from POS
   * Conversational return entry
2. **Conversation Layer**

   * Natural language interface
   * Intent detection & routing
3. **Analytics**

   * Aggregations, trends, loss analysis
4. **Forecasting**

   * Return volume & defect trend prediction
5. **Reporting**

   * Excel / downloadable artifacts
6. **Governance**

   * Auditing, PII safety, hallucination prevention

---

### 1.3 Assumptions & Constraints

**Assumptions**

* Historical data exists but is noisy
* Initial scale: thousands → millions of returns
* Business users prefer chat over dashboards

**Constraints**

* CSV is a hard input constraint
* Must be auditable (finance & ops)
* LLM output must never mutate data directly

**Key Trade-offs**

* SQLite/Postgres initially → cloud DB later
* Deterministic tools over LLM autonomy
* Simpler forecasting models first, not deep learning

---

### 1.4 Scope Definition

#### ✅ In Scope (v1)

* Conversational return entry
* CSV ingestion + RAG
* Aggregated analytics
* One forecasting target (return volume)
* Excel report generation
* Guardrails & audit logs

#### ❌ Out of Scope (v1)

* Automated refunds/payments
* Image/video defect inspection
* Real-time POS integration
* Customer-facing chatbot

---

## 2. System Architecture (MCP-Style, Multi-Agent)

### 2.1 High-Level Architecture

```
[ Web UI ]
    |
[ Coordinator (MCP) ]
    |
------------------------------------------------
|           |                |                |
Retrieval   Analytics        Forecasting       Report
Agent       Agent            Agent             Agent
(read/write) (read-only)     (read-only)       (read-only)
    |
------------------------------------------------
| Transaction DB | Vector DB | Object Storage |
------------------------------------------------
```

---

### 2.2 Component Responsibilities

#### Coordinator (MCP Core)

* Intent classification
* Agent routing
* State management
* Guardrail enforcement
* Tool invocation control

#### Retrieval Agent (Read / Write)

* CSV ingestion & indexing
* Return insertion
* Deduplication checks
* Post-insert confirmation

#### Analytics Agent (Read-Only)

* Aggregations
* Trend detection
* Root-cause insights

#### Forecasting Agent (Read-Only)

* Time-series modeling
* Prediction generation
* Confidence intervals

#### Report Agent (Read-Only)

* Excel generation
* Summary + findings

---

### 2.3 Tool / Function Contracts (Pseudocode)

```python
insert_return(
  product_name: str,
  store: str,
  purchase_date: date,
  price_paid: float,
  discount_pct: float,
  reason: str
) -> ReturnRecord
```

```python
query_returns(
  filters: Dict,
  aggregation: str,
  time_window: DateRange
) -> AnalyticsResult
```

```python
forecast_returns(
  target: str,
  horizon_days: int,
  granularity: str
) -> ForecastResult
```

---

### 2.4 Message Routing & Guardrails

| Risk                | Prevention Strategy         |
| ------------------- | --------------------------- |
| Duplicate returns   | Hash-based idempotency key  |
| Hallucinated insert | DB confirmation required    |
| Prompt injection    | CSV is retrieval-only       |
| PII leakage         | Field-level allowlist       |
| Unauthorized writes | Coordinator-only tool calls |

---

### 2.5 RAG Technique Used

**Hybrid RAG**

* Semantic retrieval (vector DB)
* Structured filtering (metadata)

**Context Constraints**

* Max N chunks
* Read-only context for analytics/forecasting
* Versioned CSV embeddings

---

## 3. Data Architecture & Knowledge Design

### 3.1 Storage Layers

| Layer          | Purpose            |
| -------------- | ------------------ |
| Transaction DB | Source of truth    |
| Vector Store   | Semantic reasoning |
| Object Storage | CSVs, reports      |

---

### 3.2 Transactional Schema (High Level)

```sql
returns(
  return_id UUID PK,
  product_name TEXT,
  category TEXT,
  store TEXT,
  country TEXT,
  purchase_date DATE,
  return_date DATE,
  price_paid FLOAT,
  discount_pct FLOAT,
  normalized_reason TEXT,
  raw_reason TEXT,
  created_at TIMESTAMP
)
```

---

### 3.3 RAG Indexing Strategy

* **Chunking**: 300–500 tokens
* **Metadata**:

  * product
  * store
  * category
  * date range
* **Filtering**:

  * Time-based
  * Product-based
* **Versioning**:

  * CSV checksum
  * Re-index on change

---

### 3.4 Data Quality Rules

| Rule              | Enforcement                  |
| ----------------- | ---------------------------- |
| Required fields   | Schema validation            |
| Normalized reason | LLM + taxonomy               |
| Deduplication     | Hash(product + date + store) |
| Language          | Auto-translation             |

---

## 4. Analytics & Forecasting Design

---

### 4.1 Analytics Problems Solved

* Return volume trends
* Defect-driven returns
* Financial loss estimation
* Store-level anomalies

---

### 4.2 Forecasting Target (Chosen)

**Target**: Daily return volume
**Horizon**: 30 days
**Granularity**: Daily
**Metric**: MAE, MAPE

---

### 4.3 Model Choice & Justification

| Model        | Why                     |
| ------------ | ----------------------- |
| Prophet      | Seasonality, robustness |
| ARIMA        | Simple baseline         |
| Rolling mean | Fallback                |

**Why not deep learning?**

* Limited historical data
* Interpretability required
* Faster iteration

---

### 4.4 Feature Engineering

* Lag features (t-1, t-7)
* Rolling averages
* Promo flags
* Holiday indicators

---

### 4.5 Insight Surfacing

* Inline chat explanations
* Downloadable Excel
* Trend annotations

---

## 5. Deployment Architecture & Reliability

---

### 5.1 Services

* Web UI (Streamlit / Next.js)
* Coordinator API (FastAPI)
* Agents (Python services)
* PostgreSQL
* Vector DB (FAISS / Pinecone)
* Object Storage (S3/GCS)
* Background workers

---

### 5.2 Observability

| Area     | Tool               |
| -------- | ------------------ |
| Logs     | Structured JSON    |
| Metrics  | Prometheus         |
| Traces   | OpenTelemetry      |
| LLM Cost | Token accounting   |
| Audits   | Prompt + tool logs |

---

### 5.3 Reliability Patterns

* Idempotent writes
* Retries with backoff
* Rate limiting
* Circuit breakers
* Graceful degradation (no forecast → analytics only)

---

### 5.4 Security

* Secrets via vault
* At-rest & in-transit encryption
* Data retention policy
* PII redaction
* Role-based agent access

---

## Section B — AI Agent Coding (RAG + Forecasting)

---

## 1. MCP-Style 3-Agent System

### Agents Implemented

1. **Retrieval Agent**

   * CSV ingestion
   * Vector indexing
   * Return insertion
2. **Report Agent**

   * Natural-language insights
   * Excel generation
3. **Forecasting Agent**

   * Daily return volume prediction

---

## 2. Conversation Rules (README)

* The coordinator decides the agent
* Agents cannot talk to DB directly
* All writes require confirmation
* Forecasts are probabilistic, not facts

---

## 3. Forecasting Agent (README Section)

### Definition

* **Target**: Daily return count
* **Horizon**: 30 days
* **Metric**: MAE + MAPE

### Model

* Prophet with weekly seasonality
* Rolling baseline for sanity check

### Evaluation

* Backtesting on last 14 days
* Error trend monitoring

---

## 4. Live Demo

**UI**: GPT-like chat interface
**Backend**: FastAPI + Python agents
**Output**:

* Chat insights
* Excel download links
* Forecast charts

---

## 5. AI Usage Disclosure

> AI tools (ChatGPT) were used for:

* Drafting architecture diagrams
* Generating boilerplate agent code
* Reviewing forecasting model choices
  All system design, trade-offs, and validation logic were reviewed and finalized manually.

---

