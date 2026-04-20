# LedgerFlow

A portfolio-ready payment ledger backend built with Python, FastAPI, SQLAlchemy, and PostgreSQL. LedgerFlow demonstrates backend system design, double-entry accounting logic, REST API development, financial transaction validation, Docker-based local setup, and automated testing.

## Overview

LedgerFlow simulates the core of a payment ledger system used in fintech, wallet, or settlement platforms. Instead of storing only a final balance, it records every payment as a set of balanced debit and credit entries across accounts.

This project allows you to:

- create and manage ledger accounts
- post balanced payment transactions
- store debit and credit entries
- calculate account balances
- validate transaction integrity using double-entry accounting rules

## Why This Project

Payment systems require correctness, traceability, and strong business validation. This project shows how to build a backend that is not just CRUD-based, but designed around financial correctness.

LedgerFlow is a strong portfolio project because it demonstrates:

- backend engineering with Python
- REST API design with FastAPI
- relational database modeling with PostgreSQL
- financial workflow validation
- production-style local development with Docker
- automated testing for critical business logic

## Tech Stack

- Python
- FastAPI
- SQLAlchemy
- PostgreSQL
- SQLite
- Pydantic
- Docker
- Pytest

## Features

- FastAPI backend with OpenAPI documentation
- SQLAlchemy-based data layer
- PostgreSQL for production-style local development
- SQLite fallback for quick local runs
- double-entry ledger validation
- account management APIs
- transaction posting APIs
- account balance calculation
- automated tests for core ledger workflows

## Architecture

The project uses a clean service-oriented structure:

```text
app/
  api/         # Route handlers
  core/        # Configuration and settings
  db/          # Database engine and session management
  models/      # SQLAlchemy ORM models
  schemas/     # Pydantic request and response schemas
  services/    # Ledger business logic
tests/         # Automated API tests
```


## Step-by-step guide

### 1. Create and activate a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Install the project

```bash
pip install -e ".[dev]"
```

### 3. Create environment file

```bash
cp .env.example .env
```


```env
DATABASE_URL=postgresql+psycopg://ledger_user:ledger_password@localhost:5432/payment_ledger
APP_NAME=Payment Ledger Backend
API_V1_PREFIX=/api/v1
```

### 4. Start PostgreSQL with Docker

```bash
docker compose up db -d
```

### 5. Run the API locally

```bash
uvicorn app.main:app --reload
```

Open:

- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`
- Health check: `http://127.0.0.1:8000/health`

### 6. Run tests

```bash
pytest
```

## Example API flow

### Create accounts

```bash
curl -X POST http://127.0.0.1:8000/api/v1/accounts \
  -H "Content-Type: application/json" \
  -d '{
    "name": "User Wallet",
    "account_type": "asset",
    "currency": "USD"
  }'
```

```bash
curl -X POST http://127.0.0.1:8000/api/v1/accounts \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Merchant Settlement",
    "account_type": "liability",
    "currency": "USD"
  }'
```

### Post a payment transaction

Replace the `account_id` values with the IDs returned above.

```bash
curl -X POST http://127.0.0.1:8000/api/v1/transactions \
  -H "Content-Type: application/json" \
  -d '{
    "reference": "PAY-1001",
    "description": "Wallet payment capture",
    "currency": "USD",
    "entries": [
      {
        "account_id": "ACCOUNT_ID_1",
        "direction": "debit",
        "amount": "125.00"
      },
      {
        "account_id": "ACCOUNT_ID_2",
        "direction": "credit",
        "amount": "125.00"
      }
    ]
  }'
```

### Check account balance

```bash
curl http://127.0.0.1:8000/api/v1/accounts/ACCOUNT_ID_1/balance
```



