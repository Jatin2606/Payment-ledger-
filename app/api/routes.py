from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.account import AccountBalanceRead, AccountCreate, AccountRead
from app.schemas.ledger import (
    TransactionCreate,
    TransactionListItem,
    TransactionRead,
)
from app.services.ledger import LedgerService

router = APIRouter(tags=["ledger"])


@router.post("/accounts", response_model=AccountRead, status_code=status.HTTP_201_CREATED)
def create_account(payload: AccountCreate, db: Session = Depends(get_db)) -> AccountRead:
    service = LedgerService(db)
    try:
        return service.create_account(payload)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc


@router.get("/accounts", response_model=list[AccountRead])
def list_accounts(db: Session = Depends(get_db)) -> list[AccountRead]:
    service = LedgerService(db)
    return service.list_accounts()


@router.get("/accounts/{account_id}", response_model=AccountRead)
def get_account(account_id: UUID, db: Session = Depends(get_db)) -> AccountRead:
    service = LedgerService(db)
    account = service.get_account(account_id)
    if account is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found")
    return account


@router.get("/accounts/{account_id}/balance", response_model=AccountBalanceRead)
def get_account_balance(account_id: UUID, db: Session = Depends(get_db)) -> AccountBalanceRead:
    service = LedgerService(db)
    balance = service.get_account_balance(account_id)
    if balance is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found")
    return balance


@router.post(
    "/transactions",
    response_model=TransactionRead,
    status_code=status.HTTP_201_CREATED,
)
def create_transaction(
    payload: TransactionCreate,
    db: Session = Depends(get_db),
) -> TransactionRead:
    service = LedgerService(db)
    try:
        return service.post_transaction(payload)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc


@router.get("/transactions", response_model=list[TransactionListItem])
def list_transactions(db: Session = Depends(get_db)) -> list[TransactionListItem]:
    service = LedgerService(db)
    return service.list_transactions()


@router.get("/transactions/{transaction_id}", response_model=TransactionRead)
def get_transaction(transaction_id: UUID, db: Session = Depends(get_db)) -> TransactionRead:
    service = LedgerService(db)
    transaction = service.get_transaction(transaction_id)
    if transaction is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Transaction not found")
    return transaction
