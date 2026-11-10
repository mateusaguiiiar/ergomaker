from PySide6.QtCore import Qt

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QFrame
)


class MonitoringView(QWidget):

    def __init__(self):
        super().__init__()

        self.setup_ui()

    def setup_ui(self):

        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 35, 40, 35)
        layout.setSpacing(20)

        title = QLabel("Monitoramento")
        title.setObjectName("PageTitle")

        description = QLabel(
            "Acompanhe sua postura em tempo real."
        )
        description.setObjectName("PageDescription")

        layout.addWidget(title)
        layout.addWidget(description)

        camera_area = QFrame()
        camera_area.setObjectName("ContentCard")
        camera_area.setMinimumHeight(300)

        camera_layout = QVBoxLayout(camera_area)

        camera_label = QLabel(
            "Aguardando inicialização da câmera..."
        )
        camera_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        camera_layout.addWidget(camera_label)

        layout.addWidget(camera_area)

        status = QLabel("Estado: UNKNOWN")
        layout.addWidget(status)

        message = QLabel(
            "As orientações posturais aparecerão aqui."
        )
        message.setObjectName("PageDescription")

        layout.addWidget(message)

        buttons_layout = QHBoxLayout()

        start = QPushButton("Iniciar")
        pause = QPushButton("Pausar")
        stop = QPushButton("Encerrar")

        start.setObjectName("PrimaryButton")

        buttons_layout.addWidget(start)
        buttons_layout.addWidget(pause)
        buttons_layout.addWidget(stop)

        layout.addLayout(buttons_layout)
        layout.addStretch()
