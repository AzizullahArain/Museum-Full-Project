from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QPushButton,
    QHBoxLayout, QFrame, QGraphicsDropShadowEffect
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor

import hashlib
from database import db
from session import session
from ui.components import FloatingInput, PrimaryButton, ModernDialog, Theme


class LoginWindow(QWidget):
    def __init__(self, open_main, open_signup, open_forgot):
        super().__init__()

        self.open_main = open_main
        self.open_signup_func = open_signup
        self.open_forgot_func = open_forgot

        self.setWindowTitle("Museum Ticketing - Login")
        self.resize(1100, 800)
        self.setMinimumSize(900, 700)

        # ===== MAIN LAYOUT =====
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)

        container = QFrame()
        container.setObjectName("MasterContainer")
        container_layout = QHBoxLayout(container)
        container_layout.setContentsMargins(0, 0, 0, 0)
        container_layout.setSpacing(0)

        # ===== LEFT PANEL =====
        left_panel = QFrame()
        left_panel.setObjectName("LeftPanel")
        left_layout = QVBoxLayout(left_panel)
        left_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        left_layout.setSpacing(20)

        logo = QLabel("🏛️")
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo.setStyleSheet("font-size: 100px;")

        title_left = QLabel("Museum\nTicketing")
        title_left.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_left.setStyleSheet("""
            font-size: 42px;
            font-weight: 900;
            color: white;
            background: transparent;
            line-height: 1.2;
        """)

        desc = QLabel("Experience history like never before.\nFast, simple, and elegant.")
        desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
        desc.setStyleSheet("""
            color: rgba(255,255,255,0.85);
            font-size: 15px;
            background: transparent;
            line-height: 1.6;
        """)

        left_layout.addStretch()
        left_layout.addWidget(logo)
        left_layout.addWidget(title_left)
        left_layout.addWidget(desc)
        left_layout.addStretch()

        # ===== RIGHT PANEL =====
        right_panel = QFrame()
        right_panel.setObjectName("RightPanel")
        right_layout = QVBoxLayout(right_panel)
        right_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # ===== CARD =====
        card = QFrame()
        card.setFixedWidth(460)
        card.setObjectName("LoginCard")

        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(50)
        shadow.setXOffset(0)
        shadow.setYOffset(15)
        shadow.setColor(QColor(0, 0, 0, 30))
        card.setGraphicsEffect(shadow)

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(50, 50, 50, 50)
        card_layout.setSpacing(24)

        # ===== HEADER =====
        header = QLabel("Welcome Back")
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header.setStyleSheet(f"font-size: 32px; font-weight: 800; color: {Theme.text_primary};")

        subtitle = QLabel("Enter your credentials to access your account")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setStyleSheet(f"color: {Theme.text_secondary}; font-size: 14px;")

        # ===== INPUTS =====
        self.email = FloatingInput("Email Address", is_email=True, icon="✉️")
        self.password = FloatingInput("Password", is_password=True, icon="🔒")

        if self.password.toggle_btn:
            self.password.toggle_btn.clicked.connect(self.toggle_password)

        # ===== BUTTONS =====
        login_btn = PrimaryButton("Sign In")
        login_btn.clicked.connect(self.login)

        # ===== FOOTER =====
        footer_layout = QHBoxLayout()
        footer_layout.setSpacing(16)

        forgot_btn = QPushButton("Forgot Password?")
        forgot_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        forgot_btn.setStyleSheet(f"""
            QPushButton {{
                background: transparent;
                color: {Theme.primary};
                font-size: 13px;
                font-weight: 600;
                text-decoration: underline;
                padding: 4px 8px;
            }}
            QPushButton:hover {{
                color: {Theme.primary_dark};
            }}
        """)
        forgot_btn.clicked.connect(self.open_forgot)

        spacer = QWidget()
        spacer.setSizePolicy(QWidget.SizePolicy.Expanding, QWidget.SizePolicy.Preferred)

        signup_label = QLabel(
            "<span style='color: " + Theme.text_secondary + ";'>New here? </span>"
            "<a href='#' style='color: " + Theme.primary + "; font-weight: 700;'>Create Account</a>"
        )
        signup_label.setStyleSheet("background: transparent;")
        signup_label.setTextFormat(Qt.TextFormat.RichText)
        signup_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextBrowserInteraction)
        signup_label.setOpenExternalLinks(False)
        signup_label.linkActivated.connect(self.open_signup)
        signup_label.setCursor(Qt.CursorShape.PointingHandCursor)

        footer_layout.addWidget(forgot_btn)
        footer_layout.addWidget(spacer)
        footer_layout.addWidget(signup_label)

        # ===== ADD TO CARD =====
        card_layout.addWidget(header)
        card_layout.addWidget(subtitle)
        card_layout.addSpacing(10)
        card_layout.addWidget(self.email)
        card_layout.addWidget(self.password)
        card_layout.addWidget(login_btn)
        card_layout.addLayout(footer_layout)

        right_layout.addWidget(card)

        container_layout.addWidget(left_panel, 45)
        container_layout.addWidget(right_panel, 55)

        main_layout.addWidget(container)
        self.setLayout(main_layout)

        # ===== STYLES =====
        self.setStyleSheet(f"""
            QFrame#LeftPanel {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #1e3a8a, stop:1 #3b82f6);
            }}
            QFrame#RightPanel {{
                background: {Theme.background};
            }}
            QFrame#LoginCard {{
                background: white;
                border-radius: 24px;
            }}
        """)

    def toggle_password(self):
        btn = self.sender()
        if not btn:
            return
        if self.password.input.echoMode() == QLineEdit.EchoMode.Password:
            self.password.input.setEchoMode(QLineEdit.EchoMode.Normal)
            btn.setText("🙈")
        else:
            self.password.input.setEchoMode(QLineEdit.EchoMode.Password)
            btn.setText("👁")

    def open_forgot(self):
        if self.open_forgot_func:
            self.open_forgot_func()

    def open_signup(self):
        if self.open_signup_func:
            self.open_signup_func()
            self.close()

    def login(self):
        email = self.email.text().strip().lower()
        password = self.password.text().strip()

        if not email or not password:
            ModernDialog("Missing Information", "Please enter both email and password to continue.",
                        parent=self).exec()
            return

        if "@" not in email or "." not in email:
            ModernDialog("Invalid Email", "Please enter a valid email address.", is_error=True, parent=self).exec()
            return

        hashed_password = hashlib.sha256(password.encode()).hexdigest()

        user = db.users.find_one({
            "email": email,
            "password": hashed_password
        })

        if user:
            # Start session
            session.login(user)
            ModernDialog("Login Successful", f"Welcome back, {user['name']}!", is_error=False, parent=self).exec()
            self.open_main()
        else:
            ModernDialog("Login Failed", "Invalid email or password. Please try again.",
                        is_error=True, parent=self).exec()
            self.password.clear()


# Import for toggle_password
from PyQt6.QtWidgets import QLineEdit


if __name__ == "__main__":
    import sys
    from PyQt6.QtWidgets import QApplication

    app = QApplication(sys.argv)
    window = LoginWindow(lambda: print("Main"), lambda: print("Signup"), lambda: print("Forgot"))
    window.show()
    sys.exit(app.exec())
