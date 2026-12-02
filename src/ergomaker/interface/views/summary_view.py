from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QFrame,
    QGridLayout
)


def _fmt(seconds: float) -> str:
    seconds = int(seconds)
    return f"{seconds // 60}min {seconds % 60:02d}s"


def _pct(part: float, total: float) -> str:
    return f" ({part / total:.0%})" if total > 0 else ""


class SummaryView(QWidget):

    def __init__(self, repo=None):
        super().__init__()

        self._repo = repo
        self._values = {}
        self.setup_ui()
        self.refresh()

    def setup_ui(self):

        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 35, 40, 35)
        layout.setSpacing(20)

        title = QLabel("Resumo da sessão")
        title.setObjectName("PageTitle")

        self.description = QLabel(
            "Confira os resultados do seu monitoramento."
        )
        self.description.setObjectName("PageDescription")

        layout.addWidget(title)
        layout.addWidget(self.description)

        grid = QGridLayout()
        grid.setSpacing(15)

        indicators = [
            ("total", "Duração total"),
            ("good", "Postura adequada"),
            ("warning", "Postura inadequada"),
            ("alerts", "Quantidade de alertas"),
        ]

        for index, (key, name) in enumerate(indicators):

            card = QFrame()
            card.setObjectName("ContentCard")

            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(20, 20, 20, 20)

            name_label = QLabel(name)
            name_label.setObjectName("PageDescription")

            value_label = QLabel("--")
            value_label.setObjectName("PageTitle")
            self._values[key] = value_label

            card_layout.addWidget(name_label)
            card_layout.addWidget(value_label)

            grid.addWidget(
                card,
                index // 2,
                index % 2
            )

        layout.addLayout(grid)
        layout.addStretch()

    def refresh(self):
        """Mostra a sessão mais recente salva no banco."""
        if self._repo is None:
            return
        sessions = self._repo.list_sessions()
        if sessions:
            self.show_session(sessions[0])

    def show_session(self, s: dict):
        total = s["total_seconds"]
        self.description.setText(
            f"Sessão de {s['started_at'].strftime('%d/%m/%Y às %H:%M')}."
        )
        self._values["total"].setText(_fmt(total))
        self._values["good"].setText(_fmt(s["good_seconds"]) + _pct(s["good_seconds"], total))
        self._values["warning"].setText(_fmt(s["warning_seconds"]) + _pct(s["warning_seconds"], total))
        self._values["alerts"].setText(str(s["alert_count"]))
