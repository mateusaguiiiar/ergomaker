import time
import cv2
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QImage, QPixmap
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFrame
)


class MonitoringView(QWidget):
    start_requested = Signal()
    pause_requested = Signal()
    resume_requested = Signal()
    stop_requested = Signal()
    calibrate_requested = Signal()

    def __init__(self):
        super().__init__()
        self._paused = False
        self._calibration_msg_until = 0.0
        self.setup_ui()
        self._set_running(False)

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 35, 40, 35)
        layout.setSpacing(20)

        title = QLabel("Monitoramento")
        title.setObjectName("PageTitle")

        description = QLabel("Acompanhe sua postura em tempo real.")
        description.setObjectName("PageDescription")

        layout.addWidget(title)
        layout.addWidget(description)

        camera_area = QFrame()
        camera_area.setObjectName("ContentCard")
        camera_area.setMinimumHeight(300)
        camera_layout = QVBoxLayout(camera_area)

        self.camera_label = QLabel("Aguardando inicialização da câmera...")
        self.camera_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        camera_layout.addWidget(self.camera_label)
        layout.addWidget(camera_area)

        self.status_label = QLabel("Estado: UNKNOWN")
        layout.addWidget(self.status_label)

        self.message_label = QLabel("As orientações posturais aparecerão aqui.")
        self.message_label.setObjectName("PageDescription")
        self.message_label.setWordWrap(True)
        layout.addWidget(self.message_label)

        buttons_layout = QHBoxLayout()
        self.start_button = QPushButton("Iniciar")
        self.calibrate_button = QPushButton("Calibrar Postura")
        self.pause_button = QPushButton("Pausar")
        self.stop_button = QPushButton("Encerrar")
        self.start_button.setObjectName("PrimaryButton")

        self.start_button.clicked.connect(self._on_start)
        self.calibrate_button.clicked.connect(self.calibrate_requested.emit)
        self.pause_button.clicked.connect(self._on_pause)
        self.stop_button.clicked.connect(self._on_stop)

        buttons_layout.addWidget(self.start_button)
        buttons_layout.addWidget(self.calibrate_button)
        buttons_layout.addWidget(self.pause_button)
        buttons_layout.addWidget(self.stop_button)
        layout.addLayout(buttons_layout)
        layout.addStretch()

    # botões
    def _set_running(self, running: bool):
        self.start_button.setEnabled(not running)
        self.calibrate_button.setEnabled(running)
        self.pause_button.setEnabled(running)
        self.stop_button.setEnabled(running)

    def _on_start(self):
        self._paused = False
        self.pause_button.setText("Pausar")
        self.camera_label.setText("Iniciando câmera...")
        self._set_running(True)
        self.start_requested.emit()

    def _on_pause(self):
        if self._paused:
            self._paused = False
            self.pause_button.setText("Pausar")
            self.calibrate_button.setEnabled(True)
            self.resume_requested.emit()
        else:
            self._paused = True
            self.pause_button.setText("Retomar")
            self.calibrate_button.setEnabled(False)
            self.pause_requested.emit()

    def _on_stop(self):
        self._set_running(False)
        self.camera_label.clear()
        self.camera_label.setText("Monitoramento encerrado.")
        self.status_label.setText("Estado: UNKNOWN")
        self.stop_requested.emit()

    def on_calibrated(self, ok: bool):
        self._calibration_msg_until = time.monotonic() + 2.5
        if ok:
            self.message_label.setText("Postura calibrada como referência!")
        else:
            self.message_label.setText(
                "Não foi possível calibrar. Posicione-se de frente para a câmera."
            )

    # slots chamados pelo worker
    def update_result(self, data: dict):
        self.status_label.setText(f"Estado: {data['status']}")
        if time.monotonic() >= self._calibration_msg_until:
            self.message_label.setText(data.get("message", ""))

    def update_frame(self, frame):
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb.shape
        image = QImage(rgb.data, w, h, ch * w, QImage.Format.Format_RGB888).copy()
        pixmap = QPixmap.fromImage(image).scaled(
            self.camera_label.size(),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        self.camera_label.setPixmap(pixmap)

    def show_error(self, text: str):
        self._set_running(False)
        self.camera_label.setText(f"Erro: {text}")