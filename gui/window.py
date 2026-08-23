import sys
import os
from pathlib import Path
from PySide6.QtCore import Qt, QSize, Signal, QObject, QTimer, QThread
from PySide6.QtGui import QIcon, QPixmap, QFont, QColor, QPalette, QBrush, QPen, QPainter
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QTextEdit, QScrollArea, QFrame,
    QTabWidget, QListWidget, QListWidgetItem, QTableWidget, QTableWidgetItem,
    QHeaderView, QMessageBox, QSplitter
)

import config
from assistant.assistant import JarvisAssistant


class SignalBridge(QObject):
    """Bridge for cross-thread signals to Qt GUI main thread."""
    response_received = Signal(str, str)   # (query, response)
    status_changed = Signal(str)           # (status_message)


class JarvisWindow(QMainWindow):
    """Main Desktop GUI Window for JARVIS Assistant."""

    def __init__(self, assistant: JarvisAssistant):
        super().__init__()
        self.assistant = assistant
        self.bridge = SignalBridge()

        self.setWindowTitle(f"{config.APP_NAME} v{config.APP_VERSION}")
        self.resize(1000, 700)
        self.setMinimumSize(850, 550)

        # Connect bridge signals
        self.bridge.response_received.connect(self._on_response_gui)
        self.bridge.status_changed.connect(self._on_status_gui)

        # Register assistant callbacks
        self.assistant.register_gui_callbacks(
            on_response=lambda q, r: self.bridge.response_received.emit(q, r),
            on_status=lambda s: self.bridge.status_changed.emit(s)
        )

        # Build UI
        self._init_theme()
        self._build_ui()

        # Initial Welcome greeting
        QTimer.singleShot(500, self._on_startup_greeting)

    def _init_theme(self):
        """Applies dark futuristic JARVIS stylesheet."""
        self.setStyleSheet(f"""
            QMainWindow {{
                background-color: {config.COLOR_BG_DARK};
            }}
            QWidget {{
                color: {config.COLOR_TEXT_PRIMARY};
                font-family: 'Segoe UI', Arial, sans-serif;
                font-size: 13px;
            }}
            QTabWidget::pane {{
                border: 1px solid #21262d;
                background-color: {config.COLOR_BG_DARK};
                border-radius: 8px;
            }}
            QTabBar::tab {{
                background-color: {config.COLOR_BG_CARD};
                color: {config.COLOR_MUTED};
                padding: 10px 20px;
                margin-right: 4px;
                border-top-left-radius: 6px;
                border-top-right-radius: 6px;
                font-weight: bold;
            }}
            QTabBar::tab:selected {{
                background-color: #21262d;
                color: {config.COLOR_CYAN};
                border-bottom: 2px solid {config.COLOR_CYAN};
            }}
            QTabBar::tab:hover {{
                color: #ffffff;
            }}
            QFrame#cardFrame {{
                background-color: {config.COLOR_BG_CARD};
                border: 1px solid #21262d;
                border-radius: 8px;
            }}
            QLineEdit {{
                background-color: #010409;
                border: 1px solid #30363d;
                border-radius: 6px;
                padding: 10px 14px;
                color: #ffffff;
                font-size: 14px;
            }}
            QLineEdit:focus {{
                border: 1px solid {config.COLOR_CYAN};
            }}
            QPushButton {{
                background-color: #21262d;
                color: {config.COLOR_TEXT_PRIMARY};
                border: 1px solid #363b42;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: #30363d;
                color: {config.COLOR_CYAN};
                border-color: {config.COLOR_CYAN};
            }}
            QPushButton#accentBtn {{
                background-color: #1f6feb;
                color: #ffffff;
                border: none;
            }}
            QPushButton#accentBtn:hover {{
                background-color: #388bfd;
            }}
            QPushButton#micBtn {{
                background-color: #238636;
                color: #ffffff;
                border: none;
            }}
            QPushButton#micBtn:hover {{
                background-color: #2ea043;
            }}
            QListWidget {{
                background-color: #010409;
                border: 1px solid #21262d;
                border-radius: 8px;
                padding: 10px;
            }}
            QTableWidget {{
                background-color: #010409;
                border: 1px solid #21262d;
                gridline-color: #21262d;
                border-radius: 6px;
            }}
            QHeaderView::section {{
                background-color: {config.COLOR_BG_CARD};
                color: {config.COLOR_CYAN};
                padding: 8px;
                border: 1px solid #21262d;
                font-weight: bold;
            }}
        """)

    def _build_ui(self):
        """Constructs the application layout."""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(16, 16, 16, 16)
        main_layout.setSpacing(12)

        # Header HUD Widget
        header_card = QFrame()
        header_card.setObjectName("cardFrame")
        header_layout = QHBoxLayout(header_card)
        header_layout.setContentsMargins(16, 12, 16, 12)

        # Logo Icon
        logo_label = QLabel()
        if config.JARVIS_ICON_PATH.exists():
            pixmap = QPixmap(str(config.JARVIS_ICON_PATH)).scaled(
                48, 48, Qt.KeepAspectRatio, Qt.SmoothTransformation
            )
            logo_label.setPixmap(pixmap)
        header_layout.addWidget(logo_label)

        # Title & Subtitle
        title_box = QVBoxLayout()
        app_title = QLabel("J.A.R.V.I.S. DESKTOP ASSISTANT")
        app_title.setStyleSheet(f"font-size: 18px; font-weight: bold; color: {config.COLOR_CYAN}; letter-spacing: 1px;")
        sub_title = QLabel("A.I. Core System • Protocol Online")
        sub_title.setStyleSheet(f"font-size: 11px; color: {config.COLOR_MUTED};")
        title_box.addWidget(app_title)
        title_box.addWidget(sub_title)
        header_layout.addLayout(title_box)

        header_layout.addStretch()

        # Status Indicator Badge
        self.status_label = QLabel("SYSTEM IDLE")
        self.status_label.setStyleSheet(
            f"background-color: #1f6feb; color: #ffffff; padding: 6px 14px; "
            f"border-radius: 12px; font-weight: bold; font-size: 12px;"
        )
        header_layout.addWidget(self.status_label)

        main_layout.addWidget(header_card)

        # Tab Widget
        self.tabs = QTabWidget()
        main_layout.addWidget(self.tabs, stretch=1)

        # Tab 1: Chat Console & Actions
        self._build_chat_tab()

        # Tab 2: Command History Log
        self._build_history_tab()

        # Tab 3: Custom Commands Manager
        self._build_custom_commands_tab()

    def _build_chat_tab(self):
        """Constructs Tab 1 (Chat Feed and Command Input)."""
        chat_widget = QWidget()
        layout = QVBoxLayout(chat_widget)
        layout.setContentsMargins(10, 10, 10, 10)

        # Quick Action Buttons Toolbar
        quick_layout = QHBoxLayout()
        quick_layout.setSpacing(8)

        btn_time = QPushButton("⏰ Time & Date")
        btn_time.clicked.connect(lambda: self._send_quick_command("what time is it"))

        btn_weather = QPushButton("🌤️ Weather")
        btn_weather.clicked.connect(lambda: self._send_quick_command("weather"))

        btn_sys = QPushButton("💻 System Stats")
        btn_sys.clicked.connect(lambda: self._send_quick_command("system status"))

        btn_yt = QPushButton("▶️ YouTube")
        btn_yt.clicked.connect(lambda: self._send_quick_command("open youtube"))

        btn_clear = QPushButton("🗑️ Clear Feed")
        btn_clear.clicked.connect(self._clear_chat_feed)

        quick_layout.addWidget(btn_time)
        quick_layout.addWidget(btn_weather)
        quick_layout.addWidget(btn_sys)
        quick_layout.addWidget(btn_yt)
        quick_layout.addStretch()
        quick_layout.addWidget(btn_clear)

        layout.addLayout(quick_layout)

        # Chat Feed List Widget
        self.chat_list = QListWidget()
        layout.addWidget(self.chat_list, stretch=1)

        # Input Row
        input_layout = QHBoxLayout()
        input_layout.setSpacing(8)

        self.input_field = QLineEdit()
        self.input_field.setPlaceholderText("Type a command or question (e.g. 'what time is it', 'open notepad', 'weather in London')...")
        self.input_field.returnPressed.connect(self._on_send_clicked)

        send_btn = QPushButton("SEND")
        send_btn.setObjectName("accentBtn")
        send_btn.setMinimumWidth(90)
        send_btn.clicked.connect(self._on_send_clicked)

        mic_btn = QPushButton("🎤 LISTEN")
        mic_btn.setObjectName("micBtn")
        mic_btn.setMinimumWidth(100)
        mic_btn.clicked.connect(self._on_mic_clicked)

        input_layout.addWidget(self.input_field, stretch=1)
        input_layout.addWidget(send_btn)
        input_layout.addWidget(mic_btn)

        layout.addLayout(input_layout)

        self.tabs.addTab(chat_widget, "💬 Console & Chat")

    def _build_history_tab(self):
        """Constructs Tab 2 (Command History Database View)."""
        history_widget = QWidget()
        layout = QVBoxLayout(history_widget)
        layout.setContentsMargins(10, 10, 10, 10)

        # Header controls
        top_layout = QHBoxLayout()
        top_layout.addWidget(QLabel("Recent Command Logs:"))
        top_layout.addStretch()

        refresh_btn = QPushButton("🔄 Refresh Logs")
        refresh_btn.clicked.connect(self._load_history_logs)

        clear_db_btn = QPushButton("⚠️ Clear History DB")
        clear_db_btn.clicked.connect(self._on_clear_history_db)

        top_layout.addWidget(refresh_btn)
        top_layout.addWidget(clear_db_btn)
        layout.addLayout(top_layout)

        # Table
        self.history_table = QTableWidget()
        self.history_table.setColumnCount(4)
        self.history_table.setHorizontalHeaderLabels(["ID", "Timestamp", "User Query", "JARVIS Response"])
        self.history_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self.history_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)
        self.history_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Interactive)
        self.history_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.Stretch)
        layout.addWidget(self.history_table)

        self.tabs.addTab(history_widget, "📜 Logs & History")
        self.tabs.currentChanged.connect(self._on_tab_changed)

    def _build_custom_commands_tab(self):
        """Constructs Tab 3 (Custom Commands Manager)."""
        custom_widget = QWidget()
        layout = QVBoxLayout(custom_widget)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        title = QLabel("Custom Command Manager")
        title.setStyleSheet(f"font-size: 16px; font-weight: bold; color: {config.COLOR_CYAN};")
        desc = QLabel("Define custom voice or text trigger keywords and JARVIS's automated response.")
        desc.setStyleSheet(f"color: {config.COLOR_MUTED};")

        layout.addWidget(title)
        layout.addWidget(desc)

        # Add Form Card
        form_card = QFrame()
        form_card.setObjectName("cardFrame")
        form_layout = QVBoxLayout(form_card)

        trig_layout = QHBoxLayout()
        trig_layout.addWidget(QLabel("Trigger Phrase:"))
        self.trig_input = QLineEdit()
        self.trig_input.setPlaceholderText("e.g. 'protocol zero' or 'favorite song'")
        trig_layout.addWidget(self.trig_input)
        form_layout.addLayout(trig_layout)

        resp_layout = QHBoxLayout()
        resp_layout.addWidget(QLabel("JARVIS Response:"))
        self.resp_input = QLineEdit()
        self.resp_input.setPlaceholderText("e.g. 'Activating stealth mode protocol, sir.'")
        resp_layout.addWidget(self.resp_input)
        form_layout.addLayout(resp_layout)

        add_btn = QPushButton("➕ Save Custom Command")
        add_btn.setObjectName("accentBtn")
        add_btn.clicked.connect(self._on_add_custom_command)
        form_layout.addWidget(add_btn, alignment=Qt.AlignRight)

        layout.addWidget(form_card)

        # Table of Custom Commands
        layout.addWidget(QLabel("Registered Custom Commands:"))
        self.custom_cmd_table = QTableWidget()
        self.custom_cmd_table.setColumnCount(3)
        self.custom_cmd_table.setHorizontalHeaderLabels(["ID", "Trigger Keyword", "Response"])
        self.custom_cmd_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self.custom_cmd_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Interactive)
        self.custom_cmd_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        layout.addWidget(self.custom_cmd_table, stretch=1)

        self.tabs.addTab(custom_widget, "⚙️ Custom Commands")

    def _on_startup_greeting(self):
        """Displays startup greeting message in chat."""
        greeting = f"Greetings, sir. I am J.A.R.V.I.S. All systems operational. How may I assist you?"
        self._append_message("JARVIS", greeting, is_user=False)
        self.assistant.speak(greeting)

    def _send_quick_command(self, command_text: str):
        """Sends a quick action button command."""
        self.input_field.setText(command_text)
        self._on_send_clicked()

    def _on_send_clicked(self):
        """Triggered when user clicks SEND or presses Return."""
        text = self.input_field.text().strip()
        if text:
            self.input_field.clear()
            self._append_message("USER", text, is_user=True)
            # Process in background thread to keep GUI smooth
            QTimer.singleShot(50, lambda: self.assistant.process_query(text, speak_output=True))

    def _on_mic_clicked(self):
        """Triggered when user clicks LISTEN microphone button."""
        self.status_label.setText("LISTENING...")
        self.status_label.setStyleSheet("background-color: #d29922; color: #ffffff; padding: 6px 14px; border-radius: 12px; font-weight: bold;")
        self.assistant.listen_and_process()

    def _on_response_gui(self, query: str, response: str):
        """Slot for bridge signal when assistant responds."""
        self._append_message("JARVIS", response, is_user=False)

    def _on_status_gui(self, status: str):
        """Slot for updating header status badge."""
        self.status_label.setText(status.upper())
        status_upper = status.upper()
        if "LISTENING" in status_upper:
            color = "#d29922" # Warning Yellow
        elif "PROCESSING" in status_upper or "SPEAKING" in status_upper:
            color = "#00f0ff; color: #000000" # Cyan
        elif "ERROR" in status_upper:
            color = "#f85149" # Red
        else:
            color = "#1f6feb" # Blue

        self.status_label.setStyleSheet(
            f"background-color: {color}; padding: 6px 14px; border-radius: 12px; font-weight: bold; font-size: 11px;"
        )

    def _append_message(self, sender: str, message: str, is_user: bool):
        """Appends formatted bubble message to chat list."""
        item = QListWidgetItem()
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(8, 6, 8, 6)

        bubble = QFrame()
        bubble_layout = QVBoxLayout(bubble)
        bubble_layout.setContentsMargins(12, 8, 12, 8)

        sender_label = QLabel(sender)
        msg_label = QLabel(message)
        msg_label.setWordWrap(True)

        if is_user:
            bubble.setStyleSheet(
                f"background-color: #1f6feb; border-radius: 10px; color: #ffffff;"
            )
            sender_label.setStyleSheet("font-weight: bold; font-size: 11px; color: #d0d7de;")
            msg_label.setStyleSheet("font-size: 13px; color: #ffffff;")
            layout.setAlignment(Qt.AlignRight)
        else:
            bubble.setStyleSheet(
                f"background-color: {config.COLOR_BG_CARD}; border: 1px solid #30363d; border-radius: 10px;"
            )
            sender_label.setStyleSheet(f"font-weight: bold; font-size: 11px; color: {config.COLOR_CYAN};")
            msg_label.setStyleSheet("font-size: 13px; color: #e6edf3;")
            layout.setAlignment(Qt.AlignLeft)

        bubble_layout.addWidget(sender_label)
        bubble_layout.addWidget(msg_label)
        layout.addWidget(bubble)

        item.setSizeHint(widget.sizeHint())
        self.chat_list.addItem(item)
        self.chat_list.setItemWidget(item, widget)
        self.chat_list.scrollToBottom()

    def _clear_chat_feed(self):
        """Clears the visual chat list."""
        self.chat_list.clear()

    def _on_tab_changed(self, index: int):
        """Reloads tables when tabs are switched."""
        if index == 1:
            self._load_history_logs()
        elif index == 2:
            self._load_custom_commands()

    def _load_history_logs(self):
        """Populates the history table from SQLite database."""
        logs = self.assistant.db.get_history(limit=100)
        self.history_table.setRowCount(len(logs))
        for row_idx, record in enumerate(logs):
            self.history_table.setItem(row_idx, 0, QTableWidgetItem(str(record.get("id", ""))))
            self.history_table.setItem(row_idx, 1, QTableWidgetItem(str(record.get("timestamp", ""))))
            self.history_table.setItem(row_idx, 2, QTableWidgetItem(str(record.get("query", ""))))
            self.history_table.setItem(row_idx, 3, QTableWidgetItem(str(record.get("response", ""))))

    def _on_clear_history_db(self):
        """Clears SQLite command history."""
        reply = QMessageBox.question(
            self, "Confirm Clear History",
            "Are you sure you want to clear all command history logs from the database?",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            self.assistant.db.clear_history()
            self._load_history_logs()

    def _load_custom_commands(self):
        """Populates the custom commands table."""
        commands = self.assistant.db.get_custom_commands()
        self.custom_cmd_table.setRowCount(len(commands))
        for row_idx, record in enumerate(commands):
            self.custom_cmd_table.setItem(row_idx, 0, QTableWidgetItem(str(record.get("id", ""))))
            self.custom_cmd_table.setItem(row_idx, 1, QTableWidgetItem(str(record.get("trigger", ""))))
            self.custom_cmd_table.setItem(row_idx, 2, QTableWidgetItem(str(record.get("response", ""))))

    def _on_add_custom_command(self):
        """Saves a new custom command to SQLite DB."""
        trigger = self.trig_input.text().strip()
        response = self.resp_input.text().strip()
        if not trigger or not response:
            QMessageBox.warning(self, "Input Error", "Please provide both a trigger phrase and a response.")
            return

        if self.assistant.db.add_custom_command(trigger, response):
            self.trig_input.clear()
            self.resp_input.clear()
            self._load_custom_commands()
            # Reload command registry
            self.assistant.command_registry.load_json_commands()
            QMessageBox.information(self, "Success", f"Custom command '{trigger}' saved successfully!")
        else:
            QMessageBox.critical(self, "Error", "Failed to save custom command.")
