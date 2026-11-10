
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QFrame,
    QGridLayout
)


class SummaryView(QWidget):

    def __init__(self):
        super().__init__()

        self.setup_ui()

    def setup_ui(self):

        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 35, 40, 35)
        layout.setSpacing(20)

        title = QLabel("Resumo da sessão")
        title.setObjectName("PageTitle")

        description = QLabel(
            "Confira os resultados do seu monitoramento."
        )
        description.setObjectName("PageDescription")

        layout.addWidget(title)
        layout.addWidget(description)

        grid = QGridLayout()
        grid.setSpacing(15)

        indicators = [
            ("Duração total", "--"),
            ("Postura adequada", "--"),
            ("Postura inadequada", "--"),
            ("Quantidade de alertas", "--")
        ]

        for index, (name, value) in enumerate(indicators):

            card = QFrame()
            card.setObjectName("ContentCard")

            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(20, 20, 20, 20)

            name_label = QLabel(name)
            name_label.setObjectName("PageDescription")

            value_label = QLabel(value)
            value_label.setObjectName("PageTitle")

            card_layout.addWidget(name_label)
            card_layout.addWidget(value_label)

            grid.addWidget(
                card,
                index // 2,
                index % 2
            )

        layout.addLayout(grid)
        layout.addStretch()
