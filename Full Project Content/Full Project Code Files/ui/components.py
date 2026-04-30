"""
Modern UI Components for Museum Ticketing System
Reusable components with consistent styling and animations
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QLineEdit, QGraphicsDropShadowEffect, QGraphicsOpacityEffect
)
from PyQt6.QtCore import Qt, QPropertyAnimation, QPoint, QEasingCurve, pyqtProperty
from PyQt6.QtGui import QColor


# ===== THEME COLORS =====
class Theme:
    primary = "#3b82f6"
    primary_dark = "#1d4ed8"
    secondary = "#64748b"
    success = "#10b981"
    warning = "#f59e0b"
    error = "#ef4444"
    background = "#f8fafc"
    surface = "#ffffff"
    text_primary = "#1e293b"
    text_secondary = "#64748b"
    border = "#e2e8f0"


# ===== FLOATING LABEL INPUT =====
class FloatingInput(QWidget):
    def __init__(self, label_text, is_password=False, is_email=False, icon=None):
        super().__init__()
        self.setFixedHeight(70)

        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.layout.setSpacing(4)

        # Input container
        self.container = QFrame()
        self.container.setObjectName("InputContainer")
        self.container.setStyleSheet(f"""
            QFrame#InputContainer {{
                background: white;
                border: 2px solid {Theme.border};
                border-radius: 12px;
            }}
            QFrame#InputContainer[focused="true"] {{
                border: 2px solid {Theme.primary};
            }}
        """)

        container_layout = QHBoxLayout(self.container)
        container_layout.setContentsMargins(16, 0, 16, 0)
        container_layout.setSpacing(12)

        # Icon (optional)
        if icon:
            self.icon_label = QLabel(icon)
            self.icon_label.setStyleSheet("font-size: 18px; color: #94a3b8;")
            container_layout.addWidget(self.icon_label)

        # Input field
        self.input = QLineEdit()
        self.input.setFrame(False)
        self.input.setStyleSheet(f"""
            QLineEdit {{
                background: transparent;
                font-size: 15px;
                color: {Theme.text_primary};
                padding-top: 14px;
            }}
        """)
        if is_password:
            self.input.setEchoMode(QLineEdit.EchoMode.Password)

        container_layout.addWidget(self.input)

        # Password toggle
        if is_password:
            self.toggle_btn = QPushButton("👁")
            self.toggle_btn.setFixedSize(32, 32)
            self.toggle_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            self.toggle_btn.setStyleSheet(f"""
                QPushButton {{
                    border: none;
                    background: transparent;
                    font-size: 16px;
                    color: #94a3b8;
                }}
                QPushButton:hover {{ color: {Theme.primary}; }}
            """)
            container_layout.addWidget(self.toggle_btn)

        self.layout.addWidget(self.container)

        # Floating label
        self.label = QLabel(label_text, self.container)
        self.label.setStyleSheet(f"color: {Theme.text_secondary}; font-size: 14px; background: transparent;")
        self.label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.label.move(16, 24)
        self.label.raise_()

        # Animation
        self.label_anim = QPropertyAnimation(self.label, b"pos")
        self.label_anim.setDuration(180)
        self.label_anim.setEasingCurve(QEasingCurve.Type.OutCubic)

        # Events
        self.input.focusInEvent = self._focus_in
        self.input.focusOutEvent = self._focus_out
        self.input.textChanged.connect(self._text_changed)

    def _focus_in(self, event):
        self.container.setProperty("focused", "true")
        self.container.style().unpolish(self.container)
        self.container.style().polish(self.container)
        self._animate_label(True)
        QLineEdit.focusInEvent(self.input, event)

    def _focus_out(self, event):
        self.container.setProperty("focused", "false")
        self.container.style().unpolish(self.container)
        self.container.style().polish(self.container)
        if not self.input.text():
            self._animate_label(False)
        QLineEdit.focusOutEvent(self.input, event)

    def _text_changed(self, text):
        if text:
            self._animate_label(True)
        elif not self.input.hasFocus():
            self._animate_label(False)

    def _animate_label(self, up):
        if up:
            self.label_anim.setEndValue(QPoint(12, 6))
            self.label.setStyleSheet(f"color: {Theme.primary}; font-size: 11px; font-weight: 700; background: transparent;")
        else:
            self.label_anim.setEndValue(QPoint(16, 24))
            self.label.setStyleSheet(f"color: {Theme.text_secondary}; font-size: 14px; background: transparent;")
        self.label_anim.start()

    def text(self):
        return self.input.text()

    def clear(self):
        self.input.clear()
        self._animate_label(False)

    def setEchoMode(self, mode):
        self.input.setEchoMode(mode)


# ===== PRIMARY BUTTON =====
class PrimaryButton(QPushButton):
    def __init__(self, text, icon=None):
        super().__init__(text)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setMinimumHeight(52)
        self.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {Theme.primary}, stop:1 {Theme.primary_dark});
                color: white;
                border-radius: 12px;
                font-size: 15px;
                font-weight: 700;
                border: none;
                padding: 0 24px;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {Theme.primary_dark}, stop:1 {Theme.primary});
            }}
            QPushButton:pressed {{
                transform: scale(0.98);
            }}
        """)
        if icon:
            self.setText(f"{icon}  {text}")


# ===== SECONDARY BUTTON =====
class SecondaryButton(QPushButton):
    def __init__(self, text):
        super().__init__(text)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setMinimumHeight(52)
        self.setStyleSheet(f"""
            QPushButton {{
                background: transparent;
                color: {Theme.primary};
                border-radius: 12px;
                font-size: 15px;
                font-weight: 700;
                border: 2px solid {Theme.primary};
                padding: 0 24px;
            }}
            QPushButton:hover {{
                background: {Theme.primary};
                color: white;
            }}
        """)


# ===== STAT CARD =====
class StatCard(QFrame):
    def __init__(self, title, value, icon, color=Theme.primary):
        super().__init__()
        self.setObjectName("StatCard")
        self.setFixedHeight(140)
        self.setStyleSheet(f"""
            QFrame#StatCard {{
                background: white;
                border-radius: 16px;
            }}
        """)

        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setXOffset(0)
        shadow.setYOffset(4)
        shadow.setColor(QColor(0, 0, 0, 15))
        self.setGraphicsEffect(shadow)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(8)

        # Icon
        icon_label = QLabel(icon)
        icon_label.setStyleSheet(f"font-size: 28px; color: {color};")
        layout.addWidget(icon_label)

        # Value
        value_label = QLabel(str(value))
        value_label.setStyleSheet(f"font-size: 32px; font-weight: 800; color: {Theme.text_primary};")
        layout.addWidget(value_label)

        # Title
        title_label = QLabel(title)
        title_label.setStyleSheet(f"font-size: 13px; color: {Theme.text_secondary}; font-weight: 600;")
        layout.addWidget(title_label)


# ===== MODERN DIALOG =====
class ModernDialog(QDialog):
    def __init__(self, title, message, primary_text="Continue",
                 secondary_text=None, is_error=False, parent=None):
        super().__init__(parent)
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint | Qt.WindowType.Dialog | Qt.WindowType.WindowStaysOnTopHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedWidth(420)

        # Main container
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(15, 15, 15, 15)

        self.container = QFrame()
        self.container.setObjectName("DialogContainer")
        self.container.setStyleSheet(f"""
            QFrame#DialogContainer {{
                background: white;
                border-radius: 16px;
            }}
        """)

        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(35)
        shadow.setXOffset(0)
        shadow.setYOffset(12)
        shadow.setColor(QColor(0, 0, 0, 35))
        self.container.setGraphicsEffect(shadow)

        container_layout = QVBoxLayout(self.container)
        container_layout.setContentsMargins(32, 35, 32, 28)
        container_layout.setSpacing(14)

        # Title
        title_label = QLabel(title)
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label.setStyleSheet(f"font-size: 20px; font-weight: 700; color: {Theme.text_primary}; background: transparent;")

        # Message
        msg_label = QLabel(message)
        msg_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        msg_label.setWordWrap(True)
        msg_label.setStyleSheet(f"font-size: 15px; color: {Theme.text_secondary}; background: transparent; line-height: 1.5;")

        container_layout.addWidget(title_label)
        container_layout.addWidget(msg_label)
        container_layout.addSpacing(10)

        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(12)
        btn_layout.addStretch()

        if secondary_text:
            sec_btn = QPushButton(secondary_text)
            sec_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            sec_btn.setMinimumHeight(48)
            sec_btn.setMinimumWidth(120)
            sec_btn.clicked.connect(self.reject)
            sec_btn.setStyleSheet(f"""
                QPushButton {{
                    background: transparent;
                    color: {Theme.text_secondary};
                    border-radius: 12px;
                    font-weight: 700;
                    font-size: 15px;
                    border: 1px solid {Theme.border};
                    padding: 0 25px;
                }}
                QPushButton:hover {{
                    background: {Theme.background};
                    color: {Theme.text_primary};
                    border: 1px solid #cbd5e1;
                }}
            """)
            btn_layout.addWidget(sec_btn)

        primary_color = Theme.error if is_error else Theme.primary
        pri_btn = QPushButton(primary_text)
        pri_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        pri_btn.setMinimumHeight(48)
        pri_btn.setMinimumWidth(140)
        pri_btn.clicked.connect(self.close_smoothly)
        pri_btn.setStyleSheet(f"""
            QPushButton {{
                background: {primary_color};
                color: white;
                border-radius: 12px;
                font-weight: 700;
                font-size: 15px;
                border: none;
                padding: 0 30px;
            }}
            QPushButton:hover {{
                background: {"#dc2626" if is_error else "#1d4ed8"};
            }}
        """)
        btn_layout.addWidget(pri_btn)
        btn_layout.addStretch()

        container_layout.addLayout(btn_layout)
        main_layout.addWidget(self.container)

        # Fade animation
        self.setWindowOpacity(0)
        self.opacity_anim = QPropertyAnimation(self, b"windowOpacity")
        self.opacity_anim.setDuration(200)
        self.opacity_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.center_on_screen()

    def center_on_screen(self):
        screen = self.screen().availableGeometry()
        x = (screen.width() - self.width()) // 2
        y = (screen.height() - self.height()) // 2
        self.move(x, y)

    def showEvent(self, event):
        self.opacity_anim.setStartValue(0)
        self.opacity_anim.setEndValue(1)
        self.opacity_anim.start()
        super().showEvent(event)

    def close_smoothly(self):
        self.opacity_anim.setDirection(QPropertyAnimation.Direction.Backward)
        self.opacity_anim.finished.connect(self.accept)
        self.opacity_anim.start()
