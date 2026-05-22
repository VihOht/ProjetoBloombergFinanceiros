#!/usr/bin/env python3
"""Seed script to populate the data_*.json files used by the app.

Run: python scripts/seed_data.py
"""
from datetime import date, timedelta
import random
import bcrypt
from utils import write_json


def _hash(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def main():
    # Users
    users = {
        "1": {"id": "1", "name": "Alice", "password": _hash("alicepass"), "active": True},
        "2": {"id": "2", "name": "Bob",   "password": _hash("bobpass"),   "active": True},
    }

    # Accounts (each belongs to a user)
    accounts = {
        "1": {"id": "1", "user_id": "1", "name": "Alice Checking", "balance": 0.0, "currency": "USD", "active": True},
        "2": {"id": "2", "user_id": "1", "name": "Alice Savings",  "balance": 0.0, "currency": "USD", "active": True},
        "3": {"id": "3", "user_id": "2", "name": "Bob Wallet",     "balance": 0.0, "currency": "USD", "active": True},
    }

    # Categories (scoped to accounts)
    categories = {
        "1": {"id": "1", "account_id": "1", "name": "Salary",     "type": "income",  "active": True},
        "2": {"id": "2", "account_id": "1", "name": "Groceries",  "type": "expense", "active": True},
        "3": {"id": "3", "account_id": "1", "name": "Entertainment","type": "expense", "active": True},
        "4": {"id": "4", "account_id": "2", "name": "Interest",   "type": "income",  "active": True},
        "5": {"id": "5", "account_id": "3", "name": "Cash",       "type": "income",  "active": True},
    }

    # Transactions (refer to account_id and category id)
    today = date.today()
    transactions = {}

    def add_tx(tx_id, account_id, ttype, amount, description, days_ago, category_id=""):
        d = (today - timedelta(days=days_ago)).isoformat()
        transactions[str(tx_id)] = {
            "id": str(tx_id),
            "account_id": str(account_id),
            "type": ttype,
            "amount": float(amount),
            "description": description,
            "category": str(category_id) if category_id else "",
            "date": d,
        }

    # Create many transactions for a usable user (Alice -> user_id 1, primary account 1)
    tx_id = 1
    income_categories = ["1"]  # Salary/freebie category for account 1
    expense_categories = ["2", "3"]  # Groceries, Entertainment

    # Generate 20 incomes for account 1
    for i in range(20):
        days_ago = random.randint(1, 365)
        amount = round(random.uniform(30.0, 5000.0) if i % 5 != 0 else random.uniform(500.0, 3000.0), 2)
        desc = "Salary" if i % 3 == 0 else "Income"
        cat = income_categories[0]
        add_tx(tx_id, 1, "income", amount, desc, days_ago, category_id=cat)
        tx_id += 1

    # Generate 15 expenses for account 1
    for i in range(15):
        days_ago = random.randint(1, 365)
        amount = round(random.uniform(5.0, 400.0), 2)
        desc = random.choice(["Supermarket", "Coffee", "Cinema", "Restaurant", "Shopping"])
        cat = random.choice(expense_categories)
        add_tx(tx_id, 1, "expense", amount, desc, days_ago, category_id=cat)
        tx_id += 1

    # A few transactions for Alice's savings (account 2)
    for i in range(3):
        days_ago = random.randint(1, 365)
        amount = round(random.uniform(1.0, 50.0), 2)
        add_tx(tx_id, 2, "income", amount, "Interest", days_ago, category_id="4")
        tx_id += 1

    # A couple transactions for Bob (account 3)
    add_tx(tx_id, 3, "income", 20.00, "Cash top-up", 2, category_id="5")
    tx_id += 1
    add_tx(tx_id, 3, "expense", 7.50, "Coffee", 1, category_id="")
    tx_id += 1

    # Compute balances per account from transactions
    balances = {}
    for tx in transactions.values():
        acc = tx["account_id"]
        balances.setdefault(acc, 0.0)
        if tx["type"] == "income":
            balances[acc] += tx["amount"]
        else:
            balances[acc] -= tx["amount"]

    for acc_id, acc in accounts.items():
        acc["balance"] = float(f"{balances.get(acc_id, 0.0):.2f}")

    # Sessions: no active session by default
    sessions = {}

    # Write all data files
    write_json("users", users)
    write_json("accounts", accounts)
    write_json("categories", categories)
    write_json("transactions", transactions)
    write_json("sessions", sessions)

    print("Seed data written to json/ directory")


if __name__ == "__main__":
    main()
