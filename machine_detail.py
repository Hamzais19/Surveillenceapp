from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QPushButton, QGridLayout, QScrollArea, QSizePolicy,
    QGraphicsDropShadowEffect, QSpinBox, QDoubleSpinBox,
    QDialog, QFormLayout, QDialogButtonBox, QTableWidget,
    QTableWidgetItem, QHeaderView, QTabWidget, QComboBox,
    QLineEdit, QTextEdit, QDateEdit, QMessageBox
)
from PyQt5.QtCore import Qt, QTimer, QRectF, pyqtSignal, QDate
from PyQt5.QtGui import (
    QFont, QPainter, QColor, QPen, QBrush, QLinearGradient,
    QRadialGradient, QConicalGradient, QPainterPath
)
import math
import random
from collections import deque
from styles import COLORS


class GaugeWidget(QWidget):
    """Widget de jauge circulaire style industriel"""

    def __init__(self, title="", unit="", min_val=0, max_val=100,
                 min_threshold=0, max_threshold=100, parent=None):
        super().__init__(parent)
        self.title = title
        self.unit = unit
        self.min_val = min_val
        self.max_val = max_val
        self.min_threshold = min_threshold
        self.max_threshold = max_threshold
        self.current_value = 0
        self.target_value = 0
        self.is_alarm = False
        self.alarm_blink = False
        self.history = deque(maxlen=60)

        self.setMinimumSize(180, 200)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        # Timer pour animation
        self.anim_timer = QTimer(self)
        self.anim_timer.timeout.connect(self.animate_value)
        self.anim_timer.start(30)

        # Timer pour clignotement alarme
        self.blink_timer = QTimer(self)
        self.blink_timer.timeout.connect(self.toggle_blink)
        self.blink_timer.start(500)

    def set_value(self, value):
        self.target_value = value
        self.history.append(value)
        self.is_alarm = value > self.max_threshold or value < self.min_threshold

    def animate_value(self):
        diff = self.target_value - self.current_value
        if abs(diff) > 0.01:
            self.current_value += diff * 0.15
            self.update()

    def toggle_blink(self):
        self.alarm_blink = not self.alarm_blink
        if self.is_alarm:
            self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        w = self.width()
        h = self.height()
        size = min(w, h - 40)
        cx = w / 2
        cy = h / 2 - 10
        radius = size * 0.38

        # Fond
        if self.is_alarm and self.alarm_blink:
            bg_color = QColor(244, 67, 54, 30)
        else:
            bg_color = QColor(37, 43, 59)

        painter.setBrush(QBrush(bg_color))
        painter.setPen(QPen(QColor(58, 65, 85), 1))
        painter.drawRoundedRect(2, 2, w - 4, h - 4, 12, 12)

        # Titre
        painter.setPen(QColor(138, 143, 157))
        painter.setFont(QFont("Segoe UI", 9))
        painter.drawText(QRectF(0, 8, w, 20), Qt.AlignCenter, self.title)

        # Arc de fond
        arc_rect = QRectF(cx - radius, cy - radius, radius * 2, radius * 2)
        start_angle = 225 * 16
        span_angle = -270 * 16

        pen = QPen(QColor(42, 48, 64), 8, Qt.SolidLine, Qt.RoundCap)
        painter.setPen(pen)
        painter.drawArc(arc_rect, start_angle, span_angle)

        # Calcul de la proportion
        value_range = self.max_val - self.min_val
        if value_range == 0:
            value_range = 1
        proportion = max(0, min(1, (self.current_value - self.min_val) / value_range))

        # Couleur selon seuils
        if self.current_value > self.max_threshold:
            color = QColor(244, 67, 54)  # Rouge
        elif self.current_value < self.min_threshold:
            color = QColor(255, 152, 0)  # Orange
        elif self.current_value > self.max_threshold * 0.85:
            color = QColor(255, 152, 0)  # Orange
        else:
            color = QColor(76, 175, 80)  # Vert

        # Arc de valeur avec gradient
        value_span = int(-270 * proportion) * 16
        gradient_pen = QPen(color, 8, Qt.SolidLine, Qt.RoundCap)
        painter.setPen(gradient_pen)
        painter.drawArc(arc_rect, start_angle, value_span)

        # Marqueurs de seuil
        for threshold, t_color in [
            (self.min_threshold, QColor(255, 152, 0, 150)),
            (self.max_threshold, QColor(244, 67, 54, 150))
        ]:
            t_prop = max(0, min(1, (threshold - self.min_val) / value_range))
            t_angle = math.radians(225 - 270 * t_prop)
            tx = cx + (radius + 8) * math.cos(t_angle)
            ty = cy - (radius + 8) * math.sin(t_angle)
            painter.setPen(Qt.NoPen)
            painter.setBrush(QBrush(t_color))
            painter.drawEllipse(int(tx) - 3, int(ty) - 3, 6, 6)

        # Valeur au centre
        painter.setPen(QColor(224, 224, 224))
        value_font = QFont("Segoe UI", 20, QFont.Bold)
        painter.setFont(value_font)
        value_text = f"{self.current_value:.1f}"
        painter.drawText(QRectF(cx - radius, cy - 15, radius * 2, 35),
                         Qt.AlignCenter, value_text)

        # Unité
        painter.setPen(QColor(138, 143, 157))
        painter.setFont(QFont("Segoe UI", 10))
        painter.drawText(QRectF(cx - radius, cy + 18, radius * 2, 20),
                         Qt.AlignCenter, self.unit)

        # Mini sparkline en bas
        if len(self.history) > 1:
            self.draw_sparkline(painter, 15, h - 28, w - 30, 20)

        # Indicateur d'alarme
        if self.is_alarm:
            painter.setPen(QPen(QColor(244, 67, 54, 180 if self.alarm_blink else 80), 2))
            painter.setBrush(Qt.NoBrush)
            painter.drawRoundedRect(2, 2, w - 4, h - 4, 12, 12)

            # Icône alarme
            painter.setPen(QColor(244, 67, 54))
            painter.setFont(QFont("Segoe UI", 12))
            painter.drawText(QRectF(w - 25, 5, 20, 20), Qt.AlignCenter, "⚠")

    def draw_sparkline(self, painter, x, y, w, h):
        if len(self.history) < 2:
            return

        points = list(self.history)
        min_h = min(points)
        max_h = max(points)
        range_h = max_h - min_h if max_h != min_h else 1

        path = QPainterPath()
        step_x = w / (len(points) - 1) if len(points) > 1 else w

        for i, val in enumerate(points):
            px = x + i * step_x
            py = y + h - (val - min_h) / range_h * h
            if i == 0:
                path.moveTo(px, py)
            else:
                path.lineTo(px, py)

        painter.setPen(QPen(QColor(76, 175, 80, 100), 1.5))
        painter.setBrush(Qt.NoBrush)
        painter.drawPath(path)


class ProductionGauge(QWidget):
    """Widget de gauge de production style image (cercle avec completed/planned)"""

    def __init__(self, name="", completed=0, planned=0, parent=None):
        super().__init__(parent)
        self.name = name
        self.completed = completed
        self.planned = planned
        self.setMinimumSize(180, 160)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

    def set_values(self, completed, planned):
        self.completed = completed
        self.planned = planned
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        w = self.width()
        h = self.height()

        # Fond card
        painter.setBrush(QBrush(QColor(37, 43, 59)))
        painter.setPen(QPen(QColor(58, 65, 85), 1))
        painter.drawRoundedRect(2, 2, w - 4, h - 4, 10, 10)

        # Nom en haut
        painter.setPen(QColor(224, 224, 224))
        painter.setFont(QFont("Segoe UI", 11, QFont.Bold))
        painter.drawText(QRectF(10, 5, w - 20, 25), Qt.AlignLeft | Qt.AlignVCenter, self.name)

        # Icône info
        painter.setPen(QColor(138, 143, 157))
        painter.setFont(QFont("Segoe UI", 10))
        painter.drawText(QRectF(w - 30, 5, 25, 25), Qt.AlignCenter, "ⓘ")

        # Gauge circulaire
        cx = w / 2
        cy = h / 2 + 5
        radius = min(w, h) * 0.28

        arc_rect = QRectF(cx - radius, cy - radius, radius * 2, radius * 2)

        # Arc de fond
        pen = QPen(QColor(42, 48, 64), 6, Qt.SolidLine, Qt.RoundCap)
        painter.setPen(pen)
        painter.drawArc(arc_rect, 225 * 16, -270 * 16)

        # Arc de progression
        if self.planned > 0:
            progress = min(1.0, self.completed / self.planned)
            color = QColor(76, 175, 80) if progress < 0.9 else QColor(255, 152, 0)
            pen = QPen(color, 6, Qt.SolidLine, Qt.RoundCap)
            painter.setPen(pen)
            painter.drawArc(arc_rect, 225 * 16, int(-270 * progress) * 16)

        # Valeurs au centre
        painter.setPen(QColor(224, 224, 224))
        painter.setFont(QFont("Segoe UI", 18, QFont.Bold))
        painter.drawText(QRectF(cx - radius, cy - 15, radius * 1.2, 30),
                         Qt.AlignRight, str(self.completed))

        painter.setPen(QColor(138, 143, 157))
        painter.setFont(QFont("Segoe UI", 12))
        painter.drawText(QRectF(cx + radius * 0.2, cy - 10, radius, 25),
                         Qt.AlignLeft, f"/{self.planned}")

        # Labels
        y_bottom = cy + radius + 8
        painter.setFont(QFont("Segoe UI", 8))

        # Completed
        painter.setPen(QColor(76, 175, 80))
        painter.setBrush(QBrush(QColor(76, 175, 80)))
        painter.drawEllipse(int(cx - 40), int(y_bottom), 6, 6)
        painter.setPen(QColor(138, 143, 157))
        painter.drawText(QRectF(cx - 32, y_bottom - 3, 50, 15), Qt.AlignLeft, "Completed")

        # Planned
        painter.setPen(QColor(255, 152, 0))
        painter.setBrush(QBrush(QColor(255, 152, 0)))
        painter.drawEllipse(int(cx + 20), int(y_bottom), 6, 6)
        painter.setPen(QColor(138, 143, 157))
        painter.drawText(QRectF(cx + 28, y_bottom - 3, 50, 15), Qt.AlignLeft, "Planned")


class ThresholdDialog(QDialog):
    """Dialogue pour modifier les seuils"""

    def __init__(self, param_name, min_val, max_val, min_threshold, max_threshold, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"Configure Thresholds - {param_name}")
        self.setFixedSize(400, 250)
        self.setStyleSheet("""
            QDialog {
                background-color: #1e2433;
                border: 1px solid #3a4155;
                border-radius: 10px;
            }
            QLabel {
                color: #e0e0e0;
                font-size: 13px;
            }
            QDoubleSpinBox {
                background-color: #252b3b;
                border: 2px solid #3a4155;
                border-radius: 6px;
                padding: 8px;
                color: #e0e0e0;
                font-size: 13px;
            }
            QDoubleSpinBox:focus {
                border: 2px solid #4CAF50;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(25, 25, 25, 25)

        title = QLabel(f"⚙ Threshold Settings for {param_name}")
        title.setFont(QFont("Segoe UI", 14, QFont.Bold))
        title.setStyleSheet("color: #4CAF50;")
        layout.addWidget(title)

        form = QFormLayout()
        form.setSpacing(12)

        self.min_spin = QDoubleSpinBox()
        self.min_spin.setRange(-9999, 9999)
        self.min_spin.setDecimals(2)
        self.min_spin.setValue(min_threshold)

        self.max_spin = QDoubleSpinBox()
        self.max_spin.setRange(-9999, 9999)
        self.max_spin.setDecimals(2)
        self.max_spin.setValue(max_threshold)

        form.addRow("⬇ Minimum Threshold:", self.min_spin)
        form.addRow("⬆ Maximum Threshold:", self.max_spin)

        layout.addLayout(form)

        # Buttons
        btn_layout = QHBoxLayout()
        cancel_btn = QPushButton("Cancel")
        cancel_btn.setObjectName("secondaryBtn")
        cancel_btn.clicked.connect(self.reject)

        save_btn = QPushButton("💾 Save")
        save_btn.clicked.connect(self.accept)

        btn_layout.addWidget(cancel_btn)
        btn_layout.addWidget(save_btn)
        layout.addLayout(btn_layout)


class MaintenanceRecordDialog(QDialog):
    """Dialog to add one maintenance record."""

    def __init__(self, db, machine_id, parent=None):
        super().__init__(parent)
        self.db = db
        self.machine_id = machine_id
        self.setWindowTitle("Add Maintenance Record")
        self.setMinimumSize(460, 420)
        self.setStyleSheet("""
            QDialog {
                background-color: #1e2433;
            }
            QLabel {
                color: #e0e0e0;
            }
            QLineEdit, QTextEdit, QComboBox, QDateEdit {
                background-color: #252b3b;
                border: 2px solid #3a4155;
                border-radius: 6px;
                padding: 8px;
                color: #e0e0e0;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(14)

        title = QLabel("Maintenance Record")
        title.setFont(QFont("Segoe UI", 16, QFont.Bold))
        title.setStyleSheet("color: #4CAF50;")
        layout.addWidget(title)

        form = QFormLayout()
        form.setSpacing(12)

        self.type_combo = QComboBox()
        self.type_combo.addItems([
            "Inspection",
            "Preventive",
            "Corrective",
            "Calibration",
            "Repair",
        ])

        self.technician_input = QLineEdit()
        self.technician_input.setPlaceholderText("Technician name")

        self.status_combo = QComboBox()
        self.status_combo.addItems(["Scheduled", "In Progress", "Completed"])

        self.date_input = QDateEdit()
        self.date_input.setCalendarPopup(True)
        self.date_input.setDate(QDate.currentDate())
        self.date_input.setDisplayFormat("yyyy-MM-dd")

        self.description_input = QTextEdit()
        self.description_input.setPlaceholderText("Describe the work performed or planned")
        self.description_input.setMinimumHeight(120)

        form.addRow("Type", self.type_combo)
        form.addRow("Technician", self.technician_input)
        form.addRow("Status", self.status_combo)
        form.addRow("Scheduled date", self.date_input)
        form.addRow("Description", self.description_input)
        layout.addLayout(form)

        actions = QHBoxLayout()
        cancel_btn = QPushButton("Cancel")
        cancel_btn.setObjectName("secondaryBtn")
        cancel_btn.clicked.connect(self.reject)

        save_btn = QPushButton("Save Record")
        save_btn.clicked.connect(self.save_record)

        actions.addWidget(cancel_btn)
        actions.addWidget(save_btn)
        layout.addLayout(actions)

    def save_record(self):
        description = self.description_input.toPlainText().strip()
        if not description:
            QMessageBox.warning(self, "Maintenance Record", "Description is required.")
            return

        status = self.status_combo.currentText()
        scheduled_date = self.date_input.date().toString("yyyy-MM-dd")
        completed_date = scheduled_date if status == "Completed" else None

        self.db.add_maintenance_record(
            self.machine_id,
            self.type_combo.currentText(),
            description,
            self.technician_input.text().strip(),
            status,
            scheduled_date,
            completed_date,
        )
        self.accept()


class MachineDetailWidget(QWidget):
    """Widget de détail d'une machine avec tous les paramètres"""
    back_clicked = pyqtSignal()

    def __init__(self, db, machine_info, parent=None):
        super().__init__(parent)
        self.db = db
        self.machine = machine_info
        self.gauges = {}
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Header
        header = self.create_header()
        layout.addWidget(header)

        # Tabs
        tabs = QTabWidget()
        tabs.setFont(QFont("Segoe UI", 11))

        # Tab 1 - Monitoring en temps réel
        monitoring_tab = self.create_monitoring_tab()
        tabs.addTab(monitoring_tab, "📊 Real-Time Monitoring")

        # Tab 2 - Seuils et Configuration
        config_tab = self.create_config_tab()
        tabs.addTab(config_tab, "⚙ Thresholds Configuration")

        # Tab 3 - Alarmes
        alarm_tab = self.create_alarm_tab()
        tabs.addTab(alarm_tab, "🔔 Alarms")

        maintenance_tab = self.create_maintenance_tab()
        tabs.addTab(maintenance_tab, "Maintenance")

        layout.addWidget(tabs)

    def create_header(self):
        header = QFrame()
        header.setFixedHeight(70)
        header.setStyleSheet("""
            QFrame {
                background-color: #1e2433;
                border-bottom: 2px solid #4CAF50;
            }
        """)

        h_layout = QHBoxLayout(header)
        h_layout.setContentsMargins(20, 10, 20, 10)

        # Bouton retour
        back_btn = QPushButton("← Back")
        back_btn.setFont(QFont("Segoe UI", 12))
        back_btn.setFixedWidth(100)
        back_btn.setCursor(Qt.PointingHandCursor)
        back_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: #4CAF50;
                border: 1px solid #4CAF50;
                border-radius: 6px;
                padding: 8px;
            }
            QPushButton:hover {
                background-color: rgba(76, 175, 80, 0.1);
            }
        """)
        back_btn.clicked.connect(self.back_clicked.emit)
        h_layout.addWidget(back_btn)

        # Info machine
        info_layout = QVBoxLayout()
        name_label = QLabel(f"🏭  {self.machine['name']}")
        name_label.setFont(QFont("Segoe UI", 18, QFont.Bold))
        name_label.setStyleSheet("color: #e0e0e0;")

        type_label = QLabel(f"{self.machine['machine_type']} • {self.machine['description']}")
        type_label.setFont(QFont("Segoe UI", 11))
        type_label.setStyleSheet("color: #8a8f9d;")

        info_layout.addWidget(name_label)
        info_layout.addWidget(type_label)
        h_layout.addLayout(info_layout, 1)

        # Status
        status = self.machine.get('status', 'running')
        status_colors = {
            'running': ('#4CAF50', 'RUNNING'),
            'warning': ('#FF9800', 'WARNING'),
            'error': ('#f44336', 'ERROR'),
            'stopped': ('#9E9E9E', 'STOPPED')
        }
        color, text = status_colors.get(status, ('#9E9E9E', 'UNKNOWN'))

        status_label = QLabel(f"● {text}")
        status_label.setFont(QFont("Segoe UI", 13, QFont.Bold))
        status_label.setStyleSheet(f"color: {color}; padding: 5px 15px; "
                                   f"background-color: {color}22; border-radius: 15px;")
        h_layout.addWidget(status_label)

        return header

    def create_monitoring_tab(self):
        widget = QWidget()
        widget.setStyleSheet("background-color: #1a1f2e;")

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background-color: #1a1f2e; }")

        content = QWidget()
        content.setStyleSheet("background-color: #1a1f2e;")
        grid = QGridLayout(content)
        grid.setSpacing(12)
        grid.setContentsMargins(15, 15, 15, 15)

        # Charger les paramètres
        params = self.db.get_machine_parameters(self.machine['id'])

        for i, param in enumerate(params):
            gauge = GaugeWidget(
                title=param['param_name'],
                unit=param['param_unit'],
                min_val=param['min_threshold'] * 0.5,
                max_val=param['max_threshold'] * 1.3,
                min_threshold=param['min_threshold'],
                max_threshold=param['max_threshold']
            )
            gauge.set_value(param['current_value'])
            gauge.setMinimumSize(200, 220)

            row = i // 4
            col = i % 4
            grid.addWidget(gauge, row, col)

            self.gauges[param['id']] = gauge

        scroll.setWidget(content)

        main_layout = QVBoxLayout(widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.addWidget(scroll)

        return widget

    def create_config_tab(self):
        widget = QWidget()
        widget.setStyleSheet("background-color: #1a1f2e;")
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(15, 15, 15, 15)

        title = QLabel("⚙ Parameter Thresholds Configuration")
        title.setFont(QFont("Segoe UI", 16, QFont.Bold))
        title.setStyleSheet("color: #4CAF50; padding: 10px;")
        layout.addWidget(title)

        # Table
        self.config_table = QTableWidget()
        self.config_table.setStyleSheet("""
            QTableWidget {
                background-color: #252b3b;
                border: 1px solid #3a4155;
                border-radius: 8px;
                color: #e0e0e0;
                gridline-color: #3a4155;
                font-size: 13px;
            }
            QTableWidget::item {
                padding: 10px;
                border-bottom: 1px solid #3a4155;
            }
            QTableWidget::item:selected {
                background-color: rgba(76, 175, 80, 0.2);
            }
            QHeaderView::section {
                background-color: #1e2433;
                color: #4CAF50;
                font-weight: bold;
                font-size: 12px;
                padding: 10px;
                border: 1px solid #3a4155;
            }
        """)

        params = self.db.get_machine_parameters(self.machine['id'])

        self.config_table.setColumnCount(6)
        self.config_table.setHorizontalHeaderLabels([
            "Parameter", "Unit", "Min Threshold", "Max Threshold", "Current Value", "Action"
        ])
        self.config_table.setRowCount(len(params))
        self.config_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.config_table.setAlternatingRowColors(False)
        self.config_table.verticalHeader().setVisible(False)

        for i, param in enumerate(params):
            self.config_table.setItem(i, 0, QTableWidgetItem(param['param_name']))
            self.config_table.setItem(i, 1, QTableWidgetItem(param['param_unit']))
            self.config_table.setItem(i, 2, QTableWidgetItem(str(param['min_threshold'])))
            self.config_table.setItem(i, 3, QTableWidgetItem(str(param['max_threshold'])))

            # Valeur actuelle avec couleur
            val_item = QTableWidgetItem(f"{param['current_value']:.2f}")
            if param['current_value'] > param['max_threshold'] or \
               param['current_value'] < param['min_threshold']:
                val_item.setForeground(QColor(244, 67, 54))
            else:
                val_item.setForeground(QColor(76, 175, 80))
            self.config_table.setItem(i, 4, val_item)

            # Bouton modifier
            edit_btn = QPushButton("✏ Edit")
            edit_btn.setStyleSheet("""
                QPushButton {
                    background-color: #4CAF50;
                    color: white;
                    border: none;
                    border-radius: 5px;
                    padding: 6px 12px;
                    font-size: 11px;
                }
                QPushButton:hover {
                    background-color: #66BB6A;
                }
            """)
            edit_btn.setCursor(Qt.PointingHandCursor)
            edit_btn.clicked.connect(lambda checked, p=param: self.edit_threshold(p))
            self.config_table.setCellWidget(i, 5, edit_btn)

        self.config_table.setRowHeight(0, 45)
        for i in range(len(params)):
            self.config_table.setRowHeight(i, 45)

        layout.addWidget(self.config_table)
        return widget

    def create_alarm_tab(self):
        widget = QWidget()
        widget.setStyleSheet("background-color: #1a1f2e;")
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(15, 15, 15, 15)

        title = QLabel("🔔 Active Alarms")
        title.setFont(QFont("Segoe UI", 16, QFont.Bold))
        title.setStyleSheet("color: #f44336; padding: 10px;")
        layout.addWidget(title)

        self.alarm_table = QTableWidget()
        self.alarm_table.setStyleSheet("""
            QTableWidget {
                background-color: #252b3b;
                border: 1px solid #3a4155;
                border-radius: 8px;
                color: #e0e0e0;
                gridline-color: #3a4155;
                font-size: 12px;
            }
            QTableWidget::item {
                padding: 8px;
            }
            QHeaderView::section {
                background-color: #1e2433;
                color: #f44336;
                font-weight: bold;
                padding: 8px;
                border: 1px solid #3a4155;
            }
        """)

        self.alarm_table.setColumnCount(6)
        self.alarm_table.setHorizontalHeaderLabels([
            "Time", "Parameter", "Value", "Threshold Type", "Threshold Value", "Action"
        ])
        self.alarm_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.alarm_table.verticalHeader().setVisible(False)

        self.refresh_alarms()
        layout.addWidget(self.alarm_table)

        # Bouton refresh
        refresh_btn = QPushButton("🔄 Refresh Alarms")
        refresh_btn.setFont(QFont("Segoe UI", 12))
        refresh_btn.setCursor(Qt.PointingHandCursor)
        refresh_btn.clicked.connect(self.refresh_alarms)
        layout.addWidget(refresh_btn)

        return widget

    def create_maintenance_tab(self):
        widget = QWidget()
        widget.setStyleSheet("background-color: #1a1f2e;")
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(12)

        header = QHBoxLayout()
        title = QLabel("Maintenance Records")
        title.setFont(QFont("Segoe UI", 16, QFont.Bold))
        title.setStyleSheet("color: #4CAF50; padding: 10px;")
        header.addWidget(title)
        header.addStretch()

        add_btn = QPushButton("Add Record")
        add_btn.clicked.connect(self.add_maintenance_record)
        header.addWidget(add_btn)
        layout.addLayout(header)

        self.maintenance_table = QTableWidget()
        self.maintenance_table.setColumnCount(8)
        self.maintenance_table.setHorizontalHeaderLabels([
            "Created", "Type", "Technician", "Status",
            "Scheduled", "Completed", "Description", "Action"
        ])
        self.maintenance_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.maintenance_table.verticalHeader().setVisible(False)
        self.maintenance_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.maintenance_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.maintenance_table.setStyleSheet("""
            QTableWidget {
                background-color: #252b3b;
                border: 1px solid #3a4155;
                border-radius: 8px;
                color: #e0e0e0;
                gridline-color: #3a4155;
                font-size: 12px;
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

        self.refresh_maintenance_records()
        return widget

    def refresh_maintenance_records(self):
        if not hasattr(self, "maintenance_table"):
            return

        records = self.db.get_maintenance_records(self.machine["id"])
        self.maintenance_table.setRowCount(len(records))

        for row, record in enumerate(records):
            values = [
                record.get("created_at"),
                record.get("maintenance_type"),
                record.get("technician"),
                record.get("status"),
                record.get("scheduled_date"),
                record.get("completed_date"),
                record.get("description"),
            ]
            for column, value in enumerate(values):
                item = QTableWidgetItem("" if value is None else str(value))
                if column == 3:
                    item.setTextAlignment(Qt.AlignCenter)
                self.maintenance_table.setItem(row, column, item)

            complete_btn = QPushButton("Complete")
            complete_btn.setEnabled(record.get("status") != "Completed")
            complete_btn.clicked.connect(lambda checked, rid=record["id"]: self.complete_maintenance_record(rid))
            self.maintenance_table.setCellWidget(row, 7, complete_btn)
            self.maintenance_table.setRowHeight(row, 42)

    def add_maintenance_record(self):
        dialog = MaintenanceRecordDialog(self.db, self.machine["id"], self)
        if dialog.exec_() == QDialog.Accepted:
            self.refresh_maintenance_records()

    def complete_maintenance_record(self, record_id):
        completed_date = QDate.currentDate().toString("yyyy-MM-dd")
        self.db.update_maintenance_status(record_id, "Completed", completed_date)
        self.refresh_maintenance_records()

    def edit_threshold(self, param):
        dialog = ThresholdDialog(
            param['param_name'],
            param['min_threshold'] * 0.5,
            param['max_threshold'] * 1.5,
            param['min_threshold'],
            param['max_threshold'],
            self
        )
        if dialog.exec_() == QDialog.Accepted:
            new_min = dialog.min_spin.value()
            new_max = dialog.max_spin.value()
            self.db.update_parameter_thresholds(param['id'], new_min, new_max)

            # Mettre à jour la gauge
            if param['id'] in self.gauges:
                self.gauges[param['id']].min_threshold = new_min
                self.gauges[param['id']].max_threshold = new_max
                self.gauges[param['id']].update()

            # Rafraîchir la table
            self.refresh_config_table()

    def refresh_config_table(self):
        params = self.db.get_machine_parameters(self.machine['id'])
        for i, param in enumerate(params):
            self.config_table.setItem(i, 2, QTableWidgetItem(str(param['min_threshold'])))
            self.config_table.setItem(i, 3, QTableWidgetItem(str(param['max_threshold'])))

    def refresh_alarms(self):
        alarms = self.db.get_active_alarms()
        machine_alarms = [a for a in alarms if a['machine_id'] == self.machine['id']]

        self.alarm_table.setRowCount(len(machine_alarms))

        for i, alarm in enumerate(machine_alarms):
            self.alarm_table.setItem(i, 0, QTableWidgetItem(str(alarm['timestamp'])))
            self.alarm_table.setItem(i, 1, QTableWidgetItem(alarm['param_name']))

            val_item = QTableWidgetItem(f"{alarm['value']:.2f}")
            val_item.setForeground(QColor(244, 67, 54))
            self.alarm_table.setItem(i, 2, val_item)

            self.alarm_table.setItem(i, 3, QTableWidgetItem(alarm['threshold_type']))
            self.alarm_table.setItem(i, 4, QTableWidgetItem(f"{alarm['threshold_value']:.2f}"))

            ack_btn = QPushButton("✓ Acknowledge")
            ack_btn.setStyleSheet("""
                QPushButton {
                    background-color: #FF9800;
                    color: white;
                    border: none;
                    border-radius: 5px;
                    padding: 5px 10px;
                    font-size: 11px;
                }
                QPushButton:hover { background-color: #FFA726; }
            """)
            ack_btn.setCursor(Qt.PointingHandCursor)
            ack_btn.clicked.connect(lambda checked, aid=alarm['id']: self.acknowledge(aid))
            self.alarm_table.setCellWidget(i, 5, ack_btn)

            self.alarm_table.setRowHeight(i, 40)

    def acknowledge(self, alarm_id):
        self.db.acknowledge_alarm(alarm_id)
        self.refresh_alarms()

    def update_data(self, machine_data):
        if 'parameters' in machine_data:
            for param_id, param_data in machine_data['parameters'].items():
                if param_id in self.gauges:
                    self.gauges[param_id].set_value(param_data['value'])

                    # Déclencher alarme si nécessaire
                    if param_data['is_alarm']:
                        threshold_type = "MAX" if param_data['value'] > param_data['max_threshold'] else "MIN"
                        threshold_val = param_data['max_threshold'] if threshold_type == "MAX" else param_data[
                            'min_threshold']
                        self.db.add_alarm(
                            self.machine['id'],
                            param_data['name'],
                            param_data['value'],
                            threshold_type,
                            threshold_val
                        )
