#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"
echo "=== Invoice Ledger Setup ==="
echo "Root: $ROOT_DIR"
echo ""

# ---------- Data Layer (dbt + DuckDB) ----------
echo "[1/4] Setting up Python virtual environment..."
cd "$ROOT_DIR"
python3 -m venv .venv
source .venv/bin/activate
pip install --quiet --upgrade pip
pip install --quiet -r backend/requirements-dev.txt

echo "[2/4] Running dbt pipeline (seed → build → test)..."
cd "$ROOT_DIR/data"
dbt deps --profiles-dir . --target dev
dbt seed --profiles-dir . --target dev
dbt run --profiles-dir . --target dev
dbt test --profiles-dir . --target dev
echo "  ✓ dbt pipeline complete. Database: $ROOT_DIR/data/dev.duckdb"

# ---------- Backend ----------
echo "[3/4] Backend ready."
echo "  Run: cd $ROOT_DIR && source .venv/bin/activate && uvicorn backend.app.main:app --reload --port 8000"
echo "  API docs: http://localhost:8000/docs"

# ---------- Frontend ----------
echo "[4/4] Setting up frontend..."
cd "$ROOT_DIR/frontend"
npm install --silent
echo "  Run: cd $ROOT_DIR/frontend && npm run dev"
echo "  App: http://localhost:5173"

echo ""
echo "=== Setup Complete ==="
echo ""
echo "To start the stack:"
echo "  Terminal 1: cd $ROOT_DIR && source .venv/bin/activate && uvicorn backend.app.main:app --reload --port 8000"
echo "  Terminal 2: cd $ROOT_DIR/frontend && npm run dev"
echo ""
echo "Or use Docker: docker compose up --build"
