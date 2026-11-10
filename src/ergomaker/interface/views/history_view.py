from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QFrame, QTableWidget, QTableWidgetItem,
    QHeaderView,
)


COLUMNS = ["Início", "Duração", "Boa postura", "Inadequada", "Sem leitura", "Alertas"]


def _fmt(seconds: float) -> str:
    seconds = int(seconds)
    return f"{seconds // 60}min {seconds % 60:02d}s"


class HistoryView(QWidget):
    def __init__(self, repo):
        super().__init__()
        self._repo = repo
        self.setup_ui()
        self.refresh()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 35, 40, 35)
        layout.setSpacing(20)

        title = QLabel("Histórico de sessões")
        title.setObjectName("PageTitle")
        description = QLabel("Consulte suas sessões anteriores.")
        description.setObjectName("PageDescription")
        layout.addWidget(title)
        layout.addWidget(description)

        history_card = QFrame()
        history_card.setObjectName("ContentCard")
        card_layout = QVBoxLayout(history_card)
        card_layout.setContentsMargins(25, 25, 25, 25)

        self.empty_message = QLabel("Nenhuma sessão registrada ainda.")
        card_layout.addWidget(self.empty_message)

        self.table = QTableWidget(0, len(COLUMNS))
        self.table.setHorizontalHeaderLabels(COLUMNS)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        self.table.setShowGrid(False)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        card_layout.addWidget(self.table)

        layout.addWidget(history_card)
        layout.addStretch()

    def refresh(self):
        sessions = self._repo.list_sessions()
        self.empty_message.setVisible(not sessions)
        self.table.setVisible(bool(sessions))
        self.table.setRowCount(len(sessions))
        for row, s in enumerate(sessions):
            values = [
                s["started_at"].strftime("%d/%m/%Y %H:%M"),
                _fmt(s["total_seconds"]),
                _fmt(s["good_seconds"]),
                _fmt(s["warning_seconds"]),
                _fmt(s["unknown_seconds"]),
                str(s["alert_count"]),
            ]
            for col, value in enumerate(values):
                self.table.setItem(row, col, QTableWidgetItem(value))