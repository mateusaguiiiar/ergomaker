import time

import cv2
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QImage, QPixmap
from PySide6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFrame
)

# status do analisador -> (texto, cor)
STATUS_TEXT = {
    "GOOD": ("Postura adequada", "#22C55E"),
    "WARNING": ("Postura inadequada", "#F59E0B"),
    "UNKNOWN": ("Sem leitura", "#9CA3AF"),
}
ALERT_COLOR = "#EF4444"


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
        self.has_error = False
        self.setup_ui()
        self._set_running(False)

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 35, 40, 35)
        layout.setSpacing(20)

        title = QLabel("Monitoramento")
        title.setObjectName("PageTitle")

        description = QLabel(
            "Acompanhe sua postura em tempo real. Sente-se bem e clique em "
            "\"Calibrar Postura\" para usar essa posição como referência."
        )
        description.setObjectName("PageDescription")
        description.setWordWrap(True)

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

        self.status_label = QLabel()
        self.status_label.setObjectName("CardTitle")
        layout.addWidget(self.status_label)
        self._set_status("UNKNOWN")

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

    def _set_status(self, status: str, alert: bool = False, warning_seconds: float = 0.0):
        text, color = STATUS_TEXT.get(status, STATUS_TEXT["UNKNOWN"])
        if alert or (status == "WARNING" and warning_seconds >= 5):
            text = f"⚠ {text} há {int(warning_seconds)}s"
            color = ALERT_COLOR
        self.status_label.setText(f"Estado: {text}")
        self.status_label.setStyleSheet(f"color: {color}; font-weight: bold;")

    # botões
    def _set_running(self, running: bool):
        self.start_button.setEnabled(not running)
        self.calibrate_button.setEnabled(running)
        self.pause_button.setEnabled(running)
        self.stop_button.setEnabled(running)

    def _on_start(self):
        self._paused = False
        self.has_error = False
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
            self.status_label.setText("Estado: Pausado")
            self.status_label.setStyleSheet("color: #9CA3AF; font-weight: bold;")
            self.pause_requested.emit()

    def _on_stop(self):
        self._set_running(False)
        self.camera_label.clear()
        self.camera_label.setText("Monitoramento encerrado.")
        self._set_status("UNKNOWN")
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
        if self._paused:
            return
        self._set_status(
            data["status"], data.get("alert", False), data.get("warning_seconds", 0.0)
        )
        if time.monotonic() >= self._calibration_msg_until:
            self.message_label.setText(data.get("message", ""))
        if data.get("alert"):
            QApplication.beep()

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
        self.has_error = True
        self._set_running(False)
        self.camera_label.setText(f"Erro: {text}")
