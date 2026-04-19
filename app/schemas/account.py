from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, Field

from app.models.account import AccountStatus, AccountType


class AccountCreate(BaseModel):
    name: str = Field(min_length=3, max_length=120)
    account_type: AccountType
    currency: str = Field(default="USD", min_length=3, max_length=3)


class AccountRead(BaseModel):
    id: UUID
    name: str
    account_type: AccountType
    currency: str
    status: AccountStatus
    created_at: datetime

    model_config = {"from_attributes": True}


class AccountBalanceRead(BaseModel):
    account_id: UUID
    currency: str
    balance: Decimal

