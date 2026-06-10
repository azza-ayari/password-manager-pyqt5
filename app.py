import sys
from PyQt5.QtWidgets import *
from crypto import generate_key, load_vault, save_vault


class PasswordManager(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Password Manager")
        self.setGeometry(200, 200, 900, 500)

        self.vault = {}
        self.cipher = None

        self.login_screen()

    # ================= LOGIN =================
    def login_screen(self):
        widget = QWidget()
        layout = QVBoxLayout()

        self.master_input = QLineEdit()
        self.master_input.setEchoMode(QLineEdit.Password)
        self.master_input.setPlaceholderText("Master Password")

        btn = QPushButton("Unlock")
        btn.clicked.connect(self.unlock)

        layout.addWidget(QLabel("🔐 Enter Master Password"))
        layout.addWidget(self.master_input)
        layout.addWidget(btn)

        widget.setLayout(layout)
        self.setCentralWidget(widget)

    # ================= UNLOCK =================
    def unlock(self):
        password = self.master_input.text()

        self.cipher = generate_key(password)
        data = load_vault(self.cipher)

        if data is None:
            QMessageBox.critical(self, "Error", "Wrong password or corrupted vault")
            return

        self.vault = data
        self.init_ui()

    # ================= DASHBOARD =================
    def init_ui(self):

        widget = QWidget()
        layout = QHBoxLayout()

        # ================= LEFT PANEL =================
        left = QVBoxLayout()

        self.service = QLineEdit()
        self.service.setPlaceholderText("Service")

        self.username = QLineEdit()
        self.username.setPlaceholderText("Username")

        self.password = QLineEdit()
        self.password.setPlaceholderText("Password")
        self.password.setEchoMode(QLineEdit.Password)

        add_btn = QPushButton("Add")
        add_btn.clicked.connect(self.add_entry)

        del_btn = QPushButton("Delete")
        del_btn.clicked.connect(self.delete_entry)

        show_btn = QPushButton("Show")
        show_btn.clicked.connect(self.show_entry)

        left.addWidget(self.service)
        left.addWidget(self.username)
        left.addWidget(self.password)
        left.addWidget(add_btn)
        left.addWidget(del_btn)
        left.addWidget(show_btn)

        # ================= RIGHT PANEL =================
        right = QVBoxLayout()

        self.search = QLineEdit()
        self.search.setPlaceholderText("Search...")
        self.search.textChanged.connect(self.search_func)

        self.list_widget = QListWidget()
        self.refresh_list()

        right.addWidget(self.search)
        right.addWidget(self.list_widget)

        layout.addLayout(left)
        layout.addLayout(right)

        widget.setLayout(layout)
        self.setCentralWidget(widget)

    # ================= FUNCTIONS =================
    def refresh_list(self):
        self.list_widget.clear()
        for service in self.vault:
            self.list_widget.addItem(service)

    def add_entry(self):
        s = self.service.text()
        u = self.username.text()
        p = self.password.text()

        if s == "":
            return

        self.vault[s] = {"username": u, "password": p}
        save_vault(self.cipher, self.vault)

        self.refresh_list()

    def delete_entry(self):
        item = self.list_widget.currentItem()
        if item:
            del self.vault[item.text()]
            save_vault(self.cipher, self.vault)
            self.refresh_list()

    def show_entry(self):
        item = self.list_widget.currentItem()
        if item:
            data = self.vault[item.text()]
            QMessageBox.information(
                self,
                "Details",
                f"Service: {item.text()}\nUsername: {data['username']}\nPassword: {data['password']}"
            )

    # ================= SEARCH (FIX IMPORTANT) =================
    def search_func(self):
        text = self.search.text().lower()

        self.list_widget.clear()

        for service in self.vault:
            if text in service.lower():
                self.list_widget.addItem(service)


# ================= RUN =================
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = PasswordManager()
    window.show()
    sys.exit(app.exec_())
