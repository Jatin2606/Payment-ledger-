import hashlib
import json
from decimal import Decimal
from uuid import UUID

from sqlalchemy import case, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.models.account import Account, AccountStatus, AccountType
from app.models.ledger import EntryDirection, LedgerEntry, LedgerTransaction
from app.schemas.account import AccountBalanceRead, AccountCreate
from app.schemas.ledger import TransactionCreate


class LedgerService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create_account(self, payload: AccountCreate) -> Account:
        existing = self.db.scalar(select(Account).where(Account.name == payload.name))
        if existing is not None:
            raise ValueError("Account name already exists")

        account = Account(
            name=payload.name,
            account_type=payload.account_type,
            currency=payload.currency.upper(),
        )
        self.db.add(account)
        self.db.commit()
        self.db.refresh(account)
        return account

    def list_accounts(self) -> list[Account]:
        return list(self.db.scalars(select(Account).order_by(Account.created_at.desc())).all())

    def get_account(self, account_id: UUID) -> Account | None:
        return self.db.get(Account, str(account_id))

    def get_account_balance(self, account_id: UUID) -> AccountBalanceRead | None:
        account = self.get_account(account_id)
        if account is None:
            return None

        signed_amount = case(
            (
                Account.account_type.in_([AccountType.ASSET, AccountType.EXPENSE]),
                case(
                    (LedgerEntry.direction == EntryDirection.DEBIT, LedgerEntry.amount),
                    else_=-LedgerEntry.amount,
                ),
            ),
            else_=case(
                (LedgerEntry.direction == EntryDirection.CREDIT, LedgerEntry.amount),
                else_=-LedgerEntry.amount,
            ),
        )

        balance_query = (
            select(func.coalesce(func.sum(signed_amount), 0))
            .select_from(LedgerEntry)
            .join(Account, Account.id == LedgerEntry.account_id)
            .where(LedgerEntry.account_id == str(account_id))
        )
        balance = self.db.scalar(balance_query) or Decimal("0.00")
        return AccountBalanceRead(account_id=UUID(account.id), currency=account.currency, balance=balance)

    def post_transaction(self, payload: TransactionCreate) -> LedgerTransaction:
        account_ids = [str(entry.account_id) for entry in payload.entries]
        debit_total = sum(
            entry.amount for entry in payload.entries if entry.direction == EntryDirection.DEBIT
        )
        currency = payload.currency.upper()
        request_fingerprint = self._build_request_fingerprint(payload)

        try:
            if payload.idempotency_key:
                existing_by_idempotency = self.db.scalar(
                    select(LedgerTransaction)
                    .where(LedgerTransaction.idempotency_key == payload.idempotency_key)
                    .options(selectinload(LedgerTransaction.entries))
                )
                if existing_by_idempotency is not None:
                    if existing_by_idempotency.request_fingerprint != request_fingerprint:
                        raise ValueError("Idempotency key has already been used for a different request")
                    return existing_by_idempotency

            existing_reference = self.db.scalar(
                select(LedgerTransaction).where(LedgerTransaction.reference == payload.reference)
            )
            if existing_reference is not None:
                raise ValueError("Reference already exists")

            accounts = list(
                self.db.scalars(
                    select(Account)
                    .where(Account.id.in_(account_ids))
                    .order_by(Account.id)
                    .with_for_update()
                ).all()
            )
            if len(accounts) != len(set(account_ids)):
                raise ValueError("One or more accounts do not exist")

            account_map = {account.id: account for account in accounts}
            for account_id in account_ids:
                account = account_map[account_id]
                if account.status != AccountStatus.ACTIVE:
                    raise ValueError(f"Account {account.name} is inactive")
                if account.currency != currency:
                    raise ValueError(f"Account {account.name} does not support {currency}")

            transaction = LedgerTransaction(
                reference=payload.reference,
                idempotency_key=payload.idempotency_key,
                request_fingerprint=request_fingerprint,
                description=payload.description,
                currency=currency,
                total_amount=debit_total,
            )

            for entry in payload.entries:
                transaction.entries.append(
                    LedgerEntry(
                        account_id=str(entry.account_id),
                        direction=entry.direction,
                        amount=entry.amount,
                    )
                )

            self.db.add(transaction)
            self.db.commit()
            self.db.refresh(transaction)
            return self.get_transaction(UUID(transaction.id))  # type: ignore[return-value]
        except IntegrityError as exc:
            self.db.rollback()
            if payload.idempotency_key:
                existing_by_idempotency = self.db.scalar(
                    select(LedgerTransaction)
                    .where(LedgerTransaction.idempotency_key == payload.idempotency_key)
                    .options(selectinload(LedgerTransaction.entries))
                )
                if (
                    existing_by_idempotency is not None
                    and existing_by_idempotency.request_fingerprint == request_fingerprint
                ):
                    return existing_by_idempotency
            raise ValueError("Concurrent write conflict detected; retry the request") from exc
        except Exception:
            self.db.rollback()
            raise

    def list_transactions(self) -> list[LedgerTransaction]:
        statement = (
            select(LedgerTransaction)
            .order_by(LedgerTransaction.created_at.desc())
        )
        return list(self.db.scalars(statement).all())

    def get_transaction(self, transaction_id: UUID) -> LedgerTransaction | None:
        statement = (
            select(LedgerTransaction)
            .options(selectinload(LedgerTransaction.entries))
            .where(LedgerTransaction.id == str(transaction_id))
        )
        return self.db.scalar(statement)

    @staticmethod
    def _build_request_fingerprint(payload: TransactionCreate) -> str:
        serialized_entries = [
            {
                "account_id": str(entry.account_id),
                "direction": entry.direction.value,
                "amount": str(entry.amount),
            }
            for entry in payload.entries
        ]
        request_body = {
            "reference": payload.reference,
            "description": payload.description,
            "currency": payload.currency.upper(),
            "entries": serialized_entries,
        }
        return hashlib.sha256(json.dumps(request_body, sort_keys=True).encode("utf-8")).hexdigest()
