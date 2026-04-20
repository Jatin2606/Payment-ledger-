from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, Field, model_validator

from app.models.ledger import EntryDirection, TransactionStatus


class TransactionEntryCreate(BaseModel):
    account_id: UUID
    direction: EntryDirection
    amount: Decimal = Field(gt=0, decimal_places=2, max_digits=12)


class TransactionCreate(BaseModel):
    reference: str = Field(min_length=3, max_length=100)
    idempotency_key: str | None = Field(default=None, min_length=8, max_length=100)
    description: str = Field(min_length=3, max_length=255)
    currency: str = Field(default="USD", min_length=3, max_length=3)
    entries: list[TransactionEntryCreate] = Field(min_length=2)

    @model_validator(mode="after")
    def validate_balanced(self) -> "TransactionCreate":
        debit_total = sum(entry.amount for entry in self.entries if entry.direction == EntryDirection.DEBIT)
        credit_total = sum(entry.amount for entry in self.entries if entry.direction == EntryDirection.CREDIT)
        if debit_total != credit_total:
            raise ValueError("Transaction must be balanced: total debits must equal total credits")
        return self


class TransactionEntryRead(BaseModel):
    id: UUID
    account_id: UUID
    direction: EntryDirection
    amount: Decimal
    created_at: datetime

    model_config = {"from_attributes": True}


class TransactionListItem(BaseModel):
    id: UUID
    reference: str
    idempotency_key: str | None
    description: str
    currency: str
    total_amount: Decimal
    status: TransactionStatus
    created_at: datetime

    model_config = {"from_attributes": True}


class TransactionRead(TransactionListItem):
    entries: list[TransactionEntryRead]
