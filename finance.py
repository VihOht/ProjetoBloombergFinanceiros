import bcrypt
from utils import clear_screen, print_colored, read_json, append_json, write_json
import re
import matplotlib 
matplotlib.use("Agg")          # non-interactive backend (safe for CLI)
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import seaborn as sns
from datetime import datetime, date
from collections import defaultdict

USER_MODEL = {
    "id": "",
    "name": "",
    "password": "",
    "active": True,
}

ACCOUNT_MODEL = {
    "id": "",
    "user_id": "",
    "name": "",
    "balance": 0.0,
    "currency": "USD",
    "active": True,
}

TRANSACTION_MODEL = {
    "id": "",
    "account_id": "",
    "type": "",  # "income" or "expense"
    "amount": 0.0,
    "description": "",
    "category": "",  # stores category id (optional)
    "date": "",
}

CATEGORY_MODEL = {
    "id": "",
    "account_id": "",
    "name": "",
    "type": "",  # "income" or "expense"
    "active": True,
}


class userManager:
    @staticmethod
    def create_user(name: str, password: str) -> dict:
        #hash the password
        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        user = USER_MODEL.copy()
        user["id"] = str(len(read_json("users")) + 1)
        user["name"] = name
        user["password"] = hashed_password
        append_json("users", {user["id"]: user})
        return user
    
    @staticmethod
    def authenticate_user(name: str, password: str) -> bool:
        users = read_json("users")
        for user in users.values():
            if user["name"] == name and bcrypt.checkpw(password.encode('utf-8'), user["password"].encode('utf-8')):
                return user["id"]
        return None
    
    @staticmethod
    def get_user(id: str) -> dict:
        users = read_json("users")
        return users.get(id)
    
    @staticmethod
    def update_user(id: str, name: str = None, password: str = None) -> dict:
        users = read_json("users")
        user = users.get(id)
        if not user:
            return None
        if name:
            user["name"] = name
        if password:
            user["password"] = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        append_json("users", {id: user})
        return user
    
    @staticmethod
    def login() -> bool:
        name = input("Enter your username: ")
        password = input("Enter your password: ")
        clear_screen(2)
        if (user_id := userManager.authenticate_user(name, password)):
            print_colored("Login successful!", ["b-green"])
            return user_id
        else:
            print_colored("Invalid username or password. Please try again.", ["b-red"])
            return None
    
    @staticmethod
    def create_session(user_id: str, account_id: str, name: str) -> None:
        session = {"user_id": user_id, "account_id": account_id, "name": name}
        write_json("sessions", session)
    
    @staticmethod
    def get_session() -> str:
        sessions = read_json("sessions")
        return sessions
    
    @staticmethod
    def logout() -> None:
        write_json("sessions", {})
        print_colored("Logged out successfully!", ["b-green"])
        
    @staticmethod
    def register() -> None:
        name = input("Enter your desired username: ")
        password = input("Enter your desired password: ")
        userManager.create_user(name, password)
        print_colored("Registration successful! You can now log in.", ["b-green"])
        
    @staticmethod
    def create_account_ppt() -> None:
        user = USER_MODEL.copy()
        user["id"] = str(len(read_json("users")) + 1)
        user["name"] = input("Enter the name: ")
        password = input("Enter the password: ")
        user["password"] = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        
        append_json("users", {user["id"]: user})
        print_colored("User created successfully!", ["b-green"])
        
    @staticmethod
    def list_users_ppt() -> None:
        users = read_json("users")
        for user in users.values():
            print_colored(f"ID: {user['id']}, Name: {user['name']}, Active: {user['active']}", ["b-white"])           
    
    @staticmethod
    def get_user_ppt() -> None:
        user_id = input("Enter the user ID: ")
        user = userManager.get_user(user_id)
        if user:
            print_colored(f"ID: {user['id']}, Name: {user['name']}, Active: {user['active']}", ["b-white"])
        else:
            print_colored("User not found.", ["b-red"])
    
    @staticmethod
    def update_user_ppt() -> None:
        user_id = input("Enter the user ID: ")
        user = userManager.get_user(user_id)
        if not user:
            print_colored("User not found.", ["b-red"])
            return
        name = input("Enter the new name (leave blank to keep current): ")
        password = input("Enter the new password (leave blank to keep current): ")
        updated_user = userManager.update_user(user_id, name if name else None, password if password else None)
        if updated_user:
            print_colored("User updated successfully!", ["b-green"])
        else:
            print_colored("Failed to update user.", ["b-red"])
            
            
            
            
class accountManager:
    def create_account(user_id: str, name: str, currency: str = "USD") -> dict:
        account = ACCOUNT_MODEL.copy()
        account["id"] = str(len(read_json("accounts")) + 1)
        account["user_id"] = user_id
        account["name"] = name
        if not currency in ["USD", "EUR", "GBP", "JPY", "CNY", "BRL"]:
            print_colored("Invalid currency. Defaulting to USD.", ["b-red"])
            currency = "USD"
        account["currency"] = currency
        append_json("accounts", {account["id"]: account})
        return account
    
    def list_accounts(user_id: str) -> list[dict]:
        accounts = read_json("accounts")
        return [account for account in accounts.values() if account["user_id"] == user_id]

    def get_account(account_id: str, user_id: str = None) -> dict:
        accounts = read_json("accounts")
        account = accounts.get(account_id)
        if account and user_id is not None and account["user_id"] != user_id:
            return None
        return account

    def validate_account(account_id: str, user_id: str) -> bool:
        account = accountManager.get_account(account_id, user_id)
        return account is not None
    
    def update_account(account_id: str, name: str = None, balance: float = None, currency: str = None) -> dict:
        accounts = read_json("accounts")
        account = accounts.get(account_id)
        if not account:
            return None
        if name:
            account["name"] = name
        if balance is not None:
            account["balance"] = balance
        if currency:
            account["currency"] = currency
        append_json("accounts", {account_id: account})
        return account
    
    def delete_account(account_id: str) -> bool:
        accounts = read_json("accounts")
        if account_id in accounts:
            del accounts[account_id]
            write_json("accounts", accounts)
            return True
        return False
    
    def list_accounts_ppt(user_id: str) -> None:
        if user_id is None:
            print_colored("No user logged in.", ["b-red"])
            return

        accounts = accountManager.list_accounts(user_id)
        for account in accounts:
            print_colored(f"ID: {account['id']}, Name: {account['name']}, Balance: {account['currency']} {account['balance']} ", ["b-white"])
            
    def enter_account_ppt(user_id: str) -> None:
        account_id = input("Enter the account ID: ")
        account = accountManager.get_account(account_id, user_id)
        if account:
            print_colored(f"ID: {account['id']}, Name: {account['name']}, Balance: {account['currency']} {account['balance']} ", ["b-white"])
            return account_id
        else:
            print_colored("Account not found.", ["b-red"])
            return None
            
            
    def create_account_ppt(user_id: str) -> None:
        name = input("Enter the account name: ")
        currency = input("Enter the currency (default is USD): ") or "USD"
        accountManager.create_account(user_id, name, currency)
        print_colored("Account created successfully!", ["b-green"])
        
    def update_account_ppt(user_id: str) -> None:
        account_id = input("Enter the account ID: ")
        account = accountManager.get_account(account_id, user_id)
        if not account:
            print_colored("Account not found.", ["b-red"])
            return
        name = input("Enter the new name (leave blank to keep current): ")
        currency = input("Enter the new currency (leave blank to keep current): ") or None
        if currency and not currency in ["USD", "EUR", "GBP", "JPY", "CNY", "BRL"]:
            print_colored("Invalid currency. Keeping current currency.", ["b-red"])
            currency = None
        updated_account = accountManager.update_account(account_id, name if name else None, currency=currency)
        if updated_account:
            print_colored("Account updated successfully!", ["b-green"])
        else:
            print_colored("Failed to update account.", ["b-red"])
            
    def delete_account_ppt(user_id: str) -> None:
        account_id = input("Enter the account ID: ")
        if accountManager.delete_account(account_id):
            print_colored("Account deleted successfully!", ["b-green"])
        else:
            print_colored("Failed to delete account. Account not found.", ["b-red"])
    
    def update_account_balance(account_id: str) -> None:
        transactions = transactionManager.list_transactions(account_id)
        balance = sum(tx["amount"] for tx in transactions if tx["type"] == "income") - sum(tx["amount"] for tx in transactions if tx["type"] == "expense")
        accountManager.update_account(account_id, balance=balance)


class categoryManager:
    def create_category(account_id: str, name: str, type: str = "expense", user_id: str = None) -> dict:
        if user_id is not None and not accountManager.validate_account(account_id, user_id):
            print_colored("Invalid account for this user.", ["b-red"])
            return None
        category = CATEGORY_MODEL.copy()
        cats = read_json("categories")
        category["id"] = str(len(cats) + 1)
        category["account_id"] = account_id
        category["name"] = name
        if type not in ["income", "expense"]:
            print_colored("Invalid category type. Defaulting to 'expense'.", ["b-red"])
            type = "expense"
        category["type"] = type
        append_json("categories", {category["id"]: category})
        return category

    def list_categories(account_id: str | None = None, user_id: str | None = None) -> list[dict]:
        cats = read_json("categories")
        result = list(cats.values())
        if account_id is not None:
            result = [c for c in result if c.get("account_id") == account_id]
        if user_id is not None and account_id is None:
            # filter by accounts that belong to user
            user_accounts = accountManager.list_accounts(user_id)
            user_account_ids = {a["id"] for a in user_accounts}
            result = [c for c in result if c.get("account_id") in user_account_ids]
        return result

    def get_category(category_id: str) -> dict:
        cats = read_json("categories")
        return cats.get(category_id)

    def update_category(category_id: str, name: str = None, type: str = None, user_id: str | None = None) -> dict:
        cats = read_json("categories")
        cat = cats.get(category_id)
        if not cat:
            return None
        if user_id is not None:
            if not accountManager.validate_account(cat.get("account_id"), user_id):
                print_colored("You don't have permission to modify this category.", ["b-red"])
                return None
        if name:
            cat["name"] = name
        if type and type in ["income", "expense"]:
            cat["type"] = type
        append_json("categories", {category_id: cat})
        return cat

    def delete_category(category_id: str, user_id: str | None = None) -> bool:
        cats = read_json("categories")
        cat = cats.get(category_id)
        if not cat:
            return False
        if user_id is not None and not accountManager.validate_account(cat.get("account_id"), user_id):
            print_colored("You don't have permission to delete this category.", ["b-red"])
            return False
        del cats[category_id]
        write_json("categories", cats)
        return True

    def list_categories_ppt(account_id: str | None = None, user_id: str | None = None) -> None:
        cats = categoryManager.list_categories(account_id, user_id)
        if not cats:
            print_colored("No categories found.", ["b-red"])
            return
        for cat in cats:
            print_colored(f"ID: {cat['id']}, Name: {cat['name']}, Type: {cat.get('type')}", ["b-white"])
    
    # PPT helpers for interactive prompts
    def create_category_ppt(account_id: str, user_id: str = None) -> None:
        if not account_id:
            print_colored("No active account selected.", ["b-red"])
            return
        name = input("Enter the category name: ")
        type = input("Enter the category type (income/expense, default expense): ") or "expense"
        created = categoryManager.create_category(account_id, name, type, user_id)
        if created:
            print_colored("Category created successfully!", ["b-green"])
        else:
            print_colored("Failed to create category.", ["b-red"])

    def update_category_ppt(user_id: str = None) -> None:
        category_id = input("Enter the category ID: ")
        cat = categoryManager.get_category(category_id)
        if not cat:
            print_colored("Category not found.", ["b-red"])
            return
        name = input("Enter the new name (leave blank to keep current): ")
        type = input("Enter the new type (income/expense, leave blank to keep current): ") or None
        updated = categoryManager.update_category(category_id, name if name else None, type if type else None, user_id)
        if updated:
            print_colored("Category updated successfully!", ["b-green"])
        else:
            print_colored("Failed to update category.", ["b-red"])

    def delete_category_ppt(user_id: str = None) -> None:
        category_id = input("Enter the category ID to delete: ")
        if categoryManager.delete_category(category_id, user_id):
            print_colored("Category deleted successfully!", ["b-green"])
        else:
            print_colored("Failed to delete category.", ["b-red"])

class transactionManager:
    def create_transaction(account_id: str, user_id: str, type: str, amount: float, description: str, date: str, category: str = "") -> dict:
        if not accountManager.validate_account(account_id, user_id):
            print_colored("Invalid account. Please try again.", ["b-red"])
            return None
        if type not in ["income", "expense"]:
            print_colored("Invalid transaction type. Please enter 'income' or 'expense'.", ["b-red"])
            return None
        if amount <= 0:
            print_colored("Amount must be greater than zero. Please try again.", ["b-red"])
            return None
        if not date:
            print_colored("Date is required. Please try again.", ["b-red"])
            return None
        date_pattern = r"\d{4}-\d{2}-\d{2}"
        if not re.match(date_pattern, date):
            print_colored("Invalid date format. Please enter the date in YYYY-MM-DD format.", ["b-red"])
            return None
        transaction = TRANSACTION_MODEL.copy()
        transaction["id"] = str(len(read_json("transactions")) + 1)
        transaction["account_id"] = account_id
        transaction["type"] = type
        transaction["amount"] = amount
        transaction["description"] = description
        # validate category belongs to the same account (if provided)
        if category:
            cat = categoryManager.get_category(category)
            if not cat or cat.get("account_id") != account_id:
                print_colored("Invalid category for this account.", ["b-red"])
                return None
            if cat.get("type") and cat.get("type") != type:
                print_colored(f"Category type '{cat.get('type')}' does not match transaction type '{type}'.", ["b-red"])
                return None
            transaction["category"] = category
        else:
            transaction["category"] = ""
        transaction["date"] = date
        append_json("transactions", {transaction["id"]: transaction})
        accountManager.update_account_balance(transaction["account_id"])
        return transaction
    
    def list_transactions(account_id: str, user_id: str = None) -> list[dict]:
        transactions = read_json("transactions")
        if not accountManager.validate_account(account_id, user_id):
            print_colored("Invalid account. Please try again.", ["b-red"])
            return []
        return [transaction for transaction in transactions.values() if transaction["account_id"] == account_id]
    
    def get_transaction(transaction_id: str, account_id: str = None, user_id: str = None) -> dict:
        transactions = read_json("transactions")
        transaction = transactions.get(transaction_id)
        if account_id is not None and transaction and transaction["account_id"] != account_id:
            return None
        if user_id is not None and transaction and not accountManager.validate_account(transaction["account_id"], user_id):
            return None
        return transaction
    
    def update_transaction(transaction_id: str, account_id: str = None, user_id: str = None, type: str = None, amount: float = None, description: str = None, date: str = None, category: str = None) -> dict:
        transactions = read_json("transactions")
        transaction = transactions.get(transaction_id)
        if not transaction:
            return None
        if account_id is not None and transaction["account_id"] != account_id:
            return None
        if user_id is not None and not accountManager.validate_account(transaction["account_id"], user_id):
            return None
        if type is not None and type not in ["income", "expense"]:
            print_colored("Invalid transaction type. Please enter 'income' or 'expense'.", ["b-red"])
            return None
        if amount is not None and amount <= 0:
            print_colored("Amount must be greater than zero. Please try again.", ["b-red"])
            return None
        if date is not None:
            date_pattern = r"\d{4}-\d{2}-\d{2}"
            if not re.match(date_pattern, date):
                print_colored("Invalid date format. Please enter the date in YYYY-MM-DD format.", ["b-red"])
                return None
        if type:
            transaction["type"] = type
        if amount is not None:
            transaction["amount"] = amount
        if description:
            transaction["description"] = description
        if category is not None:
            # validate category ownership
            if category:
                cat = categoryManager.get_category(category)
                if not cat or cat.get("account_id") != transaction.get("account_id"):
                    print_colored("Invalid category for this account.", ["b-red"])
                    return None
                if cat.get("type") and cat.get("type") != type:
                    print_colored(f"Category type '{cat.get('type')}' does not match transaction type '{type}'.", ["b-red"])
                    return None
                transaction["category"] = category
            else:
                transaction["category"] = ""
        if date:
            transaction["date"] = date
        append_json("transactions", {transaction_id: transaction})
        accountManager.update_account_balance(transaction["account_id"])
        return transaction
    
    def delete_transaction(transaction_id: str, account_id: str = None, user_id: str = None) -> bool:
        transactions = read_json("transactions")
        transaction = transactions.get(transaction_id)
        if not transaction:
            return False
        if account_id is not None and transaction["account_id"] != account_id:
            return False
        if user_id is not None and not accountManager.validate_account(transaction["account_id"], user_id):
            return False
        if transaction_id in transactions:
            del transactions[transaction_id]
            write_json("transactions", transactions)
            accountManager.update_account_balance(transaction["account_id"])
            return True
        return False
    
    def list_transactions_ppt(account_id: str, user_id: str = None) -> None:
        transactions = transactionManager.list_transactions(account_id, user_id)
        account = accountManager.get_account(account_id, user_id)
        for transaction in transactions:
            cat_name = "Uncategorized"
            if transaction.get("category"):
                c = categoryManager.get_category(transaction.get("category"))
                cat_name = c.get("name") if c else cat_name
            elif transaction.get("description"):
                cat_name = transaction.get("description")
            if transaction["type"] == "income":
                print_colored(f"ID: {transaction['id']}, Type: {transaction['type']}, Category: {cat_name}, Amount: {account['currency']} {transaction['amount']}, Description: {transaction['description']}, Date: {transaction['date']}", ["b-green"])
            elif transaction["type"] == "expense":
                print_colored(f"ID: {transaction['id']}, Type: {transaction['type']}, Category: {cat_name}, Amount: {account['currency']} {transaction['amount']}, Description: {transaction['description']}, Date: {transaction['date']}", ["b-red"])

    def get_transaction_ppt(account_id: str, user_id: str = None) -> None:
        transaction_id = input("Enter the transaction ID: ")
        account_id = input("Enter the account ID: ")
        user_id = input("Enter the user ID: ")
        transaction = transactionManager.get_transaction(transaction_id, account_id, user_id)
        account = accountManager.get_account(account_id, user_id)
        if transaction:
            cat_name = "Uncategorized"
            if transaction.get("category"):
                c = categoryManager.get_category(transaction.get("category"))
                cat_name = c.get("name") if c else cat_name
            elif transaction.get("description"):
                cat_name = transaction.get("description")
            if transaction["type"] == "income":
                print_colored(f"ID: {transaction['id']}, Type: {transaction['type']}, Category: {cat_name}, Amount: {account['currency']} {transaction['amount']}, Description: {transaction['description']}, Date: {transaction['date']}", ["b-green"])
            elif transaction["type"] == "expense":
                print_colored(f"ID: {transaction['id']}, Type: {transaction['type']}, Category: {cat_name}, Amount: {account['currency']} {transaction['amount']}, Description: {transaction['description']}, Date: {transaction['date']}", ["b-red"])
        else:
            print_colored("Transaction not found.", ["b-red"])
    
    def create_transaction_ppt(account_id: str, user_id: str) -> None:
        type = input("Enter the transaction type (income/expense): ")
        amount = float(input("Enter the transaction amount: "))
        description = input("Enter the transaction description: ")
        # show categories for this account
        categories = [cat for cat in categoryManager.list_categories(account_id, user_id) if cat.get("type") == type]
        if categories:
            print_colored("Available categories for this account:", ["b-cyan"])
            for cat in categories:
                print_colored(f"ID: {cat['id']}, Name: {cat['name']}, Type: {cat.get('type')}", ["b-white"])
        else:
            print_colored("No categories found for this account. You can create categories in the category management section.", ["b-yellow"])
        category = input("Enter the transaction category ID (leave blank for none): ")
        if category:=categoryManager.get_category(category):
            if category.get("account_id") != account_id:
                print_colored("Invalid category for this account. Transaction will be created without a category.", ["b-red"])
                category = ""
            elif category.get("type") and category.get("type") != type:
                print_colored(f"Category type '{category.get('type')}' does not match transaction type '{type}'. Transaction will be created without a category.", ["b-red"])
                category = ""
        date = input("Enter the transaction date (YYYY-MM-DD): ")
        transactionManager.create_transaction(account_id, user_id, type, amount, description, date, category)
        print_colored("Transaction created successfully!", ["b-green"])
    
    def update_transaction_ppt(account_id: str, user_id: str = None) -> None:
        transaction_id = input("Enter the transaction ID: ")
        transaction = transactionManager.get_transaction(transaction_id, account_id, user_id)
        if not transaction:
            print_colored("Transaction not found.", ["b-red"])
            return
        type = input("Enter the new transaction type (income/expense, leave blank to keep current): ")
        amount_input = input("Enter the new transaction amount (leave blank to keep current): ")
        amount = float(amount_input) if amount_input else None
        description = input("Enter the new transaction description (leave blank to keep current): ")
        # show categories for this account
        categoryManager.list_categories_ppt(account_id, user_id)
        category = input("Enter the new transaction category ID (leave blank to keep current): ")
        date = input("Enter the new transaction date (YYYY-MM-DD, leave blank to keep current): ")
        updated_transaction = transactionManager.update_transaction(
            transaction_id,
            account_id,
            user_id,
            type if type else None,
            amount,
            description if description else None,
            date if date else None,
            category if category != "" else None,
        )
        if updated_transaction:
            print_colored("Transaction updated successfully!", ["b-green"])
        else:
            print_colored("Failed to update transaction.", ["b-red"])
        
    def delete_transaction_ppt(account_id: str, user_id: str = None) -> None:
        transaction_id = input("Enter the transaction ID: ")
        if transactionManager.delete_transaction(transaction_id, account_id, user_id):
            print_colored("Transaction deleted successfully!", ["b-green"])
        else:
            print_colored("Failed to delete transaction. Transaction not found.", ["b-red"])
    
    def generate_report_ppt(account_id: str, user_id: str = None) -> None:
        transactions = transactionManager.list_transactions(account_id, user_id)
        total_income = sum(transaction["amount"] for transaction in transactions if transaction["type"] == "income")
        total_expense = sum(transaction["amount"] for transaction in transactions if transaction["type"] == "expense")
        balance = total_income - total_expense
        accountManager.update_account(account_id, balance=balance)
        account = accountManager.get_account(account_id, user_id)
        print_colored(f"Total Income: {account['currency']} {total_income}", ["b-green"])
        print_colored(f"Total Expense: {account['currency']} {total_expense}", ["b-red"])
        print_colored(f"Balance: {account['currency']} {balance}", ["b-white"])

# ─────────────────────────────────────────────
# MODULE 2 — OVERVIEW / DASHBOARD
# ─────────────────────────────────────────────
 

 
 
def _parse_date(date_str: str) -> date:
    # Accept date/datetime objects directly
    if isinstance(date_str, date):
        return date_str
    if isinstance(date_str, datetime):
        return date_str.date()
    if not isinstance(date_str, str):
        raise ValueError(f"Unsupported date type: {type(date_str)}")

    s = date_str.strip()
    # If the string contains a time component (e.g. '2023-01-02T12:34:56' or '2023-01-02 12:34:56'),
    # take only the date portion before the first space or 'T'. This makes parsing forgiving of
    # ISO-like datetimes or accidental extra data saved in JSON.
    if "T" in s:
        s = s.split("T", 1)[0]
    elif " " in s:
        s = s.split(" ", 1)[0]
    # Try to extract the first YYYY-MM-DD substring (handles trailing garbage like '2024-12-213')
    import re as _re
    m = _re.search(r"(\d{4}-\d{2}-\d{2})", s)
    if m:
        s = m.group(1)
    # Expect 'YYYY-MM-DD' now
    return datetime.strptime(s, "%Y-%m-%d").date()
 
 
def _ask_period() -> tuple[date | None, date | None]:
    """Asks the user for a period option.
    Returns (start_date, end_date) or (None, None) for all-time.
    """
    print_colored("Period options:", ["b-cyan"])
    print_colored("  1 - Date-to-date", ["b-white"])
    print_colored("  2 - All-time", ["b-white"])
    choice = input("\033[97m: \033[0m").strip()
 
    if choice == "1":
        start_str = input("\033[97mStart date (YYYY-MM-DD): \033[0m").strip()
        end_str   = input("\033[97mEnd date   (YYYY-MM-DD): \033[0m").strip()
        try:
            return _parse_date(start_str), _parse_date(end_str)
        except ValueError:
            print_colored("Invalid date format. Using all-time instead.", ["b-red"])
            return None, None
    else:
        return None, None
 
 
def _filter_by_period(transactions: list[dict], start: date | None, end: date | None) -> list[dict]:
    if start is None and end is None:
        return transactions
    result = []
    for tx in transactions:
        tx_date = _parse_date(tx["date"])
        if (start is None or tx_date >= start) and (end is None or tx_date <= end):
            result.append(tx)
    return result
 
 
def _apply_seaborn_style() -> None:
    sns.set_theme(style="darkgrid", palette="muted")
 
 
def _save_and_notify(fig: plt.Figure, filename: str) -> None:
    fig.tight_layout()
    fig.savefig(filename, dpi=150)
    plt.close(fig)
    print_colored(f"Chart saved: {filename}", ["b-green"])
 
 
class overviewManager:
 
    # ── Summary ──────────────────────────────────────────────────────────────

    @staticmethod
    def get_summary(account_id: str, user_id: str = None) -> dict:
        """Returns total_income, total_expense and balance for the account."""
        transactions = transactionManager.list_transactions(account_id, user_id)
        total_income  = sum(tx["amount"] for tx in transactions if tx["type"] == "income")
        total_expense = sum(tx["amount"] for tx in transactions if tx["type"] == "expense")
        return {
            "total_income":  total_income,
            "total_expense": total_expense,
            "balance":       total_income - total_expense,
        }
 
    # ── By Category ──────────────────────────────────────────────────────────
 
    @staticmethod
    def get_by_category(account_id: str, user_id: str = None) -> None:
        """
        Cumulative income / expense / balance over time, grouped by category.
 
        NOTE: currently uses `description` as the category proxy.
        Replace `tx["description"]` with `tx["category"]` after the category
        field is added to TRANSACTION_MODEL and create_transaction_ppt.
        """
        transactions = transactionManager.list_transactions(account_id, user_id)
        if not transactions:
            print_colored("No transactions found for this account.", ["b-red"])
            return
 
        start, end = _ask_period()
        transactions = _filter_by_period(transactions, start, end)
        if not transactions:
            print_colored("No transactions found for the selected period.", ["b-red"])
            return
 
        # ── Group by category (description) and sort by date ─────────────────
        # TODO: after category field is implemented, replace tx["description"]
        #       with tx["category"] in the two lines below.
        categories = sorted(set(tx["description"] for tx in transactions))
 
        _apply_seaborn_style()
        fig, axes = plt.subplots(
            nrows=len(categories), ncols=1,
            figsize=(12, 4 * len(categories)),
            squeeze=False,
        )
        fig.suptitle("Overview by Category", fontsize=16, fontweight="bold")
 
        account  = accountManager.get_account(account_id, user_id)
        currency = account["currency"] if account else ""
 
        for idx, cat in enumerate(categories):
            ax = axes[idx][0]
 
            # TODO: replace tx["description"] with tx["category"] here too
            cat_txs = sorted(
                [tx for tx in transactions if tx["description"] == cat],
                key=lambda tx: tx["date"],
            )
 
            dates   = [_parse_date(tx["date"])   for tx in cat_txs]
            incomes  = [tx["amount"] if tx["type"] == "income"  else 0 for tx in cat_txs]
            expenses = [tx["amount"] if tx["type"] == "expense" else 0 for tx in cat_txs]
 
            # Cumulative balance for this category
            balance_vals = []
            running = 0.0
            for i, e in zip(incomes, expenses):
                running += i - e
                balance_vals.append(running)
 
            ax.plot(dates, expenses,     color="#e74c3c", linestyle="--", linewidth=1.5, label="Expense",  marker="o", markersize=4)
            ax.plot(dates, incomes,      color="#2ecc71", linestyle="--", linewidth=1.5, label="Income",   marker="o", markersize=4)
            ax.plot(dates, balance_vals, color="#2980b9", linestyle="-",  linewidth=2.5, label="Balance",  marker="o", markersize=4)
 
            ax.set_title(f"Category: {cat}", fontsize=12)
            ax.set_xlabel("Date")
            ax.set_ylabel(f"Amount ({currency})")
            ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m-%d"))
            ax.xaxis.set_major_locator(mdates.AutoDateLocator())
            fig.autofmt_xdate(rotation=30)
            ax.legend()
 
        _save_and_notify(fig, "overview_by_category.png")
 
    # ── By Month ─────────────────────────────────────────────────────────────
 
    @staticmethod
    def get_by_month(account_id: str, user_id: str = None) -> None:
        """
        Aggregated monthly income / expense / balance over time.
        Asks for a period (date-to-date or all-time) then plots the result.
        """
        transactions = transactionManager.list_transactions(account_id, user_id)
        if not transactions:
            print_colored("No transactions found for this account.", ["b-red"])
            return
 
        start, end = _ask_period()
        transactions = _filter_by_period(transactions, start, end)
        if not transactions:
            print_colored("No transactions found for the selected period.", ["b-red"])
            return
 
        # ── Aggregate by month ────────────────────────────────────────────────
        monthly_income:  defaultdict[str, float] = defaultdict(float)
        monthly_expense: defaultdict[str, float] = defaultdict(float)
 
        for tx in transactions:
            month_key = tx["date"][:7]   # "YYYY-MM"
            if tx["type"] == "income":
                monthly_income[month_key]  += tx["amount"]
            else:
                monthly_expense[month_key] += tx["amount"]
 
        all_months = sorted(set(monthly_income) | set(monthly_expense))
        if not all_months:
            print_colored("No data to plot.", ["b-red"])
            return
 
        month_dates  = [datetime.strptime(m, "%Y-%m").date() for m in all_months]
        income_vals  = [monthly_income[m]  for m in all_months]
        expense_vals = [monthly_expense[m] for m in all_months]
 
        balance_vals = []
        running = 0.0
        for i, e in zip(income_vals, expense_vals):
            running += i - e
            balance_vals.append(running)
 
        account  = accountManager.get_account(account_id, user_id)
        currency = account["currency"] if account else ""
 
        _apply_seaborn_style()
        fig, ax = plt.subplots(figsize=(12, 6))
        fig.suptitle("Overview by Month", fontsize=16, fontweight="bold")
 
        ax.plot(month_dates, expense_vals, color="#e74c3c", linestyle="--", linewidth=1.5, label="Expense", marker="o", markersize=5)
        ax.plot(month_dates, income_vals,  color="#2ecc71", linestyle="--", linewidth=1.5, label="Income",  marker="o", markersize=5)
        ax.plot(month_dates, balance_vals, color="#2980b9", linestyle="-",  linewidth=2.5, label="Balance", marker="o", markersize=5)
 
        ax.set_xlabel("Month")
        ax.set_ylabel(f"Amount ({currency})")
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m"))
        ax.xaxis.set_major_locator(mdates.AutoDateLocator())
        fig.autofmt_xdate(rotation=30)
        ax.legend()
 
        _save_and_notify(fig, "overview_by_month.png")
 
    # ── Summary PPT ──────────────────────────────────────────────────────────
 
    @staticmethod
    def show_summary_ppt(account_id: str, user_id: str = None) -> None:
        """Prints the financial summary to the terminal."""
        account = accountManager.get_account(account_id, user_id)
        if not account:
            print_colored("No active account selected.", ["b-red"])
            return
        currency = account["currency"]
        summary  = overviewManager.get_summary(account_id, user_id)
        print_colored(f"Account : {account['name']}", ["b-cyan"])
        print_colored(f"Income  : {currency} {summary['total_income']:.2f}",  ["b-green"])
        print_colored(f"Expense : {currency} {summary['total_expense']:.2f}", ["b-red"])
        print_colored(f"Balance : {currency} {summary['balance']:.2f}",       ["b-white", "bold"])
 

