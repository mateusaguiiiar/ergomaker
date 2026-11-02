
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QFrame
)


class HistoryView(QWidget):

    def __init__(self):
        super().__init__()

        self.setup_ui()

    def setup_ui(self):

        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 35, 40, 35)
        layout.setSpacing(20)

        title = QLabel("Histórico de sessões")
        title.setObjectName("PageTitle")

        description = QLabel(
            "Consulte suas sessões anteriores."
        )
        description.setObjectName("PageDescription")

        layout.addWidget(title)
        layout.addWidget(description)

        history_card = QFrame()
        history_card.setObjectName("ContentCard")

        card_layout = QVBoxLayout(history_card)
        card_layout.setContentsMargins(25, 25, 25, 25)

        empty_message = QLabel(
            "Nenhuma sessão registrada ainda."
        )

        card_layout.addWidget(empty_message)

        layout.addWidget(history_card)
        layout.addStretch()
