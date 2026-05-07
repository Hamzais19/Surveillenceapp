import sys
from PyQt5.QtWidgets import QApplication, QStackedWidget
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from database import Database
from login_window import LoginWindow
from main_dashboard import MainDashboard
from styles import DARK_THEME


class IndustryMonitorApp:
    def __init__(self):
        self.app = QApplication(sys.argv)
        self.app.setStyle("Fusion")
        self.app.setStyleSheet(DARK_THEME)

        # Initialiser la base de données
        self.db = Database()

        # Fenêtre principale
        self.main_stack = QStackedWidget()
        self.main_stack.setWindowTitle(" Real-Time Monitoring System")
        self.main_stack.setMinimumSize(1200, 750)

        # Page de login
        self.login_window = LoginWindow(self.db)
        self.login_window.login_successful.connect(self.on_login_success)
        self.main_stack.addWidget(self.login_window)

        self.dashboard = None

    def on_login_success(self, user_info):
        """Appelé après un login réussi"""
        # Créer le dashboard
        self.dashboard = MainDashboard(self.db, user_info)
        self.dashboard.logout_signal.connect(self.on_logout)
        self.dashboard.show()

        # Cacher la fenêtre de login
        self.main_stack.hide()

    def on_logout(self):
        """Appelé lors du logout"""
        if self.dashboard:
            self.dashboard.close()
            self.dashboard = None

        # Recréer la fenêtre de login proprement
        self.login_window = LoginWindow(self.db)
        self.login_window.login_successful.connect(self.on_login_success)

        # Vider et réajouter au stack
        while self.main_stack.count() > 0:
            widget = self.main_stack.widget(0)
            self.main_stack.removeWidget(widget)

        self.main_stack.addWidget(self.login_window)
        self.main_stack.show()
        self.main_stack.showMaximized()

    def run(self):
        self.main_stack.showMaximized()
        sys.exit(self.app.exec_())


if __name__ == "__main__":
    app = IndustryMonitorApp()
    app.run()