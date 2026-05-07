from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QStackedWidget, QFrame, QMessageBox, QCheckBox,
    QGraphicsDropShadowEffect, QSizePolicy, QSpacerItem
)
from PyQt5.QtCore import Qt, pyqtSignal, QPropertyAnimation, QEasingCurve, QTimer, QSize
from PyQt5.QtGui import QFont, QPainter, QLinearGradient, QColor, QIcon, QPen, QBrush, QPainterPath
import math


class AnimatedBackground(QWidget):
    """Arrière-plan animé avec particules industrielles"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.particles = []
        self.grid_offset = 0
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_animation)
        self.timer.start(50)

        # Créer les particules
        for _ in range(30):
            self.particles.append({
                'x': __import__('random').randint(0, 1920),
                'y': __import__('random').randint(0, 1080),
                'vx': __import__('random').uniform(-0.5, 0.5),
                'vy': __import__('random').uniform(-0.3, -1.0),
                'size': __import__('random').randint(2, 5),
                'alpha': __import__('random').randint(30, 100)
            })

    def update_animation(self):
        self.grid_offset = (self.grid_offset + 0.5) % 40
        for p in self.particles:
            p['x'] += p['vx']
            p['y'] += p['vy']
            if p['y'] < -10:
                p['y'] = self.height() + 10
                p['x'] = __import__('random').randint(0, self.width())
            if p['x'] < -10 or p['x'] > self.width() + 10:
                p['x'] = __import__('random').randint(0, self.width())
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        # Gradient de fond
        gradient = QLinearGradient(0, 0, self.width(), self.height())
        gradient.setColorAt(0, QColor(15, 20, 35))
        gradient.setColorAt(0.5, QColor(20, 27, 45))
        gradient.setColorAt(1, QColor(10, 15, 28))
        painter.fillRect(self.rect(), gradient)

        # Grille animée
        pen = QPen(QColor(76, 175, 80, 15))
        pen.setWidth(1)
        painter.setPen(pen)
        spacing = 40
        offset = int(self.grid_offset)
        for x in range(-spacing + offset, self.width() + spacing, spacing):
            painter.drawLine(x, 0, x, self.height())
        for y in range(-spacing + offset, self.height() + spacing, spacing):
            painter.drawLine(0, y, self.width(), y)

        # Particules
        for p in self.particles:
            color = QColor(76, 175, 80, p['alpha'])
            painter.setBrush(QBrush(color))
            painter.setPen(Qt.NoPen)
            painter.drawEllipse(int(p['x']), int(p['y']), p['size'], p['size'])

        # Cercles décoratifs
        for i, (cx, cy, r) in enumerate([
            (self.width() * 0.1, self.height() * 0.3, 150),
            (self.width() * 0.9, self.height() * 0.7, 200),
            (self.width() * 0.5, self.height() * 0.1, 100),
        ]):
            alpha = int(8 + 5 * math.sin(self.grid_offset * 0.1 + i))
            painter.setPen(QPen(QColor(76, 175, 80, alpha), 1))
            painter.setBrush(Qt.NoBrush)
            painter.drawEllipse(int(cx - r / 2), int(cy - r / 2), int(r), int(r))


class LoginWindow(QWidget):
    login_successful = pyqtSignal(dict)

    def __init__(self, db):
        super().__init__()
        self.db = db
        self.setWindowTitle("Industry 4.0 Monitor - Authentication")
        self.setMinimumSize(1200, 750)
        self.setup_ui()

    def setup_ui(self):
        # Layout principal avec fond animé
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)

        # Fond animé
        self.bg = AnimatedBackground(self)

        # Container central
        center_container = QHBoxLayout()
        center_container.setContentsMargins(0, 0, 0, 0)

        # Panneau gauche - Branding
        left_panel = self.create_branding_panel()

        # Panneau droit - Forms
        right_panel = self.create_form_panel()

        center_container.addWidget(left_panel, 1)
        center_container.addWidget(right_panel, 1)

        # Superposer sur le fond animé
        overlay = QWidget()
        overlay.setLayout(center_container)
        overlay.setStyleSheet("background-color: transparent;")

        main_layout.addWidget(overlay)

    def create_branding_panel(self):
        panel = QFrame()
        panel.setStyleSheet("background-color: transparent;")
        layout = QVBoxLayout(panel)
        layout.setAlignment(Qt.AlignCenter)
        layout.setContentsMargins(60, 60, 60, 60)
        layout.setSpacing(20)

        # Logo/Icône
        logo_label = QLabel("⚙")
        logo_label.setFont(QFont("Segoe UI", 72))
        logo_label.setAlignment(Qt.AlignCenter)
        logo_label.setStyleSheet("color: #4CAF50; background: transparent;")
        layout.addWidget(logo_label)

        # Titre
        title = QLabel("INDUSTRY 4.0")
        title.setFont(QFont("Segoe UI", 36, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("color: #4CAF50; background: transparent;")
        layout.addWidget(title)

        subtitle = QLabel("MONITORING SYSTEM")
        subtitle.setFont(QFont("Segoe UI", 18, QFont.Light))
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setStyleSheet("color: #8a8f9d; background: transparent; letter-spacing: 5px;")
        layout.addWidget(subtitle)

        # Séparateur
        sep = QFrame()
        sep.setFixedHeight(2)
        sep.setFixedWidth(100)
        sep.setStyleSheet("background-color: #4CAF50; border-radius: 1px;")
        sep_layout = QHBoxLayout()
        sep_layout.setAlignment(Qt.AlignCenter)
        sep_layout.addWidget(sep)
        layout.addLayout(sep_layout)

        # Description
        desc = QLabel("Real-time machine monitoring\nand production analytics platform")
        desc.setFont(QFont("Segoe UI", 13))
        desc.setAlignment(Qt.AlignCenter)
        desc.setStyleSheet("color: #6a7185; background: transparent; line-height: 1.6;")
        layout.addWidget(desc)

        # Features
        features = [
            "🔍  Real-time monitoring",
            "📊  Production analytics",
            "🔔  Smart alarm system",
            "🏭  Multi-zone management"
        ]
        for feat in features:
            feat_label = QLabel(feat)
            feat_label.setFont(QFont("Segoe UI", 12))
            feat_label.setAlignment(Qt.AlignCenter)
            feat_label.setStyleSheet("color: #8a8f9d; background: transparent; padding: 3px;")
            layout.addWidget(feat_label)

        return panel

    def create_form_panel(self):
        panel = QFrame()
        panel.setStyleSheet("background-color: transparent;")
        layout = QVBoxLayout(panel)
        layout.setAlignment(Qt.AlignCenter)
        layout.setContentsMargins(40, 40, 40, 40)

        # Card de formulaire
        form_card = QFrame()
        form_card.setFixedSize(420, 580)
        form_card.setStyleSheet("""
            QFrame {
                background-color: rgba(30, 36, 51, 0.95);
                border-radius: 16px;
                border: 1px solid rgba(58, 65, 85, 0.8);
            }
        """)

        # Effet d'ombre
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(40)
        shadow.setColor(QColor(0, 0, 0, 80))
        shadow.setOffset(0, 10)
        form_card.setGraphicsEffect(shadow)

        card_layout = QVBoxLayout(form_card)
        card_layout.setContentsMargins(35, 30, 35, 30)
        card_layout.setSpacing(0)

        # Stacked widget pour login/signup
        self.stacked = QStackedWidget()
        self.stacked.setStyleSheet("background: transparent;")

        # Page Login
        login_page = self.create_login_page()
        self.stacked.addWidget(login_page)

        # Page Signup
        signup_page = self.create_signup_page()
        self.stacked.addWidget(signup_page)

        card_layout.addWidget(self.stacked)
        layout.addWidget(form_card, alignment=Qt.AlignCenter)

        return panel

    def create_login_page(self):
        page = QWidget()
        page.setStyleSheet("background: transparent;")
        layout = QVBoxLayout(page)
        layout.setSpacing(15)
        layout.setContentsMargins(0, 0, 0, 0)

        # Header
        header = QLabel("Welcome Back")
        header.setFont(QFont("Segoe UI", 24, QFont.Bold))
        header.setStyleSheet("color: #e0e0e0; background: transparent;")
        header.setAlignment(Qt.AlignCenter)
        layout.addWidget(header)

        sub_header = QLabel("Sign in to your account")
        sub_header.setFont(QFont("Segoe UI", 12))
        sub_header.setStyleSheet("color: #6a7185; background: transparent;")
        sub_header.setAlignment(Qt.AlignCenter)
        layout.addWidget(sub_header)

        layout.addSpacing(20)

        # Username
        self.login_username = self.create_input("👤", "Username", False)
        layout.addWidget(self.login_username)

        # Password
        self.login_password = self.create_input("🔒", "Password", True)
        layout.addWidget(self.login_password)

        # Remember me + Forgot
        options_layout = QHBoxLayout()
        remember = QCheckBox("Remember me")
        remember.setStyleSheet("color: #8a8f9d; background: transparent; font-size: 12px;")
        forgot = QPushButton("Forgot password?")
        forgot.setStyleSheet("""
            QPushButton {
                color: #4CAF50; background: transparent; border: none;
                font-size: 12px; text-decoration: underline;
            }
            QPushButton:hover { color: #66BB6A; }
        """)
        forgot.setCursor(Qt.PointingHandCursor)
        options_layout.addWidget(remember)
        options_layout.addWidget(forgot)
        layout.addLayout(options_layout)

        layout.addSpacing(10)

        # Login Button
        login_btn = QPushButton("🔓  SIGN IN")
        login_btn.setFont(QFont("Segoe UI", 14, QFont.Bold))
        login_btn.setFixedHeight(48)
        login_btn.setCursor(Qt.PointingHandCursor)
        login_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #4CAF50, stop:1 #66BB6A);
                color: white; border: none; border-radius: 10px;
                font-size: 14px; font-weight: bold;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #66BB6A, stop:1 #81C784);
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #388E3C, stop:1 #4CAF50);
            }
        """)
        login_btn.clicked.connect(self.handle_login)
        layout.addWidget(login_btn)

        # Status label
        self.login_status = QLabel("")
        self.login_status.setFont(QFont("Segoe UI", 11))
        self.login_status.setAlignment(Qt.AlignCenter)
        self.login_status.setStyleSheet("color: #f44336; background: transparent;")
        self.login_status.setWordWrap(True)
        layout.addWidget(self.login_status)

        layout.addStretch()

        # Switch to signup
        switch_layout = QHBoxLayout()
        switch_label = QLabel("Don't have an account?")
        switch_label.setStyleSheet("color: #6a7185; background: transparent; font-size: 13px;")
        switch_btn = QPushButton("Sign Up")
        switch_btn.setStyleSheet("""
            QPushButton {
                color: #4CAF50; background: transparent; border: none;
                font-size: 13px; font-weight: bold;
            }
            QPushButton:hover { color: #66BB6A; }
        """)
        switch_btn.setCursor(Qt.PointingHandCursor)
        switch_btn.clicked.connect(lambda: self.stacked.setCurrentIndex(1))
        switch_layout.addStretch()
        switch_layout.addWidget(switch_label)
        switch_layout.addWidget(switch_btn)
        switch_layout.addStretch()
        layout.addLayout(switch_layout)

        return page

    def create_signup_page(self):
        page = QWidget()
        page.setStyleSheet("background: transparent;")
        layout = QVBoxLayout(page)
        layout.setSpacing(12)
        layout.setContentsMargins(0, 0, 0, 0)

        # Header
        header = QLabel("Create Account")
        header.setFont(QFont("Segoe UI", 24, QFont.Bold))
        header.setStyleSheet("color: #e0e0e0; background: transparent;")
        header.setAlignment(Qt.AlignCenter)
        layout.addWidget(header)

        sub_header = QLabel("Register as a new operator")
        sub_header.setFont(QFont("Segoe UI", 12))
        sub_header.setStyleSheet("color: #6a7185; background: transparent;")
        sub_header.setAlignment(Qt.AlignCenter)
        layout.addWidget(sub_header)

        layout.addSpacing(10)

        # Nom et Prénom
        name_layout = QHBoxLayout()
        self.signup_firstname = self.create_input("", "First Name", False)
        self.signup_lastname = self.create_input("", "Last Name", False)
        name_layout.addWidget(self.signup_firstname)
        name_layout.addWidget(self.signup_lastname)
        layout.addLayout(name_layout)

        # Username
        self.signup_username = self.create_input("👤", "Username", False)
        layout.addWidget(self.signup_username)

        # Email
        self.signup_email = self.create_input("📧", "Email Address", False)
        layout.addWidget(self.signup_email)

        # Password
        self.signup_password = self.create_input("🔒", "Password", True)
        layout.addWidget(self.signup_password)

        # Confirm Password
        self.signup_confirm = self.create_input("🔒", "Confirm Password", True)
        layout.addWidget(self.signup_confirm)

        layout.addSpacing(5)

        # Signup Button
        signup_btn = QPushButton("📝  CREATE ACCOUNT")
        signup_btn.setFont(QFont("Segoe UI", 14, QFont.Bold))
        signup_btn.setFixedHeight(48)
        signup_btn.setCursor(Qt.PointingHandCursor)
        signup_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #4CAF50, stop:1 #66BB6A);
                color: white; border: none; border-radius: 10px;
                font-size: 14px; font-weight: bold;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #66BB6A, stop:1 #81C784);
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #388E3C, stop:1 #4CAF50);
            }
        """)
        signup_btn.clicked.connect(self.handle_signup)
        layout.addWidget(signup_btn)

        # Status
        self.signup_status = QLabel("")
        self.signup_status.setFont(QFont("Segoe UI", 11))
        self.signup_status.setAlignment(Qt.AlignCenter)
        self.signup_status.setWordWrap(True)
        self.signup_status.setStyleSheet("background: transparent;")
        layout.addWidget(self.signup_status)

        layout.addStretch()

        # Switch to login
        switch_layout = QHBoxLayout()
        switch_label = QLabel("Already have an account?")
        switch_label.setStyleSheet("color: #6a7185; background: transparent; font-size: 13px;")
        switch_btn = QPushButton("Sign In")
        switch_btn.setStyleSheet("""
            QPushButton {
                color: #4CAF50; background: transparent; border: none;
                font-size: 13px; font-weight: bold;
            }
            QPushButton:hover { color: #66BB6A; }
        """)
        switch_btn.setCursor(Qt.PointingHandCursor)
        switch_btn.clicked.connect(lambda: self.stacked.setCurrentIndex(0))
        switch_layout.addStretch()
        switch_layout.addWidget(switch_label)
        switch_layout.addWidget(switch_btn)
        switch_layout.addStretch()
        layout.addLayout(switch_layout)

        return page

    def create_input(self, icon, placeholder, is_password):
        line_edit = QLineEdit()
        line_edit.setPlaceholderText(f"  {icon}  {placeholder}" if icon else f"  {placeholder}")
        if is_password:
            line_edit.setEchoMode(QLineEdit.Password)
        line_edit.setFixedHeight(44)
        line_edit.setFont(QFont("Segoe UI", 12))
        line_edit.setStyleSheet("""
            QLineEdit {
                background-color: rgba(37, 43, 59, 0.8);
                border: 2px solid #3a4155;
                border-radius: 10px;
                padding: 8px 15px;
                color: #e0e0e0;
                font-size: 13px;
            }
            QLineEdit:focus {
                border: 2px solid #4CAF50;
                background-color: rgba(37, 43, 59, 1.0);
            }
            QLineEdit:hover {
                border: 2px solid #5a6175;
            }
        """)
        return line_edit

    def handle_login(self):
        username = self.login_username.text().strip()
        password = self.login_password.text().strip()

        if not username or not password:
            self.login_status.setStyleSheet("color: #FF9800; background: transparent;")
            self.login_status.setText("⚠ Please fill in all fields")
            return

        success, user_info, message = self.db.login_user(username, password)

        if success:
            self.login_status.setStyleSheet("color: #4CAF50; background: transparent;")
            self.login_status.setText("✅ " + message)
            QTimer.singleShot(800, lambda: self.login_successful.emit(user_info))
        else:
            self.login_status.setStyleSheet("color: #f44336; background: transparent;")
            self.login_status.setText("❌ " + message)

    def handle_signup(self):
        first_name = self.signup_firstname.text().strip()
        last_name = self.signup_lastname.text().strip()
        username = self.signup_username.text().strip()
        email = self.signup_email.text().strip()
        password = self.signup_password.text().strip()
        confirm = self.signup_confirm.text().strip()

        if not all([username, email, password, confirm]):
            self.signup_status.setStyleSheet("color: #FF9800; background: transparent;")
            self.signup_status.setText("⚠ Please fill in all required fields")
            return

        if password != confirm:
            self.signup_status.setStyleSheet("color: #f44336; background: transparent;")
            self.signup_status.setText("❌ Passwords do not match!")
            return

        if len(password) < 6:
            self.signup_status.setStyleSheet("color: #f44336; background: transparent;")
            self.signup_status.setText("❌ Password must be at least 6 characters")
            return

        if "@" not in email or "." not in email:
            self.signup_status.setStyleSheet("color: #f44336; background: transparent;")
            self.signup_status.setText("❌ Invalid email format")
            return

        success, message = self.db.register_user(username, email, password, first_name, last_name)

        if success:
            self.signup_status.setStyleSheet("color: #4CAF50; background: transparent;")
            self.signup_status.setText("✅ Account created! Redirecting to login...")
            QTimer.singleShot(1500, lambda: self.stacked.setCurrentIndex(0))
            # Clear fields
            self.signup_firstname.clear()
            self.signup_lastname.clear()
            self.signup_username.clear()
            self.signup_email.clear()
            self.signup_password.clear()
            self.signup_confirm.clear()
        else:
            self.signup_status.setStyleSheet("color: #f44336; background: transparent;")
            self.signup_status.setText("❌ " + message)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.bg.setGeometry(self.rect())

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Return or event.key() == Qt.Key_Enter:
            if self.stacked.currentIndex() == 0:
                self.handle_login()
            else:
                self.handle_signup()