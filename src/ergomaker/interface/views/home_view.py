from PySide6.QtCore import Qt

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QPushButton,
    QFrame
)


class HomeView(QWidget):

    def __init__(self, navigate):
        super().__init__()

        self.navigate = navigate
        self.setup_ui()

    def setup_ui(self):

        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 35, 40, 35)
        layout.setSpacing(20)

        title = QLabel("Bem-vindo ao ErgoMaker")
        title.setObjectName("PageTitle")

        description = QLabel(
            "Cuide da sua postura e acompanhe seus hábitos."
        )
        description.setObjectName("PageDescription")

        layout.addWidget(title)
        layout.addWidget(description)

        layout.addSpacing(20)

        # Card de apresentação
        card = QFrame()
        card.setObjectName("ContentCard")

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(25, 25, 25, 25)
        card_layout.setSpacing(15)

        card_title = QLabel("Monitoramento postural")
        card_title.setObjectName("CardTitle")

        card_description = QLabel(
            "Utilize sua webcam para acompanhar sua postura "
            "durante o trabalho ou estudo."
        )
        card_description.setWordWrap(True)

        start_button = QPushButton("Iniciar monitoramento")
        start_button.setObjectName("PrimaryButton")
        start_button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )

        start_button.clicked.connect(
            lambda: self.navigate(1)
        )

        card_layout.addWidget(card_title)
        card_layout.addWidget(card_description)
        card_layout.addWidget(start_button)

        layout.addWidget(card)
        layout.addStretch()
