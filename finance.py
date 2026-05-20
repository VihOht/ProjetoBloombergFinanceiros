import bcrypt
from utils import clear_screen, print_colored, read_json, append_json, write_json
import re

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
    "date": "",
}

CATEGORY_MODEL = {
    "id": "",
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
        user["password"] = input("Enter the password: ")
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

class transactionManager:
    def create_transaction(account_id: str, user_id: str, type: str, amount: float, description: str, date: str) -> dict:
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
    
    def update_transaction(transaction_id: str, account_id: str = None, user_id: str = None, type: str = None, amount: float = None, description: str = None, date: str = None) -> dict:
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
            if transaction["type"] == "income":
                print_colored(f"ID: {transaction['id']}, Type: {transaction['type']}, Amount: {account['currency']} {transaction['amount']}, Description: {transaction['description']}, Date: {transaction['date']}", ["b-green"])
            elif transaction["type"] == "expense":
                print_colored(f"ID: {transaction['id']}, Type: {transaction['type']}, Amount: {account['currency']} {transaction['amount']}, Description: {transaction['description']}, Date: {transaction['date']}", ["b-red"])

    def get_transaction_ppt(account_id: str, user_id: str = None) -> None:
        transaction_id = input("Enter the transaction ID: ")
        account_id = input("Enter the account ID: ")
        user_id = input("Enter the user ID: ")
        transaction = transactionManager.get_transaction(transaction_id, account_id, user_id)
        account = accountManager.get_account(account_id, user_id)
        if transaction:
            if transaction["type"] == "income":
                print_colored(f"ID: {transaction['id']}, Type: {transaction['type']}, Amount: {account['currency']} {transaction['amount']}, Description: {transaction['description']}, Date: {transaction['date']}", ["b-green"])
            elif transaction["type"] == "expense":
                print_colored(f"ID: {transaction['id']}, Type: {transaction['type']}, Amount: {account['currency']} {transaction['amount']}, Description: {transaction['description']}, Date: {transaction['date']}", ["b-red"])
        else:
            print_colored("Transaction not found.", ["b-red"])
    
    def create_transaction_ppt(account_id: str, user_id: str) -> None:
        type = input("Enter the transaction type (income/expense): ")
        amount = float(input("Enter the transaction amount: "))
        description = input("Enter the transaction description: ")
        date = input("Enter the transaction date (YYYY-MM-DD): ")
        transactionManager.create_transaction(account_id, user_id, type, amount, description, date)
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
        date = input("Enter the new transaction date (YYYY-MM-DD, leave blank to keep current): ")
        updated_transaction = transactionManager.update_transaction(transaction_id, account_id, user_id, type if type else None, amount, description if description else None, date if date else None)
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
