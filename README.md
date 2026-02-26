# Invoice Ledger — Walking Skeleton

A self-contained, full-stack vertical slice of an **Invoice Ledger** feature demonstrating clean separation of concerns, strict data contracts, and idempotent data transformations.

## Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Data** | dbt + DuckDB | Transform raw CSV seeds → query-ready mart |
| **Backend** | FastAPI + Pydantic v2 | Serve mart data with a strict, versioned contract |
| **Frontend** | React 18 + TypeScript (strict) | Present data with full type safety |
| **Infra** | Docker Compose | Production (nginx) and development modes |

---

## Quick Start

### Production (Docker)

```bash
docker compose up --build
```

- **Frontend:** http://localhost (port 80, nginx serving static build)
- **API:** http://localhost:8000/v1/invoices
- **API Docs:** http://localhost:8000/docs
- **Health Check:** http://localhost:8000/health

Frontend is built as optimized static assets and served via nginx with gzip and API proxy.
Backend runs uvicorn with 2 workers. Both services have `restart: unless-stopped`.

### Development (Docker)

```bash
docker compose -f docker-compose.dev.yml up --build
```

- **Frontend:** http://localhost:5173 (Vite dev server with HMR)
- **API:** http://localhost:8000/v1/invoices

### Local Development (without Docker)

Prerequisites: Python 3.11+, Node.js 18+

```bash
# 1. Setup (idempotent)
chmod +x setup.sh
./setup.sh

# 2. Start backend (Terminal 1)
source .venv/bin/activate
uvicorn backend.app.main:app --reload --port 8000

# 3. Start frontend (Terminal 2)
cd frontend && npm run dev
```

---

## Architecture

### Directory Structure

```
├── data/                           # dbt project (DuckDB)
│   ├── dbt_project.yml
│   ├── profiles.yml
│   ├── macros/
│   │   └── generate_schema_name.sql  # Clean schema naming override
│   ├── seeds/                      # Mock CSV data (raw input)
│   │   ├── raw_customers.csv
│   │   ├── raw_invoices.csv
│   │   ├── raw_line_items.csv
│   │   └── raw_payments.csv
│   └── models/
│       ├── staging/                # Layer 1: Type-cast, no logic
│       │   ├── stg_customers.sql
│       │   ├── stg_invoices.sql
│       │   ├── stg_line_items.sql
│       │   └── stg_payments.sql
│       ├── intermediate/           # Layer 2: Business logic
│       │   ├── int_invoice_totals.sql
│       │   └── int_payment_summary.sql
│       └── marts/                  # Layer 3: Query-ready output
│           └── mart_invoice_ledger.sql
│
├── backend/                        # FastAPI application
│   ├── app/
│   │   ├── main.py                 # App factory + CORS + health check
│   │   ├── routes.py               # Versioned endpoint (GET /v1/invoices)
│   │   ├── schemas.py              # Pydantic contracts (frozen, strict)
│   │   └── database.py             # Read-only DuckDB access
│   └── tests/
│       ├── test_api_integration.py # Full-stack integration tests
│       └── test_schemas.py         # Contract validation tests
│
├── frontend/                       # React + TypeScript
│   └── src/
│       ├── types/invoice.ts        # TypeScript types mirroring Pydantic
│       ├── api/invoices.ts         # Fetch + runtime type guard
│       ├── hooks/useInvoiceLedger.ts
│       ├── components/
│       │   ├── InvoiceLedger.tsx    # Container (state orchestration)
│       │   ├── InvoiceTable.tsx     # Presentation (table layout)
│       │   ├── InvoiceRow.tsx       # Presentation (single row)
│       │   └── StatusBadge.tsx      # Presentation (status pill)
│       └── utils/formatters.ts     # Pure formatting functions
│
├── docker-compose.yml              # Production (nginx + uvicorn workers)
├── docker-compose.dev.yml          # Development (Vite HMR + uvicorn)
├── Dockerfile.backend
├── Dockerfile.frontend             # Multi-stage: build → nginx
├── Dockerfile.dev.frontend         # Vite dev server
├── nginx.conf                      # Production reverse proxy config
└── setup.sh                        # Local setup script
```

---

## Architectural Decisions

### 1. Why These Boundaries?

The system is divided into three layers with a strict rule: **each layer has exactly one job.**

| Layer | Responsibility | What It Does NOT Do |
|-------|---------------|-------------------|
| **dbt (Data)** | All data transformations, business logic, financial calculations | Does not serve HTTP, does not render UI |
| **FastAPI (Backend)** | Enforce the outgoing contract, serve data, handle HTTP concerns | Does not compute financials, does not transform data |
| **React (Frontend)** | Present data, handle user interaction | Does not fetch raw data directly from DB, does not compute totals |

**Why?** This ensures that every piece of logic has a single canonical home. Financial calculations live in dbt SQL — they're version-controlled, tested, and auditable. The API layer is a "pass-through with a bouncer" — it validates shape but never mutates or computes. The frontend trusts the contract and focuses purely on presentation.

### 2. dbt Three-Layer Model

```
Seeds (CSV) → Staging → Intermediate → Marts
```

- **Staging (`stg_*`):** 1:1 mapping to raw tables. Purpose: type-casting and normalization only. These are materialized as **views** because they add no new data — just structural cleanliness. If any upstream schema changes, staging models break immediately and visibly.

- **Intermediate (`int_*`):** This is where business logic lives. `int_invoice_totals` computes `subtotal`, `tax_amount`, and `total_amount` from line items. `int_payment_summary` aggregates payments per invoice. These are isolated so the logic can be tested, reused, and reasoned about independently.

- **Marts (`mart_*`):** The denormalized, wide, query-ready table consumed by the API. Materialized as a **table** for stable, fast reads. The mart is a pure join of staged data + intermediate computations. It adds no new logic — only composition.

### 3. Idempotency

**Every operation in this system is idempotent:**

- **`dbt seed`**: Loads CSVs into the database. Running it again replaces the data with the same values — no duplication, no side effects.
- **`dbt run`**: Rebuilds all models. Staging views are recreated, intermediate views are recreated, and the mart table is fully replaced (`CREATE OR REPLACE TABLE`). The output is always a pure function of the input data.
- **`dbt test`**: Read-only assertions. Running tests never modifies data.
- **`GET /v1/invoices`**: A GET request with no side effects. The endpoint reads from a read-only DuckDB connection — it cannot modify the database even if there were a bug. Same request always returns the same result for the same database state.
- **Frontend fetch**: Pure data retrieval with no server-side state changes.

### 4. Zero Hidden Side Effects

- **Database connection is read-only**: The FastAPI layer opens DuckDB in `read_only=True` mode. This is an architectural constraint, not just a convention.
- **Pydantic models are frozen**: Once created, response objects cannot be mutated. This prevents any middleware or serialization step from accidentally modifying data.
- **Pydantic strict mode**: No implicit type coercion. If DuckDB returns an unexpected type, the request fails loudly rather than silently converting.
- **No ORM, no session state**: The backend is stateless. Each request opens a connection, reads, validates, and returns. There is no shared mutable state.
- **Frontend runtime type guard**: The API client validates the response envelope shape at runtime, catching contract drift before it reaches components.

### 5. Versioned API Contract

The endpoint lives at `/v1/invoices`. The `/v1/` prefix is an explicit versioning strategy:

- Breaking changes (field removals, type changes) would be introduced at `/v2/`
- Consumers are never surprised by schema drift
- The Pydantic `InvoiceLedgerResponse` model serves as the canonical contract definition
- The TypeScript `InvoiceLedgerResponse` interface mirrors it exactly

### 6. Type Safety Chain

```
dbt schema tests → Pydantic strict model → TypeScript interface → Runtime guard
```

Data integrity is enforced at every boundary:
1. **dbt tests** ensure data quality (`unique`, `not_null`, `accepted_values`, `relationships`)
2. **Pydantic** validates every row before it leaves the API
3. **TypeScript** enforces compile-time correctness in the frontend
4. **Runtime guard** validates the JSON response shape before it enters React state

---

## Running Tests

### dbt Tests
```bash
cd data && dbt test --profiles-dir . --target dev
```

### Backend Tests
```bash
python -m pytest backend/tests/ -v
```

### Frontend Type Check
```bash
cd frontend && npx tsc --noEmit
```

---

## Design Trade-offs

| Decision | Trade-off | Rationale |
|----------|----------|-----------|
| DuckDB (embedded) | No multi-writer support | Perfect for read-heavy analytics; zero infrastructure overhead for a walking skeleton |
| No ORM | More manual SQL | Cleaner separation; dbt handles all SQL; the API just reads |
| No state management library (React) | No cache/optimistic updates | Unnecessary complexity for a read-only ledger; `useState` + `useEffect` is sufficient |
| Frozen Pydantic models | Slightly more memory for copies | Guarantees immutability at the contract level |
| CSS without framework | More CSS to write | No build-time dependency; styles are small and purpose-built |
