from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QPushButton,
    QHBoxLayout, QFrame, QGraphicsDropShadowEffect
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QColor

import hashlib
import random
from database import db
from ui.components import FloatingInput, PrimaryButton, SecondaryButton, ModernDialog, Theme


class ForgotPasswordWindow(QWidget):
    def __init__(self, open_login):
        super().__init__()

        self.open_login = open_login
        self.verification_code = None
        self.user_email = None

        self.setWindowTitle("Forgot Password - Museum Ticketing")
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

        logo = QLabel("🔐")
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo.setStyleSheet("font-size: 100px;")

        title_left = QLabel("Password\nRecovery")
        title_left.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_left.setStyleSheet("""
            font-size: 42px;
            font-weight: 900;
            color: white;
            background: transparent;
            line-height: 1.2;
        """)

        desc = QLabel("Reset your password securely.\nWe'll send you a verification code.")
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
        card.setObjectName("RecoveryCard")

        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(50)
        shadow.setXOffset(0)
        shadow.setYOffset(15)
        shadow.setColor(QColor(0, 0, 0, 30))
        card.setGraphicsEffect(shadow)

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(50, 50, 50, 50)
        card_layout.setSpacing(24)

        # ===== STEP INDICATOR =====
        self.step_indicator = self._create_step_indicator()
        card_layout.addWidget(self.step_indicator)

        # ===== HEADER =====
        self.header = QLabel("Reset Password")
        self.header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.header.setStyleSheet(f"font-size: 28px; font-weight: 800; color: {Theme.text_primary};")

        self.subtitle = QLabel("Enter your email address and we'll send you a verification code")
        self.subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.subtitle.setStyleSheet(f"color: {Theme.text_secondary}; font-size: 14px;")

        # ===== STEP 1: EMAIL INPUT =====
        self.email_input = FloatingInput("Email Address", is_email=True, icon="✉️")

        self.send_code_btn = PrimaryButton("Send Verification Code")
        self.send_code_btn.clicked.connect(self.send_verification_code)

        # ===== STEP 2: CODE INPUT =====
        self.code_input = FloatingInput("Verification Code", icon="🔑")

        self.new_password = FloatingInput("New Password", is_password=True, icon="🔒")
        self.confirm_password = FloatingInput("Confirm New Password", is_password=True, icon="🔒")

        if self.new_password.toggle_btn:
            self.new_password.toggle_btn.clicked.connect(self.toggle_password)
        if self.confirm_password.toggle_btn:
            self.confirm_password.toggle_btn.clicked.connect(self.toggle_password)

        self.verify_btn = PrimaryButton("Verify & Reset Password")
        self.verify_btn.clicked.connect(self.verify_and_reset)

        # ===== STEP 3: SUCCESS =====
        self.success_widget = QWidget()
        success_layout = QVBoxLayout(self.success_widget)
        success_layout.setContentsMargins(0, 0, 0, 0)
        success_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        success_icon = QLabel("✅")
        success_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        success_icon.setStyleSheet("font-size: 64px;")

        success_title = QLabel("Password Reset Successful!")
        success_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        success_title.setStyleSheet(f"font-size: 22px; font-weight: 700; color: {Theme.success};")

        success_msg = QLabel("Your password has been updated. You can now log in with your new password.")
        success_msg.setAlignment(Qt.AlignmentFlag.AlignCenter)
        success_msg.setWordWrap(True)
        success_msg.setStyleSheet(f"color: {Theme.text_secondary}; font-size: 14px;")

        self.back_to_login_btn = PrimaryButton("Back to Login")
        self.back_to_login_btn.clicked.connect(self.go_to_login)

        success_layout.addWidget(success_icon)
        success_layout.addWidget(success_title)
        success_layout.addWidget(success_msg)
        success_layout.addWidget(self.back_to_login_btn)

        # ===== ADD TO CARD =====
        card_layout.addWidget(self.header)
        card_layout.addWidget(self.subtitle)
        card_layout.addSpacing(10)
        card_layout.addWidget(self.email_input)
        card_layout.addWidget(self.send_code_btn)

        # Hidden initially
        self.code_input.setVisible(False)
        self.new_password.setVisible(False)
        self.confirm_password.setVisible(False)
        self.verify_btn.setVisible(False)
        self.success_widget.setVisible(False)

        card_layout.addWidget(self.code_input)
        card_layout.addWidget(self.new_password)
        card_layout.addWidget(self.confirm_password)
        card_layout.addWidget(self.verify_btn)
        card_layout.addWidget(self.success_widget)

        # ===== BACK BUTTON =====
        back_layout = QHBoxLayout()
        back_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.back_btn = QPushButton("← Back to Login")
        self.back_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.back_btn.setStyleSheet(f"""
            QPushButton {{
                background: transparent;
                color: {Theme.text_secondary};
                font-size: 14px;
                font-weight: 600;
                padding: 8px 16px;
                border: none;
            }}
            QPushButton:hover {{
                color: {Theme.text_primary};
            }}
        """)
        back_btn.clicked.connect(self.go_to_login)
        back_layout.addWidget(back_btn)

        card_layout.addStretch()
        card_layout.addLayout(back_layout)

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
            QFrame#RecoveryCard {{
                background: white;
                border-radius: 24px;
            }}
        """)

        # Set current step
        self.current_step = 1

    def _create_step_indicator(self):
        """Create a step progress indicator"""
        indicator = QFrame()
        indicator.setFixedHeight(40)
        indicator.setStyleSheet("background: transparent;")

        layout = QHBoxLayout(indicator)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Step 1
        self.step1 = QLabel("1")
        self.step1.setFixedSize(32, 32)
        self.step1.setStyleSheet(f"""
            QLabel {{
                background: {Theme.primary};
                color: white;
                border-radius: 16px;
                font-size: 14px;
                font-weight: 700;
            }}
        """)
        self.step1.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Line 1
        self.line1 = QFrame()
        self.line1.setFixedWidth(40)
        self.line1.setFixedHeight(3)
        self.line1.setStyleSheet(f"background: {Theme.border}; border-radius: 2px;")

        # Step 2
        self.step2 = QLabel("2")
        self.step2.setFixedSize(32, 32)
        self.step2.setStyleSheet(f"""
            QLabel {{
                background: {Theme.border};
                color: {Theme.text_secondary};
                border-radius: 16px;
                font-size: 14px;
                font-weight: 700;
            }}
        """)
        self.step2.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout.addWidget(self.step1)
        layout.addWidget(self.line1)
        layout.addWidget(self.step2)

        return indicator

    def _update_step_indicator(self, step):
        """Update the step indicator visual"""
        if step == 1:
            self.step1.setStyleSheet(f"""
                QLabel {{
                    background: {Theme.primary};
                    color: white;
                    border-radius: 16px;
                    font-size: 14px;
                    font-weight: 700;
                }}
            """)
            self.step2.setStyleSheet(f"""
                QLabel {{
                    background: {Theme.border};
                    color: {Theme.text_secondary};
                    border-radius: 16px;
                    font-size: 14px;
                    font-weight: 700;
                }}
            """)
            self.line1.setStyleSheet(f"background: {Theme.border}; border-radius: 2px;")
        else:
            self.step1.setStyleSheet(f"""
                QLabel {{
                    background: {Theme.success};
                    color: white;
                    border-radius: 16px;
                    font-size: 14px;
                    font-weight: 700;
                }}
            """)
            self.line1.setStyleSheet(f"background: {Theme.success}; border-radius: 2px;")
            self.step2.setStyleSheet(f"""
                QLabel {{
                    background: {Theme.primary};
                    color: white;
                    border-radius: 16px;
                    font-size: 14px;
                    font-weight: 700;
                }}
            """)

    def toggle_password(self):
        btn = self.sender()
        if not btn:
            return
        if btn == self.new_password.toggle_btn:
            if self.new_password.input.echoMode() == QLineEdit.EchoMode.Password:
                self.new_password.input.setEchoMode(QLineEdit.EchoMode.Normal)
                btn.setText("🙈")
            else:
                self.new_password.input.setEchoMode(QLineEdit.EchoMode.Password)
                btn.setText("👁")
        elif btn == self.confirm_password.toggle_btn:
            if self.confirm_password.input.echoMode() == QLineEdit.EchoMode.Password:
                self.confirm_password.input.setEchoMode(QLineEdit.EchoMode.Normal)
                btn.setText("🙈")
            else:
                self.confirm_password.input.setEchoMode(QLineEdit.EchoMode.Password)
                btn.setText("👁")

    def send_verification_code(self):
        email = self.email_input.text().strip().lower()

        if not email:
            ModernDialog("Email Required", "Please enter your email address to receive the verification code.",
                        is_error=True, parent=self).exec()
            return

        if "@" not in email or "." not in email:
            ModernDialog("Invalid Email", "Please enter a valid email address.", is_error=True, parent=self).exec()
            return

        # Check if email exists
        user = db.users.find_one({"email": email})
        if not user:
            ModernDialog("Email Not Found", "No account found with this email address.",
                        is_error=True, parent=self).exec()
            return

        # Generate and store verification code
        self.verification_code = str(random.randint(100000, 999999))
        self.user_email = email

        # Store code in database with expiry (5 minutes)
        from datetime import datetime, timedelta
        db.settings.update_one(
            {"type": "password_reset"},
            {
                "$set": {
                    "email": email,
                    "code": self.verification_code,
                    "expires_at": datetime.now() + timedelta(minutes=5)
                }
            },
            upsert=True
        )

        # Show success and reveal next step
        ModernDialog(
            "Code Sent!",
            f"Verification code sent to {email}\n\n[DEMO] Your code: {self.verification_code}",
            primary_text="Continue",
            is_error=False,
            parent=self
        ).exec()

        # Update UI for step 2
        self.current_step = 2
        self._update_step_indicator(2)

        self.email_input.setVisible(False)
        self.send_code_btn.setVisible(False)

        self.header.setText("Verify Code")
        self.subtitle.setText("Enter the 6-digit code sent to your email")

        self.code_input.setVisible(True)
        self.new_password.setVisible(True)
        self.confirm_password.setVisible(True)
        self.verify_btn.setVisible(True)

    def verify_and_reset(self):
        code = self.code_input.text().strip()
        new_password = self.new_password.text().strip()
        confirm_password = self.confirm_password.text().strip()

        # Validate code
        if not code:
            ModernDialog("Code Required", "Please enter the verification code.", is_error=True, parent=self).exec()
            return

        if code != self.verification_code:
            ModernDialog("Invalid Code", "The verification code is incorrect. Please try again.",
                        is_error=True, parent=self).exec()
            return

        # Validate passwords
        if not new_password:
            ModernDialog("Password Required", "Please enter a new password.", is_error=True, parent=self).exec()
            return

        if new_password != confirm_password:
            ModernDialog("Passwords Don't Match", "New password and confirmation don't match.",
                        is_error=True, parent=self).exec()
            return

        # Validate password strength
        import re
        if len(new_password) < 8 or not re.search(r"[A-Z]", new_password) or \
           not re.search(r"[a-z]", new_password) or not re.search(r"[0-9]", new_password) or \
           not re.search(r"[!@#$%^&*(),.?\":{}|<>]", new_password):
            ModernDialog("Weak Password",
                        "Password must be at least 8 characters with uppercase, lowercase, number, and symbol.",
                        is_error=True, parent=self).exec()
            return

        # Update password
        hashed_password = hashlib.sha256(new_password.encode()).hexdigest()
        db.users.update_one(
            {"email": self.user_email},
            {"$set": {"password": hashed_password}}
        )

        # Clean up verification code
        db.settings.delete_one({"type": "password_reset", "email": self.user_email})

        # Show success screen
        self.current_step = 3
        self.code_input.setVisible(False)
        self.new_password.setVisible(False)
        self.confirm_password.setVisible(False)
        self.verify_btn.setVisible(False)
        self.header.setVisible(False)
        self.subtitle.setVisible(False)
        self.step_indicator.setVisible(False)

        self.success_widget.setVisible(True)

    def go_to_login(self):
        if self.open_login:
            self.open_login()
            self.close()


from PyQt6.QtWidgets import QLineEdit


if __name__ == "__main__":
    import sys
    from PyQt6.QtWidgets import QApplication

    app = QApplication(sys.argv)
    window = ForgotPasswordWindow(lambda: print("Back to Login"))
    window.show()
    sys.exit(app.exec())
