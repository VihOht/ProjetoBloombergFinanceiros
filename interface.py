from utils import clear_screen, print_colored, ask_question, print_prompt, clear_all
from finance import userManager, accountManager, transactionManager, overviewManager, categoryManager

class Interface:
    def __init__(self):
        self.actual = "-1"
        self.previous = None
        self.session = userManager.get_session()
        self.update()
    
    
    def ask(self) -> int:
        answer = ask_question(self.prompt)
        if answer.lower() == "clear":
            clear_all()
            return self.ask()
        if answer.lower() == "exit":
            print_colored("Exiting the application. Goodbye!", ["b-white", "bold"])
            exit(0)
        if answer.lower() == "back":
            self.actual = self.previous if self.previous is not None else "-1"
            print(self.actual)
            self.handle_menu("")
            self.update()
            return self.ask()
        if answer.lower() == "logout":
            self.actual = "-1"
            self.session = {}
            userManager.logout()
            self.handle_menu("")
            self.update()
            return self.ask()
        try:
            return int(answer)
        except ValueError:
            return -10
    
    def handle_menu(self, choice: str) -> None:
        self.previous = self.actual
        if choice:
            self.actual = self.actual + "-" + choice if self.actual else choice
    
        
    def update(self):  
        user_manage_n = "1"
        account_manage_n = "2"
        transactions_manage_n = "3"
        category_manage_n = "4"
        overview_n = "5"
            
        if self.actual == "-1":
            if self.session.get("user_id"):
                self.actual = "-1-1-1"
                if self.session.get("account_id"):
                    print_colored(f"Current Account: {accountManager.get_account(self.session.get('account_id'), self.session.get('user_id'))['name']} - Balance: {accountManager.get_account(self.session.get('account_id'), self.session.get('user_id'))['balance']} - ID: {self.session.get('account_id')}", ["b-cyan"])
                self.update()
            self.prompt = "loggout"
        elif self.actual == "-1-1":
            self.prompt = "login"
            user_id = userManager.login()
            if user_id:
                userManager.create_session(user_id, self.session.get("account_id"), self.session.get("name"))
                self.session = userManager.get_session()
                self.actual = "-1-1-1"
            else:
                print_colored("Login failed. Please try again.", ["b-red"])
                self.actual = "-1"
            self.update()
        elif self.actual == "-1-1-1":
            self.prompt = "main_menu"
            user = userManager.get_user(self.session.get("user_id"))
            if user:
                print_colored(f"Welcome, {user.get('name', 'User')}!", ["b-green"])
            self.actual = ""
            self.update()
        elif self.actual == "-1-2":
            self.prompt = "register"
            userManager.register()
            self.actual = "-1"
            self.update()
        elif self.actual == "":
            self.prompt = "main_menu"
            
        # User management
        elif self.actual == user_manage_n:
            self.prompt = "user_manage"
        elif self.actual == user_manage_n + "-0":
            self.actual = ""
            self.update()
        elif self.actual == user_manage_n + "-1":
            userManager.create_account_ppt()
            self.actual = user_manage_n
            self.update()
        elif self.actual == user_manage_n + "-2":
            userManager.list_users_ppt()
            self.actual = user_manage_n
            self.update()
        elif self.actual == user_manage_n + "-3":
            userManager.get_user_ppt()
            self.actual = user_manage_n
            self.update()
        elif self.actual == user_manage_n + "-4":
            userManager.update_user_ppt()
            self.actual = user_manage_n
            self.update()
        elif self.actual == "0":
            print_colored("Exiting the application. Goodbye!", ["b-white", "bold"])
            exit(0)
            
        # Account Management
        elif self.actual == account_manage_n:
            self.prompt = "account_manage"
        elif self.actual == account_manage_n + "-0":
            self.actual = ""
            self.update()
        elif self.actual == account_manage_n + "-1":
            accountManager.create_account_ppt(self.session.get("user_id"))
            self.actual = account_manage_n
            self.update()
        elif self.actual == account_manage_n + "-2":
            accountManager.list_accounts_ppt(self.session.get("user_id"))
            self.actual = account_manage_n
            self.update()
        elif self.actual == account_manage_n + "-3":
            self.session["account_id"] = accountManager.enter_account_ppt(self.session.get("user_id"))
            if self.session.get("account_id"):
                userManager.create_session(self.session.get("user_id"), self.session.get("account_id"), self.session.get("name"))
                print_colored(f"Current Account: {accountManager.get_account(self.session.get('account_id'), self.session.get('user_id'))['name']} - Balance: {accountManager.get_account(self.session.get('account_id'), self.session.get('user_id'))['balance']} - ID: {self.session.get('account_id')}", ["b-cyan"])
            self.actual = account_manage_n
            self.update()
        elif self.actual == account_manage_n + "-4":
            accountManager.update_account_ppt(self.session.get("user_id"))
            self.actual = account_manage_n
            self.update()
        elif self.actual == account_manage_n + "-5":
            accountManager.delete_account_ppt(self.session.get("user_id"))
            self.actual = account_manage_n
            self.update()
            
            
        # Transactions Management
        elif self.actual == transactions_manage_n:
            self.prompt = "transactions_manage"
        elif self.actual == transactions_manage_n + "-0":
            self.actual = ""
            self.update()
        elif self.actual == transactions_manage_n + "-1":
            transactionManager.create_transaction_ppt(self.session.get("account_id"), self.session.get("user_id"))
            self.actual = transactions_manage_n
            self.update()
        elif self.actual == transactions_manage_n + "-2":
            transactionManager.list_transactions_ppt(self.session.get("account_id"), self.session.get("user_id"))
            self.actual = transactions_manage_n
            self.update()
        elif self.actual == transactions_manage_n + "-3":
            transactionManager.get_transaction_ppt(self.session.get("account_id"), self.session.get("user_id"))
            self.actual = transactions_manage_n
            self.update()
        elif self.actual == transactions_manage_n + "-4":
            transactionManager.update_transaction_ppt(self.session.get("account_id"), self.session.get("user_id"))
            self.actual = transactions_manage_n
            self.update()
        elif self.actual == transactions_manage_n + "-5":
            transactionManager.delete_transaction_ppt(self.session.get("account_id"), self.session.get("user_id"))
            self.actual = transactions_manage_n
            self.update()
        elif self.actual == transactions_manage_n + "-6":
            transactionManager.generate_report_ppt(self.session.get("account_id"), self.session.get("user_id"))
            self.actual = transactions_manage_n
            self.update()

        # Category Management
        elif self.actual == category_manage_n:
            self.prompt = "category_manage"
        elif self.actual == category_manage_n + "-0":
            self.actual = ""
            self.update()
        elif self.actual == category_manage_n + "-1":
            categoryManager.create_category_ppt(self.session.get("account_id"), self.session.get("user_id"))
            self.actual = category_manage_n
            self.update()
        elif self.actual == category_manage_n + "-2":
            categoryManager.list_categories_ppt(self.session.get("account_id"), self.session.get("user_id"))
            self.actual = category_manage_n
            self.update()
        elif self.actual == category_manage_n + "-3":
            categoryManager.update_category_ppt(self.session.get("user_id"))
            self.actual = category_manage_n
            self.update()
        elif self.actual == category_manage_n + "-4":
            categoryManager.delete_category_ppt(self.session.get("user_id"))
            self.actual = category_manage_n
            self.update()
            
        # Overview (Dashboard)
        elif self.actual == overview_n:
            self.prompt = "overview"
        elif self.actual == overview_n + "-0":
            self.actual = ""
            self.update()    
        elif self.actual == overview_n + "-1":
            overviewManager.show_summary_ppt(self.session.get("account_id"), self.session.get("user_id"))
            self.actual = overview_n
            self.update()
        elif self.actual == overview_n + "-2":
            overviewManager.get_by_category(self.session.get("account_id"), self.session.get("user_id"))
            self.actual = overview_n
            self.update()
        elif self.actual == overview_n + "-3":
            overviewManager.get_by_month(self.session.get("account_id"), self.session.get("user_id"))
            self.actual = overview_n
            self.update()

        # Invalid
        else:
            print_colored("Invalid option. Please try again.", ["b-red"])
            self.actual = self.previous if self.previous is not None else "-1"
            self.update()
        
    def run(self):
        print_prompt("welcome")
        self.update()
        while True:
            answer = self.ask()
            self.handle_menu(str(answer))
            self.update()
            
        