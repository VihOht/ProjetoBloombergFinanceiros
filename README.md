# Financeiro

A command-line financial management application built in Python.

## Features

- **User Management**: Create and manage user accounts
- **Account Management**: Create, view, update, and delete bank accounts
- **Transaction Tracking**: Record, view, update, and delete financial transactions
- **Reports**: Generate transaction reports for accounts
- **Authentication**: Secure login and logout system

## Project Structure

```
financeiro/
├── main.py              # Application entry point
├── interface.py         # CLI interface and menu navigation
├── finance.py           # Core business logic (users, accounts, transactions)
├── utils.py             # Utility functions and color formatting
├── prompts/             # User interface prompts
│   ├── p_*.txt          # Main menu prompts
│   └── authentication/  # Login and authentication prompts
│   └── finance          # Account and Transactions prompts
└── json/                # Data storage
    ├── data_users.json
    └── data_sessions.json
    └── data_transactions.json
    └── data_accounts.json
```

## Getting Started

1. **Setup virtual environment**:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Run the application**:
   ```bash
   python main.py
   ```

3. **Navigate the menu**: Follow the on-screen prompts to manage users, accounts, and transactions

## Usage

- Use numbers to select menu options
- Type `back` to return to the previous menu
- Type `clear` to clear the screen
- Type `logout` to exit your session
- Type `exit` to quit the application
