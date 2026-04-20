import argparse
import os
from pathlib import Path

from app.db.base import Base
from app.db.session import SessionLocal, engine
from app.models.account import Account, AccountType


def main() -> None:
    parser = argparse.ArgumentParser(description="Seed benchmark accounts for LedgerFlow.")
    parser.add_argument("--currency", default="USD")
    args = parser.parse_args()

    project_root = Path(__file__).resolve().parents[1]
    os.chdir(project_root)

    Base.metadata.create_all(bind=engine)

    with SessionLocal() as db:
        account_specs = [
            ("Benchmark Wallet", AccountType.ASSET),
            ("Benchmark Settlement", AccountType.LIABILITY),
        ]
        created = []
        for name, account_type in account_specs:
            existing = db.query(Account).filter(Account.name == name).one_or_none()
            if existing is None:
                account = Account(name=name, account_type=account_type, currency=args.currency.upper())
                db.add(account)
                db.flush()
                created.append(account)
            else:
                created.append(existing)
        db.commit()
        wallet_id = created[0].id
        settlement_id = created[1].id

    print(f"WALLET_ACCOUNT_ID={wallet_id}")
    print(f"SETTLEMENT_ACCOUNT_ID={settlement_id}")


if __name__ == "__main__":
    main()
