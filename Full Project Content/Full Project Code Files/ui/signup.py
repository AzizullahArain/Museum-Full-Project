from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QPushButton,
    QHBoxLayout, QFrame, QGraphicsDropShadowEffect
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor

import hashlib
import re
from pymongo.errors import DuplicateKeyError
from database import db
from ui.components import FloatingInput, PrimaryButton, ModernDialog, Theme


class StrengthBar(QWidget):
    def __init__(self):
        super().__init__()
        self.setFixedHeight(14)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 5, 0, 0)
        layout.setSpacing(8)

        self.segments = []
        for _ in range(4):
            seg = QFrame()
            seg.setFixedHeight(6)
            seg.setStyleSheet("background: #f1f5f9; border-radius: 3px;")
            layout.addWidget(seg)
            self.segments.append(seg)

    def update_strength(self, score):
        active_count = min(4, max(0, score))
        colors = ["#ef4444", "#f97316", "#eab308", "#22c55e"]
        current_color = colors[active_count - 1] if active_count > 0 else "#f1f5f9"

        for i in range(4):
            if i < active_count:
                style = f"background: {current_color}; border-radius: 3px;"
            else:
                style = "background: #f1f5f9; border-radius: 3px;"
            self.segments[i].setStyleSheet(style)


class SignupWindow(QWidget):
    def __init__(self, open_login):
        super().__init__()
        self.open_login = open_login

        self.setWindowTitle("Create Account - Museum Ticketing")
        self.resize(1100, 800)
        self.setMinimumSize(900, 700)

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

        brand_logo = QLabel("🏛️")
        brand_logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        brand_logo.setStyleSheet("font-size: 100px;")

        brand_title = QLabel("Museum\nTicketing")
        brand_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        brand_title.setStyleSheet("""
            font-size: 42px;
            font-weight: 900;
            color: white;
            background: transparent;
            line-height: 1.2;
        """)

        brand_desc = QLabel("Experience history like never before.\nFast, simple, and elegant.")
        brand_desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
        brand_desc.setStyleSheet("""
            color: rgba(255, 255, 255, 0.85);
            font-size: 15px;
            background: transparent;
            line-height: 1.6;
        """)

        left_layout.addStretch()
        left_layout.addWidget(brand_logo)
        left_layout.addWidget(brand_title)
        left_layout.addWidget(brand_desc)
        left_layout.addStretch()

        # ===== RIGHT PANEL =====
        right_panel = QFrame()
        right_panel.setObjectName("RightPanel")
        right_layout = QVBoxLayout(right_panel)
        right_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # ===== CARD =====
        card = QFrame()
        card.setFixedWidth(460)
        card.setObjectName("SignupCard")

        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(50)
        shadow.setXOffset(0)
        shadow.setYOffset(15)
        shadow.setColor(QColor(0, 0, 0, 30))
        card.setGraphicsEffect(shadow)

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(50, 50, 50, 50)
        card_layout.setSpacing(24)

        # ===== TITLE =====
        title = QLabel("Create Account")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet(f"font-size: 32px; font-weight: 800; color: {Theme.text_primary};")

        subtitle = QLabel("Fill in your details to get started")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setStyleSheet(f"color: {Theme.text_secondary}; font-size: 14px;")

        # ===== INPUTS =====
        self.name = FloatingInput("Full Name", icon="👤")
        self.email = FloatingInput("Email Address", is_email=True, icon="✉️")
        self.password = FloatingInput("Create Password", is_password=True, icon="🔒")
        self.confirm_password = FloatingInput("Confirm Password", is_password=True, icon="🔒")

        if self.password.toggle_btn:
            self.password.toggle_btn.clicked.connect(self.toggle_password)
        if self.confirm_password.toggle_btn:
            self.confirm_password.toggle_btn.clicked.connect(self.toggle_password)

        # Strength Bar
        strength_header = QHBoxLayout()
        self.strength_label = QLabel("Password Strength")
        self.strength_label.setStyleSheet(f"font-size: 11px; color: {Theme.text_secondary}; font-weight: 600;")
        self.strength_status = QLabel("")
        self.strength_status.setStyleSheet("font-size: 11px; font-weight: 700;")
        strength_header.addWidget(self.strength_label)
        strength_header.addStretch()
        strength_header.addWidget(self.strength_status)

        self.strength_bar = StrengthBar()

        # ===== BUTTON =====
        btn = PrimaryButton("Create Account")
        btn.clicked.connect(self.signup)

        # ===== FOOTER =====
        footer_layout = QHBoxLayout()
        footer_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        login_label = QLabel(
            "<span style='color: " + Theme.text_secondary + ";'>Already have an account? </span>"
            "<a href='#' style='color: " + Theme.primary + "; font-weight: 700;'>Sign In</a>"
        )
        login_label.setStyleSheet("background: transparent;")
        login_label.setTextFormat(Qt.TextFormat.RichText)
        login_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextBrowserInteraction)
        login_label.setOpenExternalLinks(False)
        login_label.linkActivated.connect(self.back_to_login)
        login_label.setCursor(Qt.CursorShape.PointingHandCursor)

        footer_layout.addWidget(login_label)

        # Add to Card
        card_layout.addWidget(title)
        card_layout.addWidget(subtitle)
        card_layout.addSpacing(8)
        card_layout.addWidget(self.name)
        card_layout.addWidget(self.email)
        card_layout.addWidget(self.password)
        card_layout.addWidget(self.confirm_password)
        card_layout.addLayout(strength_header)
        card_layout.addWidget(self.strength_bar)
        card_layout.addWidget(btn)
        card_layout.addLayout(footer_layout)

        right_layout.addWidget(card)

        container_layout.addWidget(left_panel, 45)
        container_layout.addWidget(right_panel, 55)

        main_layout.addWidget(container)
        self.setLayout(main_layout)

        self.password.input.textChanged.connect(self.check_strength)

        self.setStyleSheet(f"""
            QFrame#LeftPanel {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #1e3a8a, stop:1 #3b82f6);
            }}
            QFrame#RightPanel {{
                background: {Theme.background};
            }}
            QFrame#SignupCard {{
                background: white;
                border-radius: 24px;
            }}
        """)

    def show_message(self, title, msg, is_error=True):
        dlg = ModernDialog(title, msg, primary_text="Continue", is_error=is_error, parent=self)
        dlg.exec()

    def toggle_password(self):
        btn = self.sender()
        if not btn:
            return

        is_pass = (btn == self.password.toggle_btn)
        target_input = self.password if is_pass else self.confirm_password

        if target_input.input.echoMode() == QLineEdit.EchoMode.Password:
            target_input.input.setEchoMode(QLineEdit.EchoMode.Normal)
            btn.setText("🙈")
        else:
            target_input.input.setEchoMode(QLineEdit.EchoMode.Password)
            btn.setText("👁")

    def check_strength(self, text):
        score = 0
        if len(text) >= 8:
            score += 1
        if re.search(r"[A-Z]", text):
            score += 1
        if re.search(r"[a-z]", text):
            score += 1
        if re.search(r"[0-9]", text):
            score += 1
        if re.search(r"[!@#$%^&*(),.?\":{}|<>]", text):
            score += 1

        self.strength_bar.update_strength(score)

        if score <= 2:
            self.strength_status.setText("Weak")
            self.strength_status.setStyleSheet("color:#ef4444; font-size:11px; font-weight:700;")
        elif score <= 4:
            self.strength_status.setText("Medium")
            self.strength_status.setStyleSheet("color:#f59e0b; font-size:11px; font-weight:700;")
        else:
            self.strength_status.setText("Strong")
            self.strength_status.setStyleSheet("color:#10b981; font-size:11px; font-weight:700;")

    def back_to_login(self):
        if self.open_login:
            self.open_login()
            self.close()

    def clear_all_fields(self):
        self.name.clear()
        self.email.clear()
        self.password.clear()
        self.confirm_password.clear()
        self.strength_bar.update_strength(0)
        self.strength_status.setText("")

    def signup(self):
        name = self.name.text().strip()
        email = self.email.text().strip().lower()
        password = self.password.text().strip()
        confirm = self.confirm_password.text().strip()

        if not name or not email or not password:
            self.show_message("Missing Info", "Please fill in all fields to continue.", True)
            return

        if password != confirm:
            self.show_message("Match Error", "Passwords do not match. Please check again.", True)
            return

        if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
            self.show_message("Invalid Email", "Please enter a valid email address.", True)
            return

        if (len(password) < 8 or not re.search(r"[A-Z]", password) or
                not re.search(r"[a-z]", password) or not re.search(r"[0-9]", password) or
                not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password)):
            self.show_message("Weak Security",
                              "Your password must be at least 8 characters with symbols and numbers.", True)
            return

        hashed_password = hashlib.sha256(password.encode()).hexdigest()

        try:
            db.users.insert_one({
                "name": name,
                "email": email,
                "password": hashed_password
            })
            self.show_message("Welcome!", "Account created successfully!", False)
            self.clear_all_fields()
            self.back_to_login()
        except DuplicateKeyError:
            self.show_message("Already Registered",
                              "This email is already associated with an account.", True)


from PyQt6.QtWidgets import QLineEdit


if __name__ == "__main__":
    import sys
    from PyQt6.QtWidgets import QApplication

    app = QApplication(sys.argv)
    window = SignupWindow(lambda: print("Back to Login"))
    window.show()
    sys.exit(app.exec())
