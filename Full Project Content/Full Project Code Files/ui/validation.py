from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QGraphicsDropShadowEffect, QStackedWidget,
    QGraphicsOpacityEffect
)
from PyQt6.QtCore import Qt, QPropertyAnimation, QTimer
from PyQt6.QtGui import QColor, QBrush
from PyQt6.QtWidgets import QGraphicsBlurEffect

from ui.components import FloatingInput, Theme, ModernDialog
from backend import validate_entry, validate_exit


class ValidationScreen(QWidget):
    def __init__(self):
        super().__init__()

        # Main layout
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)

        # Content widget
        content = QWidget()
        content.setStyleSheet(f"background: {Theme.background};")
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(30, 30, 30, 30)
        content_layout.setSpacing(24)

        # Header
        header = self._create_header()
        content_layout.addWidget(header)

        # Main validation area
        validation_area = self._create_validation_area()
        content_layout.addWidget(validation_area)

        content_layout.addStretch()

        # Scroll area
        scroll = QStackedWidget()
        scroll.addWidget(content)

        main_layout.addWidget(scroll)
        self.setLayout(main_layout)

        # Current mode: 'entry' or 'exit'
        self.current_mode = "entry"

    def _create_header(self):
        header = QFrame()
        header.setFixedHeight(70)
        header.setStyleSheet("background: transparent;")

        layout = QHBoxLayout(header)
        layout.setContentsMargins(0, 0, 0, 0)

        title = QLabel("Ticket Validation")
        title.setStyleSheet(f"font-size: 28px; font-weight: 800; color: {Theme.text_primary};")
        layout.addWidget(title)

        layout.addStretch()

        # Mode toggle
        mode_frame = QFrame()
        mode_frame.setStyleSheet(f"""
            QFrame {{
                background: white;
                border-radius: 12px;
                border: 1px solid {Theme.border};
            }}
        """)
        mode_layout = QHBoxLayout(mode_frame)
        mode_layout.setContentsMargins(4, 4, 4, 4)
        mode_layout.setSpacing(4)

        self.entry_btn = QPushButton("Entry")
        self.entry_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.entry_btn.setFixedHeight(40)
        self.entry_btn.setStyleSheet(f"""
            QPushButton {{
                background: {Theme.primary};
                color: white;
                border-radius: 8px;
                font-size: 14px;
                font-weight: 700;
                padding: 0 20px;
            }}
        """)
        self.entry_btn.clicked.connect(lambda: self._set_mode("entry"))

        self.exit_btn = QPushButton("Exit")
        self.exit_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.exit_btn.setFixedHeight(40)
        self.exit_btn.setStyleSheet(f"""
            QPushButton {{
                background: transparent;
                color: {Theme.text_secondary};
                border-radius: 8px;
                font-size: 14px;
                font-weight: 600;
                padding: 0 20px;
            }}
            QPushButton:hover {{
                background: {Theme.background};
            }}
        """)
        self.exit_btn.clicked.connect(lambda: self._set_mode("exit"))

        mode_layout.addWidget(self.entry_btn)
        mode_layout.addWidget(self.exit_btn)

        layout.addWidget(mode_frame)

        return header

    def _set_mode(self, mode):
        self.current_mode = mode

        if mode == "entry":
            self.entry_btn.setStyleSheet(f"""
                QPushButton {{
                    background: {Theme.primary};
                    color: white;
                    border-radius: 8px;
                    font-size: 14px;
                    font-weight: 700;
                    padding: 0 20px;
                }}
            """)
            self.exit_btn.setStyleSheet(f"""
                QPushButton {{
                    background: transparent;
                    color: {Theme.text_secondary};
                    border-radius: 8px;
                    font-size: 14px;
                    font-weight: 600;
                    padding: 0 20px;
                }}
                QPushButton:hover {{
                    background: {Theme.background};
                }}
            """)
            self.status_indicator.setStyleSheet(f"""
                QLabel {{
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                        stop:0 {Theme.primary}, stop:1 {Theme.primary_dark});
                    border-radius: 20px;
                }}
            """)
            self.action_button.setText(f"Validate Entry")
        else:
            self.exit_btn.setStyleSheet(f"""
                QPushButton {{
                    background: {Theme.success};
                    color: white;
                    border-radius: 8px;
                    font-size: 14px;
                    font-weight: 700;
                    padding: 0 20px;
                }}
            """)
            self.entry_btn.setStyleSheet(f"""
                QPushButton {{
                    background: transparent;
                    color: {Theme.text_secondary};
                    border-radius: 8px;
                    font-size: 14px;
                    font-weight: 600;
                    padding: 0 20px;
                }}
                QPushButton:hover {{
                    background: {Theme.background};
                }}
            """)
            self.status_indicator.setStyleSheet(f"""
                QLabel {{
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                        stop:0 {Theme.success}, stop:1 {Theme.success});
                    border-radius: 20px;
                }}
            """)
            self.action_button.setText(f"Validate Exit")

    def _create_validation_area(self):
        section = QFrame()
        section.setStyleSheet(f"""
            QFrame {{
                background: white;
                border-radius: 20px;
            }}
        """)

        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(25)
        shadow.setXOffset(0)
        shadow.setYOffset(5)
        shadow.setColor(QColor(0, 0, 0, 15))
        section.setGraphicsEffect(shadow)

        layout = QVBoxLayout(section)
        layout.setContentsMargins(40, 35, 40, 35)
        layout.setSpacing(28)

        # Status indicator at top
        self.status_indicator = QLabel()
        self.status_indicator.setFixedSize(40, 40)
        self.status_indicator.setStyleSheet(f"""
            QLabel {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 {Theme.primary}, stop:1 {Theme.primary_dark});
                border-radius: 20px;
            }}
        """)
        status_layout = QHBoxLayout()
        status_layout.addStretch()
        status_layout.addWidget(self.status_indicator)
        status_layout.addStretch()
        layout.addLayout(status_layout)

        # Title
        title = QLabel("Scan or Enter Ticket ID")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet(f"font-size: 22px; font-weight: 700; color: {Theme.text_primary};")
        layout.addWidget(title)

        subtitle = QLabel("Visitor entry tracking system")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setStyleSheet(f"font-size: 14px; color: {Theme.text_secondary};")
        layout.addWidget(subtitle)

        # Ticket ID input
        self.ticket_input = FloatingInput("Ticket ID (e.g., T-ABC123)", icon="🎫")
        self.ticket_input.input.setStyleSheet(f"""
            QLineEdit {{
                background: transparent;
                font-size: 18px;
                color: {Theme.text_primary};
                padding-top: 14px;
                font-weight: 600;
            }}
        """)
        layout.addWidget(self.ticket_input)

        # QR Code placeholder
        qr_frame = QFrame()
        qr_frame.setFixedHeight(180)
        qr_frame.setStyleSheet(f"""
            QFrame {{
                background: {Theme.background};
                border: 2px dashed {Theme.border};
                border-radius: 16px;
            }}
        """)
        qr_layout = QVBoxLayout(qr_frame)
        qr_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        qr_icon = QLabel("📱")
        qr_icon.setStyleSheet("font-size: 48px;")
        qr_label = QLabel("QR Code Scanner")
        qr_label.setStyleSheet(f"font-size: 14px; color: {Theme.text_secondary};")
        qr_sublabel = QLabel("(Coming soon)")
        qr_sublabel.setStyleSheet(f"font-size: 12px; color: {Theme.text_secondary};")

        qr_layout.addWidget(qr_icon)
        qr_layout.addWidget(qr_label)
        qr_layout.addWidget(qr_sublabel)
        layout.addWidget(qr_frame)

        # Action button
        self.action_button = QPushButton("Validate Entry")
        self.action_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.action_button.setMinimumHeight(56)
        self.action_button.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {Theme.primary}, stop:1 {Theme.primary_dark});
                color: white;
                border-radius: 14px;
                font-size: 16px;
                font-weight: 700;
                border: none;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {Theme.primary_dark}, stop:1 {Theme.primary});
            }}
        """)
        self.action_button.clicked.connect(self.validate_ticket)
        layout.addWidget(self.action_button)

        # Result display (hidden initially)
        self.result_frame = QFrame()
        self.result_frame.setVisible(False)
        self.result_frame.setStyleSheet(f"""
            QFrame {{
                background: {Theme.background};
                border-radius: 14px;
                padding: 20px;
            }}
        """)
        result_layout = QVBoxLayout(self.result_frame)
        result_layout.setSpacing(8)

        self.result_icon = QLabel()
        self.result_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.result_icon.setStyleSheet("font-size: 32px;")

        self.result_title = QLabel()
        self.result_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.result_title.setStyleSheet("font-size: 18px; font-weight: 700;")

        self.result_message = QLabel()
        self.result_message.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.result_message.setWordWrap(True)
        self.result_message.setStyleSheet(f"font-size: 14px; color: {Theme.text_secondary};")

        result_layout.addWidget(self.result_icon)
        result_layout.addWidget(self.result_title)
        result_layout.addWidget(self.result_message)
        layout.addWidget(self.result_frame)

        return section

    def validate_ticket(self):
        ticket_id = self.ticket_input.text().strip()

        if not ticket_id:
            ModernDialog("Ticket Required", "Please enter a ticket ID to validate.",
                        is_error=True, parent=self).exec()
            return

        # Simulate processing
        self.action_button.setEnabled(False)
        self.action_button.setText("Processing...")

        QTimer.singleShot(500, lambda: self._process_validation(ticket_id))

    def _process_validation(self, ticket_id):
        self.action_button.setEnabled(True)
        self.action_button.setText(f"Validate {'Entry' if self.current_mode == 'entry' else 'Exit'}")

        if self.current_mode == "entry":
            result = validate_entry(ticket_id)
        else:
            result = validate_exit(ticket_id)

        # Show result
        self.result_frame.setVisible(True)

        if result == "ALLOWED":
            self._show_result("success", "Entry Approved",
                             "Welcome to the Museum! Enjoy your visit.", Theme.success)
        elif result == "USED":
            self._show_result("warning", "Ticket Already Used",
                             "This ticket has already been scanned for entry.", Theme.warning)
        elif result == "INVALID":
            self._show_result("error", "Invalid Ticket",
                             "This ticket ID was not found in our system.", Theme.error)
        elif result == "EXIT OK":
            self._show_result("success", "Exit Recorded",
                             "Thank you for visiting! Come again soon.", Theme.success)
        else:
            self._show_result("error", "Unknown Status",
                             f"Status: {result}", Theme.error)

    def _show_result(self, status, title, message, color):
        icons = {
            "success": "✅",
            "warning": "⚠️",
            "error": "❌"
        }

        self.result_icon.setText(icons.get(status, "❓"))
        self.result_title.setText(title)
        self.result_title.setStyleSheet(f"font-size: 18px; font-weight: 700; color: {color};")
        self.result_message.setText(message)

        # Animate result frame
        self.result_frame.setStyleSheet(f"""
            QFrame {{
                background: #{color[1:]}10;
                border: 2px solid {color};
                border-radius: 14px;
                padding: 20px;
            }}
        """)

        # Fade in animation
        self.result_frame.setGraphicsEffect(QGraphicsOpacityEffect(self.result_frame))
        opacity_anim = QPropertyAnimation(self.result_frame.graphicsEffect(), b"opacity")
        opacity_anim.setDuration(300)
        opacity_anim.setStartValue(0)
        opacity_anim.setEndValue(1)
        opacity_anim.start()
