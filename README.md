# Payment Ledger Backend

A portfolio-ready Python backend project for your GitHub that demonstrates backend design, financial data modeling, API development, testing, and deployment hygiene. The project is intentionally aligned with your resume background in FastAPI, PostgreSQL, REST APIs, Docker, and cloud-ready backend engineering.

## Why this project fits your resume

Your resume already shows:

- FastAPI + PostgreSQL backend work
- AWS and deployment experience
- API design and performance-focused backend engineering
- Production-minded full-stack project execution

This project strengthens that story by showing that you can build a payment-ledger backend with:

- double-entry accounting logic
- clean domain modeling
- transaction validation
- Dockerized local setup
- test coverage
- GitHub-ready documentation

## Project features

- `FastAPI` backend with OpenAPI docs
- `SQLAlchemy` data layer
- `PostgreSQL` for production-style local development
- `SQLite` fallback for quick local runs
- double-entry ledger validation
- account management APIs
- transaction posting APIs
- account balance calculation
- basic automated tests

## Architecture

The project uses a simple service-oriented structure:

```text
app/
  api/         # Route handlers
  core/        # Settings and config
  db/          # Engine and session management
  models/      # SQLAlchemy models
  schemas/     # Pydantic request/response models
  services/    # Business rules for ledger posting
tests/         # API tests
```

Core entities:

1. `Account`
2. `LedgerTransaction`
3. `LedgerEntry`

The ledger follows double-entry rules:

- every transaction must have at least two entries
- total debits must equal total credits
- each entry must point to a valid account
- the transaction currency must match the account currency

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

### 3. Create your environment file

```bash
cp .env.example .env
```

If you want the fastest local start, leave the app on SQLite by not setting `DATABASE_URL`.

If you want the stronger resume/demo setup, use PostgreSQL in `.env`:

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

## How to explain this project in interviews

You can describe it like this:

> I built a payment ledger backend in Python using FastAPI and PostgreSQL. I modeled a double-entry ledger system with accounts, transactions, and ledger entries, added validation to ensure balanced postings, exposed REST APIs for transaction processing and balances, containerized the stack with Docker, and added tests so it was ready for GitHub and portfolio review.

## Suggested GitHub repo name

`payment-ledger-backend-python`

## Suggested GitHub description

`A FastAPI and PostgreSQL payment ledger backend with double-entry accounting, tests, and Docker support.`

## Suggested resume bullet after you finish polishing

- Built a payment ledger backend in Python using FastAPI, SQLAlchemy, and PostgreSQL, implementing double-entry transaction posting, account balance APIs, Docker-based local infrastructure, and automated tests for financial workflow validation.

## GitHub publishing steps

### Option A: Push with Git if you already created an empty repo on GitHub

```bash
git add .
git commit -m "Build payment ledger backend project"
git branch -M main
git remote add origin <YOUR_GITHUB_REPO_URL>
git push -u origin main
```

### Option B: Create a repo in the GitHub web UI first

1. Go to GitHub and create a new repository named `payment-ledger-backend-python`
2. Keep it empty
3. Copy the repo URL
4. Run the commands from Option A

## Next improvements you can add

- JWT-based authentication for merchant/admin roles
- idempotency keys for payment APIs
- webhook event logging
- transaction reversal endpoint
- Alembic migrations
- CI with GitHub Actions
- deployment to Render, Railway, or AWS ECS

## Portfolio value

This project is strong because it signals:

- backend engineering maturity
- API and database design skill
- production-minded project structure
- financial-system style validation logic
- readiness for software engineer and backend engineer internships/full-time roles

