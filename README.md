# AI-Powered Returns & Warranty Intelligence Platform

**End-to-End System Design + Agentic Implementation (Production-Aligned)**

---

## Quick Start

```bash
docker compose build
docker compose up -d api ui
```

* **UI** → [http://localhost:8501](http://localhost:8501)
* **API Docs** → [http://localhost:8000/docs](http://localhost:8000/docs)

### One-time setup

```bash
# Create DB tables
docker compose exec api python -m app.db.init_db

# Load CSV + build FAISS index
docker compose run --rm rag-indexer
```

---

## Section A — Problem Framing & Solution Design

---

## 1. Product Requirements & Scope

### 1.1 Core Pain Points (Root Causes)

| Area         | Root Cause                                               |
| ------------ | -------------------------------------------------------- |
| Data Quality | Free-text, inconsistent, multilingual return reasons     |
| Operations   | Manual workflows and Excel reports do not scale          |
| Intelligence | No structured analytics or forecasting                   |
| Risk         | No early warning for high-value or defect-driven returns |
| CX           | Agents summarize instead of resolving                    |

---

### 1.2 Problem Decomposition

The system is decomposed into **six orthogonal subsystems**:

1. **Data Ingestion**

   * CSV ingestion (POS exports)
   * Conversational return entry
2. **Conversation Layer**

   * Natural language interface
   * Intent classification & routing
3. **Analytics**

   * Aggregations, trends, anomaly detection
4. **Forecasting**

   * Time-series prediction of return volume
5. **Reporting**

   * Excel-based downloadable insights
6. **Governance**

   * Auditing, PII safety, hallucination prevention

---

### 1.3 Assumptions & Constraints

**Assumptions**

* Historical data exists but is noisy
* Initial scale: thousands → millions of returns
* Business users prefer chat over dashboards

**Constraints**

* CSV ingestion is mandatory
* System must be auditable (finance & ops)
* LLMs cannot mutate data directly

**Key Trade-offs**

* SQLite initially → Postgres later
* Deterministic tools over LLM autonomy
* Classical forecasting before deep learning

---

### 1.4 Scope Definition

#### ✅ In Scope (v1)

* Conversational return entry
* CSV ingestion + FAISS-based RAG
* Aggregated analytics
* Daily return volume forecasting
* Excel report generation
* Guardrails, idempotency, audit logs

#### ❌ Out of Scope (v1)

* Automated refunds
* Image/video defect inspection
* Real-time POS integrations
* Customer-facing chatbot

---

## 2. System Architecture (MCP-Style, Agentic)

### 2.1 High-Level Architecture

```
[ Web UI (Streamlit) ]
          |
[ Coordinator (FastAPI, MCP Core) ]
          |
------------------------------------------------
|            |              |                |
Retrieval    Analytics       Forecasting       Report
Agent        Agent           Agent             Agent
(read/write) (read-only)     (read-only)       (read-only)
          |
------------------------------------------------
| SQLite / Postgres | FAISS | Object Storage |
------------------------------------------------
```

---

### 2.2 Coordinator Responsibilities (MCP Core)

* Intent classification
* Agent routing
* Shared state management
* Guardrail enforcement
* Tool invocation control

**Key rule**:

> Agents never talk to infrastructure directly — only through coordinator-approved tools.

---

### 2.3 Agent Responsibilities

#### Retrieval Agent (Read / Write)

* CSV ingestion
* Return insertion
* Idempotency & deduplication
* FAISS indexing trigger

#### Analytics Agent (Read-Only)

* Aggregations & trends
* Store / product-level insights

#### Forecasting Agent (Read-Only)

* Time-series modeling
* Confidence intervals
* Forecast explanation

#### Report Agent (Read-Only)

* Excel generation
* Insight summaries

---

### 2.4 Tool Contracts (Pseudocode)

```python
insert_return(
  product_name: str,
  store_name: str,
  date: date,
  cost: float,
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
  horizon_days: int
) -> ForecastResult
```

---

### 2.5 Guardrails & Safety

| Risk                | Prevention                        |
| ------------------- | --------------------------------- |
| Duplicate returns   | SHA-256 idempotency key           |
| Hallucinated writes | DB confirmation required          |
| Prompt injection    | CSV is retrieval-only             |
| PII leakage         | Field-level allowlist + redaction |
| Unauthorized writes | Coordinator-only tool calls       |

---

## 3. Data Architecture & RAG Design

---

### 3.1 Storage Layers

| Layer          | Purpose            |
| -------------- | ------------------ |
| Transaction DB | Source of truth    |
| FAISS          | Semantic retrieval |
| Object Storage | CSVs & reports     |

---

### 3.2 Transaction Schema (Implemented)

```sql
returns(
  id UUID PRIMARY KEY,
  idempotency_key TEXT UNIQUE,
  order_id TEXT,
  product TEXT,
  product_name TEXT,
  category TEXT,
  return_reason TEXT,
  normalized_reason TEXT,
  cost INTEGER,
  approved_flag BOOLEAN,
  store_name TEXT,
  date TIMESTAMP,
  created_at TIMESTAMP
)
```

---

### 3.3 RAG Indexing Strategy

* **Chunk unit**: normalized return reason
* **Embedding model**: `all-MiniLM-L6-v2`
* **Metadata**:

  * product
  * store
  * category
  * date
* **Persistence**: FAISS saved to disk
* **Execution**: one-time batch job (`rag-indexer`)

> Indexing is **explicit**, not automatic, to avoid data corruption.

---

### 3.4 Data Quality Rules

| Rule              | Enforcement           |
| ----------------- | --------------------- |
| Required fields   | Schema validation     |
| Normalized reason | Deterministic mapping |
| Deduplication     | Idempotency key       |
| Language          | Future extension      |

---

## 4. Analytics & Forecasting

---

### 4.1 Analytics Capabilities

* Daily / weekly return trends
* Defect-driven returns
* Financial exposure estimation
* Store-level anomalies

---

### 4.2 Forecasting Target

| Parameter   | Value               |
| ----------- | ------------------- |
| Target      | Daily return volume |
| Horizon     | 30 days             |
| Granularity | Daily               |
| Metrics     | MAE, MAPE           |

---

### 4.3 Model Choice

| Model        | Why                      |
| ------------ | ------------------------ |
| Prophet      | Seasonality + robustness |
| Rolling mean | Baseline fallback        |

**Why not deep learning?**

* Limited data
* Interpretability required
* Faster iteration

---

### 4.4 Forecast Output

* Point estimate
* Confidence intervals
* Inline explanation in chat
* Optional Excel export

---

## 5. Deployment & Reliability

---

### 5.1 Dockerized Services

| Service       | Purpose                  |
| ------------- | ------------------------ |
| `api`         | FastAPI + coordinator    |
| `ui`          | Streamlit UI             |
| `rag-indexer` | One-time CSV → FAISS job |

---

### 5.2 Observability

| Area   | Approach              |
| ------ | --------------------- |
| Logs   | Structured logging    |
| Traces | Request-level tracing |
| Audits | Tool + prompt logs    |
| Costs  | Token accounting      |

---

### 5.3 Reliability Patterns

* Idempotent writes
* Safe retries
* Graceful degradation
* Explicit batch indexing

---

### 5.4 Security

* Encrypted secrets
* No direct LLM writes
* PII redaction
* Role-based agent access

---

## Section B — Agentic Implementation

---

### Implemented Agents

1. **Retrieval Agent**

   * CSV ingestion
   * DB writes
   * FAISS indexing
2. **Forecasting Agent**

   * Time-series prediction
3. **Report Agent**

   * Excel insights

---

### Conversation Rules

* Coordinator decides routing
* Agents are deterministic
* Writes require confirmation
* Forecasts are probabilistic

---

## AI Usage Disclosure

> AI tools (ChatGPT) were used for:
>
> * Architecture drafting
> * Boilerplate generation
> * Design review
>
> All system decisions, constraints, and validations were manually verified.

---

