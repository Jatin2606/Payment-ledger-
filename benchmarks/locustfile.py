import os
import uuid

from locust import HttpUser, between, task

WALLET_ACCOUNT_ID = os.environ["WALLET_ACCOUNT_ID"]
SETTLEMENT_ACCOUNT_ID = os.environ["SETTLEMENT_ACCOUNT_ID"]


class LedgerUser(HttpUser):
    wait_time = between(0.05, 0.2)

    @task
    def post_transaction(self) -> None:
        request_id = uuid.uuid4()
        payload = {
            "reference": f"PAY-{request_id}",
            "idempotency_key": f"IK-{request_id}",
            "description": "Concurrent payment benchmark",
            "currency": "USD",
            "entries": [
                {"account_id": WALLET_ACCOUNT_ID, "direction": "debit", "amount": "10.00"},
                {
                    "account_id": SETTLEMENT_ACCOUNT_ID,
                    "direction": "credit",
                    "amount": "10.00",
                },
            ],
        }
        self.client.post("/api/v1/transactions", json=payload)

