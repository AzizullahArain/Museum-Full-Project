import sys
from PyQt6.QtWidgets import QApplication, QMainWindow, QStackedWidget, QWidget, QVBoxLayout
from PyQt6.QtCore import Qt

from ui.login import LoginWindow
from ui.signup import SignupWindow
from ui.forgot_password import ForgotPasswordWindow
from ui.dashboard import Dashboard
from ui.ticket import TicketScreen
from ui.validation import ValidationScreen


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Museum Ticketing System")
        self.resize(1200, 850)
        self.setMinimumSize(1000, 700)

        # Apply global stylesheet
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f8fafc;
            }
            *::selection {
                background-color: #3b82f6;
                color: white;
            }
        """)

        # ===== STACK =====
        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)

        # ===== SCREENS =====
        # Auth screens
        self.login = LoginWindow(self.go_to_main, self.go_to_signup, self.go_to_forgot)
        self.signup = SignupWindow(self.go_to_login)
        self.forgot = ForgotPasswordWindow(self.go_to_login)

        # App screens
        self.dashboard = Dashboard()
        self.ticket = TicketScreen()
        self.validation = ValidationScreen()

        # ===== MAIN APP CONTAINER (Sidebar + Content) =====
        self.app_container = QWidget()
        app_layout = QVBoxLayout()
        app_layout.setContentsMargins(0, 0, 0, 0)

        # Create main app with sidebar
        self.main_app = QWidget()
        main_app_layout = QVBoxLayout()
        main_app_layout.setContentsMargins(0, 0, 0, 0)

        # Add dashboard as default
        main_app_layout.addWidget(self.dashboard)
        self.main_app.setLayout(main_app_layout)

        app_layout.addWidget(self.main_app)
        self.app_container.setLayout(app_layout)

        # ===== ADD TO STACK =====
        self.stack.addWidget(self.login)        # index 0
        self.stack.addWidget(self.signup)       # index 1
        self.stack.addWidget(self.app_container)  # index 2
        self.stack.addWidget(self.dashboard)    # index 3
        self.stack.addWidget(self.ticket)       # index 4
        self.stack.addWidget(self.validation)   # index 5
        self.stack.addWidget(self.forgot)       # index 6

        # ===== START SCREEN =====
        self.stack.setCurrentWidget(self.login)

        # Current user session
        self.current_user = None

    # ===== NAVIGATION =====
    def go_to_signup(self):
        self.stack.setCurrentWidget(self.signup)

    def go_to_login(self):
        self.stack.setCurrentWidget(self.login)

    def go_to_forgot(self):
        self.stack.setCurrentWidget(self.forgot)

    def go_to_main(self, user=None):
        self.current_user = user
        self.stack.setCurrentWidget(self.dashboard)


# ===== RUN APP =====
if __name__ == "__main__":
    app = QApplication(sys.argv)

    # Set application-wide font
    font = app.font()
    font.setPointSize(10)
    app.setFont(font)

    window = MainWindow()
    window.show()
    sys.exit(app.exec())
