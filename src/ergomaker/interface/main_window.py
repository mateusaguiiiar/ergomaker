from PySide6.QtWidgets import (
    QHBoxLayout, QMainWindow, QPushButton, QStackedWidget, QVBoxLayout, QWidget,
)

from ergomaker.interface.views.history_view import HistoryView
from ergomaker.interface.views.home_view import HomeView
from ergomaker.interface.views.monitoring_view import MonitoringView
from ergomaker.interface.views.summary_view import SummaryView


class MainWindow(QMainWindow):
    def __init__(self, repo):
        super().__init__()
        self.setWindowTitle("ErgoMaker")
        self.resize(1000, 650)

        self.stack = QStackedWidget()

        self.home_view = HomeView(self.stack.setCurrentIndex)
        self.monitoring_view = MonitoringView()
        self.history_view = HistoryView(repo)
        self.summary_view = SummaryView()

        pages = [
            ("Início", self.home_view),
            ("Monitoramento", self.monitoring_view),
            ("Histórico", self.history_view),
            ("Resumo", self.summary_view),
        ]

        menu = QVBoxLayout()
        for index, (name, view) in enumerate(pages):
            self.stack.addWidget(view)
            button = QPushButton(name)
            button.setObjectName("NavButton")
            button.clicked.connect(lambda _=False, i=index: self.stack.setCurrentIndex(i))
            menu.addWidget(button)
        menu.addStretch()

        sidebar = QWidget()
        sidebar.setLayout(menu)
        sidebar.setFixedWidth(180)

        root = QWidget()
        layout = QHBoxLayout(root)
        layout.addWidget(sidebar)
        layout.addWidget(self.stack, 1)
        self.setCentralWidget(root)

        self.stack.currentChanged.connect(self._on_page_changed)

    def _on_page_changed(self, index):
        if self.stack.widget(index) is self.history_view:
            self.history_view.refresh()