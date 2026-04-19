from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.db.session import get_db
from app.main import app


@pytest.fixture()
def client() -> Generator[TestClient, None, None]:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    Base.metadata.create_all(bind=engine)

    def override_get_db() -> Generator[Session, None, None]:
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def test_create_balanced_transaction_and_fetch_balance(client: TestClient) -> None:
    sender = client.post(
        "/api/v1/accounts",
        json={"name": "User Wallet", "account_type": "asset", "currency": "USD"},
    )
    receiver = client.post(
        "/api/v1/accounts",
        json={"name": "Merchant Settlement", "account_type": "liability", "currency": "USD"},
    )

    sender_id = sender.json()["id"]
    receiver_id = receiver.json()["id"]

    transaction = client.post(
        "/api/v1/transactions",
        json={
            "reference": "PAY-1001",
            "description": "Wallet payment capture",
            "currency": "USD",
            "entries": [
                {"account_id": sender_id, "direction": "debit", "amount": "125.00"},
                {"account_id": receiver_id, "direction": "credit", "amount": "125.00"},
            ],
        },
    )

    assert transaction.status_code == 201
    assert transaction.json()["total_amount"] == "125.00"

    balance = client.get(f"/api/v1/accounts/{sender_id}/balance")
    assert balance.status_code == 200
    assert balance.json()["balance"] == "125.00"


def test_reject_unbalanced_transaction(client: TestClient) -> None:
    cash = client.post(
        "/api/v1/accounts",
        json={"name": "Cash", "account_type": "asset", "currency": "USD"},
    )
    revenue = client.post(
        "/api/v1/accounts",
        json={"name": "Revenue", "account_type": "revenue", "currency": "USD"},
    )

    response = client.post(
        "/api/v1/transactions",
        json={
            "reference": "PAY-1002",
            "description": "Broken transfer",
            "currency": "USD",
            "entries": [
                {"account_id": cash.json()["id"], "direction": "debit", "amount": "100.00"},
                {"account_id": revenue.json()["id"], "direction": "credit", "amount": "99.00"},
            ],
        },
    )

    assert response.status_code == 422
