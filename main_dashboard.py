import csv
from html import escape
import os

from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QFrame, QPushButton, QGridLayout, QScrollArea, QSizePolicy,
    QGraphicsDropShadowEffect, QComboBox, QStackedWidget,
    QApplication, QMessageBox, QFileDialog, QTableWidget,
    QTableWidgetItem, QHeaderView, QSpinBox, QDialog, QInputDialog
)
from PyQt5.QtCore import Qt, QTimer, QSize, pyqtSignal, QDate
from PyQt5.QtGui import QFont, QPainter, QColor, QPen, QBrush, QIcon, QTextDocument
from PyQt5.QtPrintSupport import QPrinter
import math
import random
from datetime import datetime
from styles import COLORS, DARK_THEME
from machine_detail import MachineDetailWidget, ProductionGauge, MaintenanceRecordDialog
from simulator import DataSimulator


class MachineCard(QFrame):
    """Carte cliquable pour chaque machine"""
    clicked = pyqtSignal(dict)
    edit_requested = pyqtSignal(dict)

    def __init__(self, machine_info, parent=None):
        super().__init__(parent)
        self.machine = machine_info
        self.has_alarm = False
        self.alarm_blink = False
        self.hover = False
        self.setCursor(Qt.PointingHandCursor)
        self.setMinimumSize(220, 180)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.setup_ui()

        # Timer clignotement
        self.blink_timer = QTimer(self)
        self.blink_timer.timeout.connect(self.toggle_blink)
        self.blink_timer.start(600)

    def toggle_blink(self):
        self.alarm_blink = not self.alarm_blink
        if self.has_alarm:
            self.update()

    def setup_ui(self):
        self.setStyleSheet("""
            MachineCard {
                background-color: #252b3b;
                border-radius: 12px;
                border: 1px solid #3a4155;
            }
            MachineCard:hover {
                background-color: #2d3548;
                border: 1px solid #4CAF50;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 12, 15, 12)
        layout.setSpacing(8)

        # Header avec icône et nom
        header = QHBoxLayout()

        # Icône machine
        icon_map = {
            "Labelling & Punching": "🏷",
            "Riveting": "🔩",
            "Cutting": "✂",
            "Packing": "📦",
            "Welding": "⚡",
        }
        icon_text = icon_map.get(self.machine['machine_type'], "🏭")

        icon_label = QLabel(icon_text)
        icon_label.setFont(QFont("Segoe UI", 24))
        icon_label.setFixedSize(50, 50)
        icon_label.setAlignment(Qt.AlignCenter)
        icon_label.setStyleSheet("""
            background-color: rgba(76, 175, 80, 0.15);
            border-radius: 10px;
            padding: 5px;
        """)
        header.addWidget(icon_label)

        # Nom et type
        name_layout = QVBoxLayout()
        name_layout.setSpacing(2)

        name = QLabel(self.machine['name'])
        name.setFont(QFont("Segoe UI", 14, QFont.Bold))
        name.setStyleSheet("color: #e0e0e0;")
        self.name_label = name
        name_layout.addWidget(name)

        type_label = QLabel(self.machine['machine_type'])
        type_label.setFont(QFont("Segoe UI", 10))
        type_label.setStyleSheet("color: #8a8f9d;")
        name_layout.addWidget(type_label)

        header.addLayout(name_layout, 1)

        # Status indicator
        status = self.machine.get('status', 'running')
        status_colors = {
            'running': '#4CAF50',
            'warning': '#FF9800',
            'error': '#f44336',
            'stopped': '#9E9E9E'
        }
        self.status_dot = QLabel("●")
        self.status_dot.setFont(QFont("Segoe UI", 16))
        self.status_dot.setStyleSheet(f"color: {status_colors.get(status, '#9E9E9E')};")
        header.addWidget(self.status_dot)

        layout.addLayout(header)

        # Description
        desc = QLabel(self.machine.get('description', ''))
        desc.setFont(QFont("Segoe UI", 10))
        desc.setStyleSheet("color: #6a7185;")
        desc.setWordWrap(True)
        layout.addWidget(desc)

        # Zone
        zone_label = QLabel(f"📍 {self.machine.get('zone', 'N/A')}")
        zone_label.setFont(QFont("Segoe UI", 10))
        zone_label.setStyleSheet("color: #8a8f9d;")
        layout.addWidget(zone_label)

        # Info bar
        info_bar = QHBoxLayout()

        self.alarm_label = QLabel("✓ Normal")
        self.alarm_label.setFont(QFont("Segoe UI", 10, QFont.Bold))
        self.alarm_label.setStyleSheet("""
            color: #4CAF50;
            background-color: rgba(76, 175, 80, 0.15);
            padding: 3px 10px;
            border-radius: 10px;
        """)
        info_bar.addWidget(self.alarm_label)
        info_bar.addStretch()

        edit_btn = QPushButton("✏")
        edit_btn.setFixedSize(25, 25)
        edit_btn.setStyleSheet("""
            QPushButton {
                background-color: rgba(76, 175, 80, 0.1);
                color: #4CAF50;
                border: none;
                border-radius: 5px;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: rgba(76, 175, 80, 0.2);
            }
        """)
        edit_btn.clicked.connect(lambda: self.edit_requested.emit(self.machine))
        info_bar.addWidget(edit_btn)

        view_btn = QLabel("View Details →")
        view_btn.setFont(QFont("Segoe UI", 10))
        view_btn.setStyleSheet("color: #4CAF50;")
        info_bar.addWidget(view_btn)

        layout.addLayout(info_bar)

        # Shadow
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(15)
        shadow.setColor(QColor(0, 0, 0, 40))
        shadow.setOffset(0, 4)
        self.setGraphicsEffect(shadow)

    def set_alarm(self, has_alarm):
        self.has_alarm = has_alarm
        if has_alarm:
            self.alarm_label.setText("⚠ ALARM")
            self.alarm_label.setStyleSheet("""
                color: #f44336;
                background-color: rgba(244, 67, 54, 0.15);
                padding: 3px 10px;
                border-radius: 10px;
                font-weight: bold;
            """)
        else:
            self.alarm_label.setText("✓ Normal")
            self.alarm_label.setStyleSheet("""
                color: #4CAF50;
                background-color: rgba(76, 175, 80, 0.15);
                padding: 3px 10px;
                border-radius: 10px;
            """)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.clicked.emit(self.machine)

    def enterEvent(self, event):
        self.hover = True
        self.update()

    def leaveEvent(self, event):
        self.hover = False
        self.update()


class SidebarButton(QPushButton):
    def __init__(self, icon_text, tooltip="", parent=None):
        super().__init__(icon_text, parent)
        self.setFixedSize(45, 45)
        self.setToolTip(tooltip)
        self.setCursor(Qt.PointingHandCursor)
        self.active = False
        self.setFont(QFont("Segoe UI", 16))
        self.update_style()

    def set_active(self, active):
        self.active = active
        self.update_style()

    def update_style(self):
        if self.active:
            self.setStyleSheet("""
                QPushButton {
                    background-color: rgba(76, 175, 80, 0.2);
                    color: #4CAF50;
                    border: none;
                    border-radius: 10px;
                    border-left: 3px solid #4CAF50;
                }
            """)
        else:
            self.setStyleSheet("""
                QPushButton {
                    background-color: transparent;
                    color: #6a7185;
                    border: none;
                    border-radius: 10px;
                }
                QPushButton:hover {
                    background-color: rgba(76, 175, 80, 0.1);
                    color: #4CAF50;
                }
            """)


class MainDashboard(QMainWindow):
    logout_signal = pyqtSignal()

    def __init__(self, db, user_info):
        super().__init__()
        self.db = db
        self.user_info = user_info
        self.machine_cards = {}
        self.current_machine_detail = None
        self.alarm_sound_active = False

        self.setWindowTitle("Industry 4.0 - Real-Time Monitoring Dashboard")
        self.setMinimumSize(1400, 850)
        self.showMaximized()

        self.setup_ui()
        self.start_simulator()
        self.start_clock()

    def setup_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Sidebar
        sidebar = self.create_sidebar()
        main_layout.addWidget(sidebar)

        # Content area
        self.content_stack = QStackedWidget()

        # Page 1 - Dashboard principal
        self.dashboard_page = self.create_dashboard_page()
        self.content_stack.addWidget(self.dashboard_page)

        self.reports_page = self.create_reports_page()
        self.content_stack.addWidget(self.reports_page)

        self.maintenance_page = self.create_maintenance_page()
        self.content_stack.addWidget(self.maintenance_page)

        main_layout.addWidget(self.content_stack, 1)

    def create_sidebar(self):
        sidebar = QFrame()
        sidebar.setFixedWidth(60)
        sidebar.setStyleSheet("""
            QFrame {
                background-color: #151a28;
                border-right: 1px solid #3a4155;
            }
        """)

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(7, 15, 7, 15)
        layout.setSpacing(8)

        # Logo
        logo = QLabel("⚡")
        logo.setFont(QFont("Segoe UI", 20))
        logo.setAlignment(Qt.AlignCenter)
        logo.setStyleSheet("color: #4CAF50;")
        layout.addWidget(logo)
        layout.addSpacing(15)

        # Navigation buttons
        self.nav_buttons = []
        buttons_config = [
            ("🏠", "Dashboard"),
            ("🏭", "Machines"),
            ("🔧", "Maintenance"),
            ("📊", "Analytics"),
            ("📋", "Reports"),
        ]

        for icon, tooltip in buttons_config:
            btn = SidebarButton(icon, tooltip)
            btn.clicked.connect(lambda checked, t=tooltip: self.nav_clicked(t))
            self.nav_buttons.append(btn)
            layout.addWidget(btn, alignment=Qt.AlignCenter)

        self.nav_buttons[0].set_active(True)

        layout.addStretch()

        # Alarm indicator
        self.alarm_indicator = QLabel("🔔")
        self.alarm_indicator.setFont(QFont("Segoe UI", 18))
        self.alarm_indicator.setAlignment(Qt.AlignCenter)
        self.alarm_indicator.setStyleSheet("color: #6a7185;")
        self.alarm_indicator.setToolTip("Alarms")
        layout.addWidget(self.alarm_indicator, alignment=Qt.AlignCenter)
        layout.addSpacing(5)

        # Settings
        settings_btn = SidebarButton("⚙", "Settings")
        layout.addWidget(settings_btn, alignment=Qt.AlignCenter)

        # Logout
        logout_btn = SidebarButton("🚪", "Logout")
        logout_btn.clicked.connect(self.handle_logout)
        layout.addWidget(logout_btn, alignment=Qt.AlignCenter)

        return sidebar

    def create_dashboard_page(self):
        page = QWidget()
        page.setStyleSheet("background-color: #1a1f2e;")
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Top header
        header = self.create_top_header()
        layout.addWidget(header)

        # Stacked pour dashboard vs detail
        self.dashboard_stack = QStackedWidget()

        # Vue principale (liste machines)
        main_view = self.create_main_view()
        self.dashboard_stack.addWidget(main_view)

        layout.addWidget(self.dashboard_stack, 1)

        return page

    def create_reports_page(self):
        page = QWidget()
        page.setStyleSheet("background-color: #1a1f2e;")
        layout = QVBoxLayout(page)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(16)

        title = QLabel("Telemetry Reports")
        title.setFont(QFont("Segoe UI", 24, QFont.Bold))
        title.setStyleSheet("color: #e0e0e0;")

        subtitle = QLabel("Export saved machine telemetry history as CSV or PDF.")
        subtitle.setFont(QFont("Segoe UI", 11))
        subtitle.setStyleSheet("color: #8a8f9d;")

        layout.addWidget(title)
        layout.addWidget(subtitle)

        controls = QFrame()
        controls.setStyleSheet("""
            QFrame {
                background-color: #252b3b;
                border: 1px solid #3a4155;
                border-radius: 10px;
            }
        """)
        controls_layout = QHBoxLayout(controls)
        controls_layout.setContentsMargins(15, 12, 15, 12)
        controls_layout.setSpacing(12)

        machine_label = QLabel("Machine")
        machine_label.setStyleSheet("color: #8a8f9d;")
        controls_layout.addWidget(machine_label)

        self.report_machine_combo = QComboBox()
        self.report_machine_combo.addItem("All Machines", None)
        for machine in self.db.get_all_machines():
            self.report_machine_combo.addItem(f"{machine['id']} - {machine['name']}", machine["id"])
        self.report_machine_combo.currentIndexChanged.connect(self.refresh_report_table)
        controls_layout.addWidget(self.report_machine_combo)

        limit_label = QLabel("Rows")
        limit_label.setStyleSheet("color: #8a8f9d;")
        controls_layout.addWidget(limit_label)

        self.report_limit_spin = QSpinBox()
        self.report_limit_spin.setRange(10, 10000)
        self.report_limit_spin.setValue(500)
        self.report_limit_spin.setSingleStep(50)
        self.report_limit_spin.valueChanged.connect(self.refresh_report_table)
        controls_layout.addWidget(self.report_limit_spin)

        controls_layout.addStretch()

        refresh_btn = QPushButton("Refresh")
        refresh_btn.clicked.connect(self.refresh_report_table)
        controls_layout.addWidget(refresh_btn)

        csv_btn = QPushButton("Export CSV")
        csv_btn.clicked.connect(self.export_report_csv)
        controls_layout.addWidget(csv_btn)

        pdf_btn = QPushButton("Export PDF")
        pdf_btn.clicked.connect(self.export_report_pdf)
        controls_layout.addWidget(pdf_btn)

        layout.addWidget(controls)

        self.report_table = QTableWidget(0, 10)
        self.report_table.setHorizontalHeaderLabels([
            "Timestamp", "Machine ID", "Machine", "Temperature", "Vibration",
            "Pressure", "RPM", "Load", "Efficiency", "Status"
        ])
        self.report_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.report_table.verticalHeader().setVisible(False)
        self.report_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.report_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.report_table.setStyleSheet("""
            QTableWidget {
                background-color: #252b3b;
                border: 1px solid #3a4155;
                border-radius: 10px;
                color: #e0e0e0;
                gridline-color: #3a4155;
            }
            QTableWidget::item {
                padding: 8px;
            }
            QHeaderView::section {
                background-color: #1e2433;
                color: #4CAF50;
                font-weight: bold;
                padding: 8px;
                border: 1px solid #3a4155;
            }
        """)
        layout.addWidget(self.report_table, 1)

        self.report_status_label = QLabel("")
        self.report_status_label.setStyleSheet("color: #8a8f9d;")
        layout.addWidget(self.report_status_label)

        self.report_rows = []
        self.refresh_report_table()

        return page

    def create_maintenance_page(self):
        page = QWidget()
        page.setStyleSheet("background-color: #1a1f2e;")
        layout = QVBoxLayout(page)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(16)

        title = QLabel("Maintenance Records")
        title.setFont(QFont("Segoe UI", 24, QFont.Bold))
        title.setStyleSheet("color: #e0e0e0;")

        subtitle = QLabel("Track scheduled, active, and completed maintenance work for every machine.")
        subtitle.setFont(QFont("Segoe UI", 11))
        subtitle.setStyleSheet("color: #8a8f9d;")

        layout.addWidget(title)
        layout.addWidget(subtitle)

        controls = QFrame()
        controls.setStyleSheet("""
            QFrame {
                background-color: #252b3b;
                border: 1px solid #3a4155;
                border-radius: 10px;
            }
        """)
        controls_layout = QHBoxLayout(controls)
        controls_layout.setContentsMargins(15, 12, 15, 12)
        controls_layout.setSpacing(12)

        controls_layout.addWidget(QLabel("Machine"))
        self.maintenance_machine_combo = QComboBox()
        self.maintenance_machine_combo.addItem("All Machines", None)
        for machine in self.db.get_all_machines():
            self.maintenance_machine_combo.addItem(f"{machine['id']} - {machine['name']}", machine["id"])
        self.maintenance_machine_combo.currentIndexChanged.connect(self.refresh_maintenance_table)
        controls_layout.addWidget(self.maintenance_machine_combo)

        controls_layout.addWidget(QLabel("Rows"))
        self.maintenance_limit_spin = QSpinBox()
        self.maintenance_limit_spin.setRange(10, 5000)
        self.maintenance_limit_spin.setValue(500)
        self.maintenance_limit_spin.setSingleStep(50)
        self.maintenance_limit_spin.valueChanged.connect(self.refresh_maintenance_table)
        controls_layout.addWidget(self.maintenance_limit_spin)

        controls_layout.addStretch()

        refresh_btn = QPushButton("Refresh")
        refresh_btn.clicked.connect(self.refresh_maintenance_table)
        controls_layout.addWidget(refresh_btn)

        add_btn = QPushButton("Add Record")
        add_btn.clicked.connect(self.add_dashboard_maintenance_record)
        controls_layout.addWidget(add_btn)

        layout.addWidget(controls)

        self.maintenance_table = QTableWidget(0, 9)
        self.maintenance_table.setHorizontalHeaderLabels([
            "Created", "Machine ID", "Machine", "Type", "Technician",
            "Status", "Scheduled", "Completed", "Description"
        ])
        self.maintenance_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.maintenance_table.verticalHeader().setVisible(False)
        self.maintenance_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.maintenance_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.maintenance_table.setStyleSheet("""
            QTableWidget {
                background-color: #252b3b;
                border: 1px solid #3a4155;
                border-radius: 10px;
                color: #e0e0e0;
                gridline-color: #3a4155;
            }
            QTableWidget::item {
                padding: 8px;
            }
            QHeaderView::section {
                background-color: #1e2433;
                color: #4CAF50;
                font-weight: bold;
                padding: 8px;
                border: 1px solid #3a4155;
            }
        """)
        layout.addWidget(self.maintenance_table, 1)

        self.maintenance_status_label = QLabel("")
        self.maintenance_status_label.setStyleSheet("color: #8a8f9d;")
        layout.addWidget(self.maintenance_status_label)

        self.refresh_maintenance_table()
        return page

    def refresh_maintenance_table(self):
        if not hasattr(self, "maintenance_table"):
            return

        machine_id = self.maintenance_machine_combo.currentData()
        limit = self.maintenance_limit_spin.value()
        records = self.db.get_maintenance_records(machine_id, limit)
        self.maintenance_table.setRowCount(len(records))

        keys = [
            "created_at", "machine_id", "machine_name", "maintenance_type",
            "technician", "status", "scheduled_date", "completed_date",
            "description",
        ]
        for row_index, record in enumerate(records):
            for column_index, key in enumerate(keys):
                value = record.get(key)
                item = QTableWidgetItem("" if value is None else str(value))
                if key == "status":
                    item.setTextAlignment(Qt.AlignCenter)
                self.maintenance_table.setItem(row_index, column_index, item)

        self.maintenance_status_label.setText(f"{len(records)} maintenance records loaded")

    def add_dashboard_maintenance_record(self):
        machine_id = self.maintenance_machine_combo.currentData()
        if machine_id is None:
            QMessageBox.information(self, "Maintenance", "Select a specific machine before adding a record.")
            return

        dialog = MaintenanceRecordDialog(self.db, machine_id, self)
        if dialog.exec_() == QDialog.Accepted:
            self.refresh_maintenance_table()

    def refresh_report_table(self):
        if not hasattr(self, "report_table"):
            return

        machine_id = self.report_machine_combo.currentData()
        limit = self.report_limit_spin.value()
        self.report_rows = self.db.get_telemetry_report(machine_id, limit)

        self.report_table.setRowCount(len(self.report_rows))
        keys = [
            "timestamp", "machine_id", "machine_name", "temperature",
            "vibration", "pressure", "rpm", "load", "efficiency", "status"
        ]

        for row_index, row in enumerate(self.report_rows):
            for column_index, key in enumerate(keys):
                item = QTableWidgetItem(self._format_report_value(row.get(key)))
                if key == "status":
                    item.setTextAlignment(Qt.AlignCenter)
                self.report_table.setItem(row_index, column_index, item)

        self.report_status_label.setText(f"{len(self.report_rows)} telemetry rows loaded")

    def _format_report_value(self, value):
        if value is None:
            return ""
        if isinstance(value, float):
            return f"{value:.2f}"
        return str(value)

    def export_report_csv(self):
        self.refresh_report_table()
        if not self.report_rows:
            QMessageBox.information(self, "Export CSV", "No telemetry data available to export.")
            return

        default_name = self._default_report_filename("csv")
        path, _ = QFileDialog.getSaveFileName(
            self,
            "Export CSV Report",
            default_name,
            "CSV Files (*.csv)"
        )
        if not path:
            return
        if not path.lower().endswith(".csv"):
            path += ".csv"

        self._write_report_csv(path)

        QMessageBox.information(self, "Export CSV", f"CSV report saved:\n{path}")

    def export_report_pdf(self):
        self.refresh_report_table()
        if not self.report_rows:
            QMessageBox.information(self, "Export PDF", "No telemetry data available to export.")
            return

        default_name = self._default_report_filename("pdf")
        path, _ = QFileDialog.getSaveFileName(
            self,
            "Export PDF Report",
            default_name,
            "PDF Files (*.pdf)"
        )
        if not path:
            return
        if not path.lower().endswith(".pdf"):
            path += ".pdf"

        self._write_report_pdf(path)

        QMessageBox.information(self, "Export PDF", f"PDF report saved:\n{path}")

    def _write_report_csv(self, path):
        headers = [
            "timestamp", "machine_id", "machine_name", "temperature",
            "vibration", "pressure", "rpm", "load", "efficiency", "status"
        ]
        with open(path, "w", newline="", encoding="utf-8") as csv_file:
            writer = csv.DictWriter(csv_file, fieldnames=headers)
            writer.writeheader()
            for row in self.report_rows:
                writer.writerow({header: row.get(header, "") for header in headers})

    def _write_report_pdf(self, path):
        document = QTextDocument()
        document.setHtml(self._build_report_html())

        printer = QPrinter(QPrinter.HighResolution)
        printer.setOutputFormat(QPrinter.PdfFormat)
        printer.setOutputFileName(path)
        document.print_(printer)

    def _default_report_filename(self, extension):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return os.path.abspath(f"telemetry_report_{timestamp}.{extension}")

    def _build_report_html(self):
        rows_html = []
        for row in self.report_rows:
            cells = [
                row.get("timestamp"),
                row.get("machine_id"),
                row.get("machine_name"),
                row.get("temperature"),
                row.get("vibration"),
                row.get("pressure"),
                row.get("rpm"),
                row.get("load"),
                row.get("efficiency"),
                row.get("status"),
            ]
            rows_html.append(
                "<tr>" + "".join(f"<td>{escape(self._format_report_value(value))}</td>" for value in cells) + "</tr>"
            )

        generated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        return f"""
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; color: #202020; }}
                h1 {{ color: #1b5e20; }}
                table {{ border-collapse: collapse; width: 100%; font-size: 9pt; }}
                th {{ background-color: #1e2433; color: white; padding: 6px; }}
                td {{ border: 1px solid #cccccc; padding: 5px; }}
                .meta {{ color: #555555; margin-bottom: 16px; }}
            </style>
        </head>
        <body>
            <h1>Telemetry Report</h1>
            <div class="meta">Generated at {escape(generated_at)} | Rows: {len(self.report_rows)}</div>
            <table>
                <tr>
                    <th>Timestamp</th><th>Machine ID</th><th>Machine</th>
                    <th>Temperature</th><th>Vibration</th><th>Pressure</th>
                    <th>RPM</th><th>Load</th><th>Efficiency</th><th>Status</th>
                </tr>
                {''.join(rows_html)}
            </table>
        </body>
        </html>
        """

    def create_top_header(self):
        header = QFrame()
        header.setFixedHeight(60)
        header.setStyleSheet("""
            QFrame {
                background-color: #1e2433;
                border-bottom: 1px solid #3a4155;
            }
        """)

        h_layout = QHBoxLayout(header)
        h_layout.setContentsMargins(20, 8, 20, 8)

        # Zone selector
        zone_layout = QVBoxLayout()
        zone_label = QLabel("Select Zone")
        zone_label.setFont(QFont("Segoe UI", 9))
        zone_label.setStyleSheet("color: #6a7185;")

        self.zone_combo = QComboBox()
        self.zone_combo.addItem("All Zones")
        zones = self.db.get_zones()
        for zone in zones:
            self.zone_combo.addItem(zone)
        self.zone_combo.setFont(QFont("Segoe UI", 11))
        self.zone_combo.currentTextChanged.connect(self.filter_machines)

        zone_layout.addWidget(zone_label)
        zone_layout.addWidget(self.zone_combo)
        h_layout.addLayout(zone_layout)

        # Timeline (visuel décoratif)
        timeline = self.create_timeline()
        h_layout.addWidget(timeline, 1)

        # User info
        user_layout = QHBoxLayout()

        self.clock_label = QLabel()
        self.clock_label.setFont(QFont("Segoe UI", 11))
        self.clock_label.setStyleSheet("color: #8a8f9d;")
        user_layout.addWidget(self.clock_label)

        user_layout.addSpacing(15)

        # Alarm count badge
        self.alarm_badge = QLabel("0")
        self.alarm_badge.setFont(QFont("Segoe UI", 10, QFont.Bold))
        self.alarm_badge.setFixedSize(28, 28)
        self.alarm_badge.setAlignment(Qt.AlignCenter)
        self.alarm_badge.setStyleSheet("""
            background-color: #f44336;
            color: white;
            border-radius: 14px;
        """)
        self.alarm_badge.setVisible(False)
        user_layout.addWidget(self.alarm_badge)

        user_label = QLabel(f"👤 {self.user_info.get('first_name', '')} {self.user_info.get('last_name', '')} "
                            f"({self.user_info.get('role', 'operator')})")
        user_label.setFont(QFont("Segoe UI", 11))
        user_label.setStyleSheet("color: #e0e0e0;")
        user_layout.addWidget(user_label)

        h_layout.addLayout(user_layout)

        return header

    def create_timeline(self):
        timeline = QFrame()
        timeline.setStyleSheet("background: transparent;")
        t_layout = QHBoxLayout(timeline)
        t_layout.setContentsMargins(20, 0, 20, 0)

        now = datetime.now()
        for i in range(-3, 6):
            hour = now.hour
            minute = (now.minute // 5) * 5 + i * 5

            while minute >= 60:
                hour += 1
                minute -= 60
            while minute < 0:
                hour -= 1
                minute += 60

            time_str = f"{hour:02d}:{minute:02d}"
            label = QLabel(time_str)
            label.setFont(QFont("Segoe UI", 9))

            if i == 0:
                label.setStyleSheet("""
                    color: #4CAF50;
                    background-color: rgba(76, 175, 80, 0.2);
                    padding: 2px 8px;
                    border-radius: 8px;
                    font-weight: bold;
                """)
            else:
                label.setStyleSheet("color: #5a6175;")

            label.setAlignment(Qt.AlignCenter)
            t_layout.addWidget(label)

        return timeline

    def create_main_view(self):
        widget = QWidget()
        widget.setStyleSheet("background-color: #1a1f2e;")

        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Scroll area pour le contenu
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background-color: #1a1f2e; }")

        content = QWidget()
        content.setStyleSheet("background-color: #1a1f2e;")
        self.content_layout = QVBoxLayout(content)
        self.content_layout.setContentsMargins(20, 15, 20, 15)
        self.content_layout.setSpacing(20)

        # Section titre - Production Line Process
        self.create_section_header("Production Line Process", "🏭")

        # Grille de machines
        self.machines_grid = QGridLayout()
        self.machines_grid.setSpacing(15)
        self.content_layout.addLayout(self.machines_grid)

        # Charger les machines
        self.load_machines()

        # Section Production Indicators
        self.create_production_indicators()

        self.content_layout.addStretch()

        scroll.setWidget(content)
        layout.addWidget(scroll)

        return widget

    def create_section_header(self, title, icon):
        header = QFrame()
        header.setStyleSheet("""
            QFrame {
                background-color: #252b3b;
                border-radius: 10px;
                border: 1px solid #3a4155;
            }
        """)
        header.setFixedHeight(45)

        h_layout = QHBoxLayout(header)
        h_layout.setContentsMargins(15, 5, 15, 5)

        label = QLabel(f"{icon}  {title}")
        label.setFont(QFont("Segoe UI", 13, QFont.Bold))
        label.setStyleSheet("color: #e0e0e0;")
        h_layout.addWidget(label)

        h_layout.addStretch()

        info_btn = QLabel("ⓘ")
        info_btn.setFont(QFont("Segoe UI", 14))
        info_btn.setStyleSheet("color: #6a7185;")
        h_layout.addWidget(info_btn)

        self.content_layout.addWidget(header)

    def load_machines(self, zone=None):
        # Nettoyer la grille
        while self.machines_grid.count():
            child = self.machines_grid.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        self.machine_cards.clear()

        machines = self.db.get_all_machines(zone)

        # Grouper par type
        machine_types = {}
        for m in machines:
            t = m['machine_type']
            if t not in machine_types:
                machine_types[t] = []
            machine_types[t].append(m)

        row = 0
        for machine_type, type_machines in machine_types.items():
            # Type header
            type_header = QLabel(f"  {machine_type}")
            type_header.setFont(QFont("Segoe UI", 11, QFont.Bold))
            type_header.setStyleSheet("""
                color: #8a8f9d;
                padding: 8px 0px;
                border-bottom: 1px solid #3a4155;
            """)
            self.machines_grid.addWidget(type_header, row, 0, 1, 4)
            row += 1

            col = 0
            for machine in type_machines:
                card = MachineCard(machine)
                card.clicked.connect(self.open_machine_detail)
                card.edit_requested.connect(self.edit_machine_name)

                self.machines_grid.addWidget(card, row, col)
                self.machine_cards[machine['id']] = card

                col += 1
                if col >= 4:
                    col = 0
                    row += 1

            if col > 0:
                row += 1

    def create_production_indicators(self):
        # Section header
        ind_header = QFrame()
        ind_header.setStyleSheet("""
            QFrame {
                background-color: #252b3b;
                border-radius: 10px;
                border: 1px solid #3a4155;
            }
        """)
        ind_header.setFixedHeight(45)
        h_layout = QHBoxLayout(ind_header)
        h_layout.setContentsMargins(15, 5, 15, 5)

        label = QLabel("📊  Production Indicators")
        label.setFont(QFont("Segoe UI", 13, QFont.Bold))
        label.setStyleSheet("color: #e0e0e0;")
        h_layout.addWidget(label)
        h_layout.addStretch()

        self.content_layout.addWidget(ind_header)

        # Indicators grid
        ind_grid = QGridLayout()
        ind_grid.setSpacing(12)

        indicators = [
            ("📦", "Units Produced", "12,430", "Today"),
            ("⚡", "Units Per Hour", "320", "UPH"),
            ("📈", "Efficiency Rate", "87", "%"),
            ("⏱", "Downtime Today", "32", "mins"),
            ("⚠", "Issues Per Day", "2", "issues"),
            ("🔄", "Cycle Time", "3.4", "sec/unit"),
        ]

        for i, (icon, title, value, unit) in enumerate(indicators):
            card = QFrame()
            card.setStyleSheet("""
                QFrame {
                    background-color: #252b3b;
                    border-radius: 10px;
                    border: 1px solid #3a4155;
                }
                QFrame:hover {
                    border: 1px solid #4a5165;
                }
            """)
            card.setFixedHeight(80)

            c_layout = QHBoxLayout(card)
            c_layout.setContentsMargins(15, 10, 15, 10)

            icon_label = QLabel(icon)
            icon_label.setFont(QFont("Segoe UI", 22))
            icon_label.setFixedSize(45, 45)
            icon_label.setAlignment(Qt.AlignCenter)
            icon_label.setStyleSheet("""
                background-color: rgba(76, 175, 80, 0.12);
                border-radius: 10px;
            """)
            c_layout.addWidget(icon_label)

            text_layout = QVBoxLayout()
            text_layout.setSpacing(2)

            title_label = QLabel(title)
            title_label.setFont(QFont("Segoe UI", 10))
            title_label.setStyleSheet("color: #8a8f9d;")
            text_layout.addWidget(title_label)

            value_layout = QHBoxLayout()
            val_label = QLabel(value)
            val_label.setFont(QFont("Segoe UI", 18, QFont.Bold))
            val_label.setStyleSheet("color: #e0e0e0;")
            value_layout.addWidget(val_label)

            unit_label = QLabel(unit)
            unit_label.setFont(QFont("Segoe UI", 10))
            unit_label.setStyleSheet("color: #6a7185;")
            value_layout.addWidget(unit_label)
            value_layout.addStretch()

            text_layout.addLayout(value_layout)
            c_layout.addLayout(text_layout, 1)

            row = i // 3
            col = i % 3
            ind_grid.addWidget(card, row, col)

        self.content_layout.addLayout(ind_grid)

    def open_machine_detail(self, machine_info):
        """Ouvrir la vue détaillée d'une machine"""
        # Créer le widget de détail
        detail = MachineDetailWidget(self.db, machine_info)
        detail.back_clicked.connect(self.close_machine_detail)

        self.current_machine_detail = detail

        # Ajouter au stack et afficher
        self.dashboard_stack.addWidget(detail)
        self.dashboard_stack.setCurrentWidget(detail)

    def close_machine_detail(self):
        """Retourner à la vue principale"""
        if self.current_machine_detail:
            self.dashboard_stack.setCurrentIndex(0)
            self.dashboard_stack.removeWidget(self.current_machine_detail)
            self.current_machine_detail.deleteLater()
            self.current_machine_detail = None

    def filter_machines(self, zone):
        self.load_machines(zone if zone != "All Zones" else None)

    def nav_clicked(self, tooltip):
        for btn in self.nav_buttons:
            btn.set_active(False)

        sender = self.sender()
        if sender:
            sender.set_active(True)

        if tooltip == "Dashboard":
            self.close_machine_detail()
            self.content_stack.setCurrentWidget(self.dashboard_page)
        elif tooltip == "Reports":
            self.close_machine_detail()
            self.refresh_report_table()
            self.content_stack.setCurrentWidget(self.reports_page)
        elif tooltip == "Maintenance":
            self.close_machine_detail()
            self.refresh_maintenance_table()
            self.content_stack.setCurrentWidget(self.maintenance_page)
        else:
            self.close_machine_detail()
            self.content_stack.setCurrentWidget(self.dashboard_page)

    def start_simulator(self):
        self.simulator = DataSimulator(self.db, update_interval=1500)
        self.simulator.data_updated.connect(self.on_data_updated)
        self.simulator.start()

    def on_data_updated(self, all_updates):
        """Appelé quand de nouvelles données arrivent du simulateur"""
        total_alarms = 0

        for machine_id, machine_data in all_updates.items():
            # Mettre à jour les cartes
            if machine_id in self.machine_cards:
                self.machine_cards[machine_id].set_alarm(machine_data['has_alarm'])
                if machine_data['has_alarm']:
                    total_alarms += 1

            # Mettre à jour le détail si ouvert
            if self.current_machine_detail and \
               self.current_machine_detail.machine['id'] == machine_id:
                self.current_machine_detail.update_data(machine_data)

        # Mettre à jour le badge d'alarmes
        if total_alarms > 0:
            self.alarm_badge.setText(str(total_alarms))
            self.alarm_badge.setVisible(True)
            self.alarm_indicator.setStyleSheet("color: #f44336;")

            # Notification visuelle
            if not self.alarm_sound_active:
                self.alarm_sound_active = True
                self.flash_alarm()
        else:
            self.alarm_badge.setVisible(False)
            self.alarm_indicator.setStyleSheet("color: #6a7185;")
            self.alarm_sound_active = False

    def flash_alarm(self):
        """Effet visuel d'alarme"""
        if self.alarm_sound_active:
            # Flash le badge
            current = self.alarm_badge.styleSheet()
            if "#f44336" in current:
                self.alarm_badge.setStyleSheet("""
                    background-color: #FF9800;
                    color: white;
                    border-radius: 14px;
                """)
            else:
                self.alarm_badge.setStyleSheet("""
                    background-color: #f44336;
                    color: white;
                    border-radius: 14px;
                """)
            QTimer.singleShot(500, self.flash_alarm)

    def start_clock(self):
        self.clock_timer = QTimer(self)
        self.clock_timer.timeout.connect(self.update_clock)
        self.clock_timer.start(1000)
        self.update_clock()

    def update_clock(self):
        now = datetime.now()
        self.clock_label.setText(f"Time {now:%H:%M:%S}  |  Date {now:%d/%m/%Y}")

    def handle_logout(self):
        reply = QMessageBox.question(
            self, "Logout",
            "Are you sure you want to logout?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            if hasattr(self, 'simulator'):
                self.simulator.stop()
            self.logout_signal.emit()

    def edit_machine_name(self, machine):
        new_name, ok = QInputDialog.getText(
            self, "Edit Machine Name",
            f"Enter new name for machine '{machine['name']}':",
            text=machine['name']
        )
        if ok and new_name.strip():
            self.db.update_machine_name(machine['id'], new_name.strip())
            # Update the machine info and the label
            self.machine_cards[machine['id']].machine['name'] = new_name.strip()
            self.machine_cards[machine['id']].name_label.setText(new_name.strip())

    def closeEvent(self, event):
        if hasattr(self, 'simulator'):
            self.simulator.stop()
        event.accept()
