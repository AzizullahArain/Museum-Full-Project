from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QGraphicsDropShadowEffect, QScrollArea, QGridLayout,
    QSpinBox, QDialog
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor

from ui.components import Theme, ModernDialog
from backend import create_ticket
from database import db
from datetime import datetime


class TicketTypeCard(QFrame):
    def __init__(self, icon, name, price, description, selected=False):
        super().__init__()
        self.setFixedHeight(140)
        self.setObjectName("TicketCard")
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        self.selected = selected
        self.price = price

        self.setStyleSheet(self._get_style())

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(8)

        # Icon and name
        top_layout = QHBoxLayout()
        icon_label = QLabel(icon)
        icon_label.setStyleSheet("font-size: 32px;")

        name_label = QLabel(name)
        name_label.setStyleSheet(f"font-size: 16px; font-weight: 700; color: {Theme.text_primary};")

        top_layout.addWidget(icon_label)
        top_layout.addWidget(name_label)
        top_layout.addStretch()

        # Selection indicator
        self.indicator = QLabel("○")
        self.indicator.setStyleSheet(f"font-size: 24px; color: {Theme.border};")
        top_layout.addWidget(self.indicator)

        # Description
        desc_label = QLabel(description)
        desc_label.setStyleSheet(f"font-size: 13px; color: {Theme.text_secondary};")
        desc_label.setWordWrap(True)

        # Price
        price_label = QLabel(f"${price}")
        price_label.setStyleSheet(f"font-size: 24px; font-weight: 800; color: {Theme.primary};")

        layout.addLayout(top_layout)
        layout.addWidget(desc_label)
        layout.addStretch()
        layout.addWidget(price_label)

    def _get_style(self):
        if self.selected:
            return f"""
                QFrame#TicketCard {{
                    background: linear-gradient(135deg, #{Theme.primary[1:]}15, #{Theme.primary[1:]}30);
                    border: 2px solid {Theme.primary};
                    border-radius: 16px;
                }}
            """
        return f"""
            QFrame#TicketCard {{
                background: white;
                border: 2px solid {Theme.border};
                border-radius: 16px;
            }}
            QFrame#TicketCard:hover {{
                border: 2px solid {Theme.primary};
            }}
        """

    def set_selected(self, selected):
        self.selected = selected
        self.setStyleSheet(self._get_style())
        self.indicator.setText("●" if selected else "○")
        self.indicator.setStyleSheet(f"font-size: 24px; color: {Theme.primary if selected else Theme.border};")


class TicketScreen(QWidget):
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

        # Ticket types
        types_section = self._create_ticket_types()
        content_layout.addWidget(types_section)

        # Quantity and summary
        summary_section = self._create_summary_section()
        content_layout.addWidget(summary_section)

        content_layout.addStretch()

        # Scroll area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet("background: transparent;")
        scroll.setWidget(content)

        main_layout.addWidget(scroll)
        self.setLayout(main_layout)

        # Selected ticket type
        self.selected_type = None
        self.selected_price = 0

    def _create_header(self):
        header = QFrame()
        header.setFixedHeight(70)
        header.setStyleSheet("background: transparent;")

        layout = QHBoxLayout(header)
        layout.setContentsMargins(0, 0, 0, 0)

        title = QLabel("Sell Ticket")
        title.setStyleSheet(f"font-size: 28px; font-weight: 800; color: {Theme.text_primary};")
        layout.addWidget(title)

        layout.addStretch()

        return header

    def _create_ticket_types(self):
        section = QFrame()
        section.setStyleSheet("background: transparent;")

        layout = QVBoxLayout(section)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(16)

        title = QLabel("Select Ticket Type")
        title.setStyleSheet(f"font-size: 18px; font-weight: 700; color: {Theme.text_primary};")
        layout.addWidget(title)

        # Ticket types grid
        types_grid = QGridLayout()
        types_grid.setSpacing(16)

        self.ticket_cards = []

        ticket_types = [
            ("👨", "Adult", 25, "Ages 18-64"),
            ("👦", "Child", 12, "Ages 5-17"),
            ("👴", "Senior", 18, "Ages 65+"),
            ("🎓", "Student", 15, "With valid ID"),
            ("👪", "Family", 60, "2 Adults + 2 Children"),
            ("♿", "Disabled", 10, "With accessibility card"),
        ]

        for i, (icon, name, price, desc) in enumerate(ticket_types):
            card = TicketTypeCard(icon, name, price, desc)
            card.mousePressEvent = lambda e, c=card, p=price, n=name: self._select_ticket(c, p, n)
            self.ticket_cards.append(card)
            types_grid.addWidget(card, i // 3, i % 3)

        layout.addLayout(types_grid)
        return section

    def _select_ticket(self, card, price, name):
        # Deselect all
        for c in self.ticket_cards:
            c.set_selected(False)

        # Select clicked
        card.set_selected(True)
        self.selected_type = name
        self.selected_price = price

        # Update summary
        self.unit_price.setText(f"${price}")
        self.total_price.setText(f"${price * self.quantity_spin.value()}")

    def _create_summary_section(self):
        section = QFrame()
        section.setStyleSheet(f"""
            QFrame {{
                background: white;
                border-radius: 16px;
            }}
        """)

        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setXOffset(0)
        shadow.setYOffset(4)
        shadow.setColor(QColor(0, 0, 0, 15))
        section.setGraphicsEffect(shadow)

        layout = QVBoxLayout(section)
        layout.setContentsMargins(30, 25, 30, 25)
        layout.setSpacing(20)

        # Title
        title = QLabel("Order Summary")
        title.setStyleSheet(f"font-size: 18px; font-weight: 700; color: {Theme.text_primary};")
        layout.addWidget(title)

        # Summary grid
        summary_grid = QGridLayout()
        summary_grid.setSpacing(16)

        # Ticket type
        summary_grid.addWidget(QLabel("Ticket Type:"), 0, 0)
        self.type_label = QLabel("Not selected")
        self.type_label.setStyleSheet(f"font-size: 15px; color: {Theme.text_secondary};")
        summary_grid.addWidget(self.type_label, 0, 1)

        # Unit price
        summary_grid.addWidget(QLabel("Unit Price:"), 1, 0)
        self.unit_price = QLabel("$0")
        self.unit_price.setStyleSheet(f"font-size: 15px; font-weight: 600; color: {Theme.text_primary};")
        summary_grid.addWidget(self.unit_price, 1, 1)

        # Quantity
        summary_grid.addWidget(QLabel("Quantity:"), 2, 0)
        quantity_layout = QHBoxLayout()

        self.quantity_spin = QSpinBox()
        self.quantity_spin.setRange(1, 20)
        self.quantity_spin.setValue(1)
        self.quantity_spin.setStyleSheet(f"""
            QSpinBox {{
                border: 2px solid {Theme.border};
                border-radius: 10px;
                padding: 8px 12px;
                font-size: 15px;
                font-weight: 600;
                color: {Theme.text_primary};
            }}
            QSpinBox::up-button, QSpinBox::down-button {{
                width: 24px;
                border: none;
                background: {Theme.primary};
                border-radius: 4px;
            }}
            QSpinBox::up-button {{ subcontrol-position: top right; }}
            QSpinBox::down-button {{ subcontrol-position: bottom right; }}
            QSpinBox::up-arrow, QSpinBox::down-arrow {{
                color: white;
                font-weight: bold;
            }}
        """)
        self.quantity_spin.valueChanged.connect(self._update_total)
        quantity_layout.addWidget(self.quantity_spin)
        quantity_layout.addStretch()
        summary_grid.addLayout(quantity_layout, 2, 1)

        layout.addLayout(summary_grid)

        # Divider
        divider = QFrame()
        divider.setFixedHeight(1)
        divider.setStyleSheet(f"background: {Theme.border};")
        layout.addWidget(divider)

        # Total
        total_layout = QHBoxLayout()
        total_label = QLabel("Total:")
        total_label.setStyleSheet(f"font-size: 18px; font-weight: 700; color: {Theme.text_primary};")

        self.total_price = QLabel("$0")
        self.total_price.setStyleSheet(f"font-size: 28px; font-weight: 800; color: {Theme.primary};")

        total_layout.addWidget(total_label)
        total_layout.addStretch()
        total_layout.addWidget(self.total_price)
        layout.addLayout(total_layout)

        # Create ticket button
        create_btn = QPushButton("🎫 Create Ticket")
        create_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        create_btn.setMinimumHeight(56)
        create_btn.setStyleSheet(f"""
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
        create_btn.clicked.connect(self.create_tickets)
        layout.addWidget(create_btn)

        return section

    def _update_total(self):
        if self.selected_price > 0:
            total = self.selected_price * self.quantity_spin.value()
            self.total_price.setText(f"${total}")
            self.type_label.setText(self.selected_type)
            self.type_label.setStyleSheet(f"font-size: 15px; font-weight: 600; color: {Theme.text_primary};")

    def create_tickets(self):
        if not self.selected_type:
            ModernDialog("Select Ticket Type", "Please select a ticket type before creating tickets.",
                        is_error=True, parent=self).exec()
            return

        quantity = self.quantity_spin.value()
        created_tickets = []

        for _ in range(quantity):
            ticket_id = create_ticket(self.selected_type)
            created_tickets.append(ticket_id)

            # Store in database with price
            db.tickets.update_one(
                {"ticket_id": ticket_id},
                {
                    "$set": {
                        "price": self.selected_price,
                        "quantity": quantity,
                        "created_at": datetime.now()
                    }
                }
            )

        # Show success
        if len(created_tickets) == 1:
            ModernDialog(
                "Ticket Created!",
                f"Ticket ID: {created_tickets[0]}\nType: {self.selected_type}\nPrice: ${self.selected_price}",
                is_error=False,
                parent=self
            ).exec()
        else:
            ModernDialog(
                "Tickets Created!",
                f"Created {quantity} {self.selected_type} ticket(s)\nTotal: ${self.selected_price * quantity}",
                is_error=False,
                parent=self
            ).exec()

        # Reset selection
        for card in self.ticket_cards:
            card.set_selected(False)
        self.selected_type = None
        self.selected_price = 0
        self.quantity_spin.setValue(1)
        self.type_label.setText("Not selected")
        self.unit_price.setText("$0")
        self.total_price.setText("$0")
