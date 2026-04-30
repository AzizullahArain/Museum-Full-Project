from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QGraphicsDropShadowEffect, QScrollArea, QGridLayout,
    QMainWindow
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor

from ui.components import StatCard, Theme
from session import session


class Dashboard(QWidget):
    def __init__(self):
        super().__init__()

        # Main layout
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)

        # ===== SIDEBAR + CONTENT =====
        content_widget = QWidget()
        content_layout = QHBoxLayout(content_widget)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)

        # ===== SIDEBAR =====
        self.sidebar = self._create_sidebar()

        # ===== MAIN CONTENT =====
        main_content = QWidget()
        main_content.setObjectName("MainContent")
        main_content.setStyleSheet(f"background: {Theme.background};")
        main_layout_content = QVBoxLayout(main_content)
        main_layout_content.setContentsMargins(30, 30, 30, 30)
        main_layout_content.setSpacing(24)

        # Header
        header = self._create_header()
        main_layout_content.addWidget(header)

        # Stats Grid
        stats_section = self._create_stats_section()
        main_layout_content.addWidget(stats_section)

        # Recent Activity
        activity_section = self._create_activity_section()
        main_layout_content.addWidget(activity_section)

        main_layout_content.addStretch()

        # Scroll area for content
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet("background: transparent;")
        scroll.setWidget(main_content)

        content_layout.addWidget(self.sidebar)
        content_layout.addWidget(scroll)

        main_layout.addWidget(content_widget)
        self.setLayout(main_layout)

    def _create_sidebar(self):
        sidebar = QFrame()
        sidebar.setFixedWidth(260)
        sidebar.setObjectName("Sidebar")
        sidebar.setStyleSheet(f"""
            QFrame#Sidebar {{
                background: white;
                border-right: 1px solid {Theme.border};
            }}
        """)

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(20, 25, 20, 25)
        layout.setSpacing(8)

        # Logo
        logo_layout = QHBoxLayout()
        logo_label = QLabel("🏛️")
        logo_label.setStyleSheet("font-size: 32px;")
        logo_text = QLabel("Museum\nTicketing")
        logo_text.setStyleSheet(f"""
            font-size: 18px;
            font-weight: 800;
            color: {Theme.text_primary};
            line-height: 1.3;
        """)
        logo_layout.addWidget(logo_label)
        logo_layout.addWidget(logo_text)
        logo_layout.addStretch()

        layout.addLayout(logo_layout)
        layout.addSpacing(30)

        # Navigation items
        nav_items = [
            ("📊", "Dashboard", True),
            ("🎫", "Sell Ticket", False),
            ("✅", "Validation", False),
            ("📈", "Reports", False),
            ("⚙️", "Settings", False),
        ]

        for icon, text, is_active in nav_items:
            btn = self._create_nav_button(icon, text, is_active)
            layout.addWidget(btn)

        layout.addStretch()

        # User profile at bottom
        user = session.get_user()
        user_name = user.get("name", "User") if user else "Guest"
        user_email = user.get("email", "user@museum.com") if user else "guest@museum.com"

        user_card = QFrame()
        user_card.setStyleSheet(f"""
            QFrame {{
                background: {Theme.background};
                border-radius: 12px;
                padding: 12px;
            }}
        """)
        user_layout = QHBoxLayout(user_card)
        user_layout.setContentsMargins(12, 12, 12, 12)

        avatar = QLabel("👤")
        avatar.setStyleSheet("font-size: 24px;")
        user_info = QLabel(f"<b>{user_name}</b><br><span style='color: " + Theme.text_secondary + ";'>{user_email}</span>")
        user_info.setStyleSheet(f"color: {Theme.text_primary}; font-size: 13px;")
        user_info.setWordWrap(True)

        user_layout.addWidget(avatar)
        user_layout.addWidget(user_info)
        user_layout.addStretch()

        layout.addWidget(user_card)

        # Logout button
        logout_btn = QPushButton("🚪 Logout")
        logout_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        logout_btn.setStyleSheet(f"""
            QPushButton {{
                background: transparent;
                color: {Theme.error};
                border: 1px solid {Theme.border};
                border-radius: 10px;
                font-size: 14px;
                font-weight: 600;
                padding: 10px 16px;
            }}
            QPushButton:hover {{
                background: #fef2f2;
                border-color: {Theme.error};
            }}
        """)
        logout_btn.clicked.connect(self.logout)
        layout.addWidget(logout_btn)

        return sidebar

    def _create_nav_button(self, icon, text, is_active):
        btn = QPushButton(f"{icon}  {text}")
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setFixedHeight(48)
        btn.setStyleSheet(f"""
            QPushButton {{
                background: {"#" + Theme.primary[1:] if is_active else "transparent"};
                color: {"white" if is_active else Theme.text_secondary};
                border-radius: 12px;
                font-size: 14px;
                font-weight: {"700" if is_active else "500"};
                text-align: left;
                padding-left: 16px;
            }}
            QPushButton:hover {{
                background: {"#" + Theme.primary_dark[1:] if is_active else Theme.background};
                color: {"white" if is_active else Theme.text_primary};
            }}
        """)
        return btn

    def _create_header(self):
        header = QFrame()
        header.setFixedHeight(80)
        header.setStyleSheet("background: transparent;")

        layout = QHBoxLayout(header)
        layout.setContentsMargins(0, 0, 0, 0)

        # Title
        title_layout = QVBoxLayout()
        title = QLabel("Dashboard")
        title.setStyleSheet(f"font-size: 28px; font-weight: 800; color: {Theme.text_primary};")
        subtitle = QLabel("Welcome back! Here's what's happening today.")
        subtitle.setStyleSheet(f"font-size: 14px; color: {Theme.text_secondary};")
        title_layout.addWidget(title)
        title_layout.addWidget(subtitle)

        layout.addLayout(title_layout)
        layout.addStretch()

        # Date badge
        from datetime import datetime
        date_label = QLabel(datetime.now().strftime("%B %d, %Y"))
        date_label.setStyleSheet(f"""
            background: white;
            color: {Theme.text_primary};
            padding: 10px 20px;
            border-radius: 10px;
            font-size: 14px;
            font-weight: 600;
        """)
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(15)
        shadow.setXOffset(0)
        shadow.setYOffset(4)
        shadow.setColor(QColor(0, 0, 0, 10))
        date_label.setGraphicsEffect(shadow)
        layout.addWidget(date_label)

        return header

    def _create_stats_section(self):
        section = QFrame()
        section.setStyleSheet("background: transparent;")

        layout = QVBoxLayout(section)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(16)

        section_title = QLabel("Overview Statistics")
        section_title.setStyleSheet(f"font-size: 18px; font-weight: 700; color: {Theme.text_primary};")
        layout.addWidget(section_title)

        # Stats grid
        stats_grid = QGridLayout()
        stats_grid.setSpacing(20)

        self.stat_visitors = StatCard("Total Visitors", "1,284", "👥", Theme.primary)
        self.stat_tickets = StatCard("Tickets Sold", "856", "🎫", Theme.success)
        self.stat_revenue = StatCard("Revenue", "$12,450", "💰", Theme.warning)
        self.stat_inside = StatCard("Currently Inside", "47", "🏛️", "#8b5cf6")

        stats_grid.addWidget(self.stat_visitors, 0, 0)
        stats_grid.addWidget(self.stat_tickets, 0, 1)
        stats_grid.addWidget(self.stat_revenue, 1, 0)
        stats_grid.addWidget(self.stat_inside, 1, 1)

        layout.addLayout(stats_grid)

        return section

    def _create_activity_section(self):
        section = QFrame()
        section.setStyleSheet("background: transparent;")

        layout = QVBoxLayout(section)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(16)

        section_title = QLabel("Recent Activity")
        section_title.setStyleSheet(f"font-size: 18px; font-weight: 700; color: {Theme.text_primary};")
        layout.addWidget(section_title)

        # Activity list
        activities = [
            ("🎫", "New ticket sold - Adult Pass", "2 minutes ago", Theme.success),
            ("✅", "Visitor entry confirmed", "5 minutes ago", Theme.primary),
            ("🎫", "New ticket sold - Student Pass", "12 minutes ago", Theme.success),
            ("🚪", "Visitor exited museum", "18 minutes ago", Theme.text_secondary),
            ("🎫", "New ticket sold - Senior Pass", "25 minutes ago", Theme.success),
        ]

        for icon, text, time, color in activities:
            activity_item = self._create_activity_item(icon, text, time, color)
            layout.addWidget(activity_item)

        return section

    def _create_activity_item(self, icon, text, time, color):
        item = QFrame()
        item.setFixedHeight(60)
        item.setStyleSheet(f"""
            QFrame {{
                background: white;
                border-radius: 12px;
            }}
        """)

        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(10)
        shadow.setXOffset(0)
        shadow.setYOffset(2)
        shadow.setColor(QColor(0, 0, 0, 8))
        item.setGraphicsEffect(shadow)

        layout = QHBoxLayout(item)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(16)

        icon_label = QLabel(icon)
        icon_label.setStyleSheet(f"font-size: 24px; color: {color};")

        text_label = QLabel(text)
        text_label.setStyleSheet(f"font-size: 14px; color: {Theme.text_primary}; font-weight: 500;")

        time_label = QLabel(time)
        time_label.setStyleSheet(f"font-size: 12px; color: {Theme.text_secondary};")

        layout.addWidget(icon_label)
        layout.addWidget(text_label)
        layout.addStretch()
        layout.addWidget(time_label)

        return item

    def logout(self):
        """Handle user logout"""
        from session import session
        from ui.components import ModernDialog

        # Confirm logout
        dlg = ModernDialog(
            "Logout",
            "Are you sure you want to logout?",
            primary_text="Logout",
            secondary_text="Cancel",
            is_error=True,
            parent=self
        )

        if dlg.exec() == 1:  # User clicked Logout
            session.logout()

            # Navigate back to login
            main_window = self.window()
            if isinstance(main_window, QMainWindow):
                # Find the main window and show login
                for widget in main_window.children():
                    if isinstance(widget, QStackedWidget):
                        widget.setCurrentIndex(0)  # Show login
                        break
