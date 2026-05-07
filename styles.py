# Thème sombre industriel inspiré de l'image
DARK_THEME = """
QMainWindow, QWidget {
    background-color: #1a1f2e;
    color: #e0e0e0;
    font-family: 'Segoe UI', 'Roboto', Arial, sans-serif;
}

QLabel {
    color: #e0e0e0;
}

QLineEdit {
    background-color: #252b3b;
    border: 2px solid #3a4155;
    border-radius: 8px;
    padding: 10px 15px;
    color: #e0e0e0;
    font-size: 14px;
    selection-background-color: #4CAF50;
}

QLineEdit:focus {
    border: 2px solid #4CAF50;
}

QLineEdit:hover {
    border: 2px solid #5a6175;
}

QPushButton {
    background-color: #4CAF50;
    color: white;
    border: none;
    border-radius: 8px;
    padding: 12px 24px;
    font-size: 14px;
    font-weight: bold;
    min-height: 20px;
}

QPushButton:hover {
    background-color: #66BB6A;
}

QPushButton:pressed {
    background-color: #388E3C;
}

QPushButton:disabled {
    background-color: #3a4155;
    color: #6a7185;
}

QPushButton#secondaryBtn {
    background-color: transparent;
    border: 2px solid #4CAF50;
    color: #4CAF50;
}

QPushButton#secondaryBtn:hover {
    background-color: rgba(76, 175, 80, 0.1);
}

QPushButton#dangerBtn {
    background-color: #f44336;
}

QPushButton#dangerBtn:hover {
    background-color: #ef5350;
}

QPushButton#warningBtn {
    background-color: #FF9800;
}

QPushButton#warningBtn:hover {
    background-color: #FFA726;
}

QComboBox {
    background-color: #252b3b;
    border: 2px solid #3a4155;
    border-radius: 8px;
    padding: 8px 15px;
    color: #e0e0e0;
    font-size: 13px;
    min-width: 120px;
}

QComboBox:hover {
    border: 2px solid #4CAF50;
}

QComboBox::drop-down {
    border: none;
    width: 30px;
}

QComboBox::down-arrow {
    width: 12px;
    height: 12px;
}

QComboBox QAbstractItemView {
    background-color: #252b3b;
    border: 2px solid #3a4155;
    color: #e0e0e0;
    selection-background-color: #4CAF50;
    selection-color: white;
    padding: 5px;
}

QScrollArea {
    border: none;
    background-color: transparent;
}

QScrollBar:vertical {
    background-color: #1a1f2e;
    width: 10px;
    border-radius: 5px;
}

QScrollBar::handle:vertical {
    background-color: #3a4155;
    border-radius: 5px;
    min-height: 30px;
}

QScrollBar::handle:vertical:hover {
    background-color: #4CAF50;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}

QScrollBar:horizontal {
    background-color: #1a1f2e;
    height: 10px;
    border-radius: 5px;
}

QScrollBar::handle:horizontal {
    background-color: #3a4155;
    border-radius: 5px;
    min-width: 30px;
}

QScrollBar::handle:horizontal:hover {
    background-color: #4CAF50;
}

QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
    width: 0px;
}

QTabWidget::pane {
    border: 1px solid #3a4155;
    border-radius: 8px;
    background-color: #1e2433;
}

QTabBar::tab {
    background-color: #252b3b;
    color: #8a8f9d;
    padding: 10px 20px;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
    margin-right: 2px;
    font-size: 13px;
}

QTabBar::tab:selected {
    background-color: #1e2433;
    color: #4CAF50;
    font-weight: bold;
}

QTabBar::tab:hover {
    color: #e0e0e0;
}

QMessageBox {
    background-color: #1a1f2e;
}

QMessageBox QLabel {
    color: #e0e0e0;
    font-size: 13px;
}

QCheckBox {
    color: #e0e0e0;
    spacing: 8px;
    font-size: 13px;
}

QCheckBox::indicator {
    width: 20px;
    height: 20px;
    border-radius: 4px;
    border: 2px solid #3a4155;
    background-color: #252b3b;
}

QCheckBox::indicator:checked {
    background-color: #4CAF50;
    border-color: #4CAF50;
}

QToolTip {
    background-color: #252b3b;
    color: #e0e0e0;
    border: 1px solid #4CAF50;
    border-radius: 4px;
    padding: 5px;
    font-size: 12px;
}

QGroupBox {
    border: 1px solid #3a4155;
    border-radius: 8px;
    margin-top: 10px;
    padding-top: 15px;
    font-weight: bold;
    color: #4CAF50;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 15px;
    padding: 0 5px;
}
"""

# Couleurs spécifiques
COLORS = {
    'bg_primary': '#1a1f2e',
    'bg_secondary': '#1e2433',
    'bg_card': '#252b3b',
    'bg_card_hover': '#2d3548',
    'accent_green': '#4CAF50',
    'accent_green_light': '#66BB6A',
    'accent_orange': '#FF9800',
    'accent_red': '#f44336',
    'accent_blue': '#2196F3',
    'accent_cyan': '#00BCD4',
    'text_primary': '#e0e0e0',
    'text_secondary': '#8a8f9d',
    'text_muted': '#5a6175',
    'border': '#3a4155',
    'border_light': '#4a5165',
    'gauge_green': '#4CAF50',
    'gauge_orange': '#FF9800',
    'gauge_red': '#f44336',
    'gauge_bg': '#2a3040',
    'sidebar_bg': '#151a28',
    'sidebar_active': '#1e2433',
    'chart_grid': '#2a3040',
}

CARD_STYLE = """
    background-color: #252b3b;
    border-radius: 12px;
    border: 1px solid #3a4155;
"""

CARD_HOVER_STYLE = """
    background-color: #2d3548;
    border-radius: 12px;
    border: 1px solid #4CAF50;
"""

SIDEBAR_STYLE = """
    background-color: #151a28;
    border-right: 1px solid #3a4155;
"""

HEADER_STYLE = """
    background-color: #1e2433;
    border-bottom: 1px solid #3a4155;
"""