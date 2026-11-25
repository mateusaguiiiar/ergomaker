import sys

from PySide6.QtWidgets import QApplication

from ergomaker.integration.factory import build_pipeline
from ergomaker.integration.worker import MonitorWorker
from ergomaker.interface.main_window import MainWindow
from ergomaker.interface.styles import APP_STYLE
from ergomaker.persistence.database import create_session_factory
from ergomaker.persistence.repository import Repository


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet(APP_STYLE)

    repo = Repository(create_session_factory())
    window = MainWindow(repo)
    view = window.monitoring_view
    current = {"worker": None}

    def stop_current():
        worker = current["worker"]
        if worker is not None and worker.isRunning():
            worker.stop()
            worker.wait()          # espera liberar a câmera

    def start():
        stop_current()
        worker = MonitorWorker(lambda: build_pipeline(repo))
        worker.result_ready.connect(view.update_result)
        worker.frame_ready.connect(view.update_frame)
        worker.calibrated.connect(view.on_calibrated)
        worker.failed.connect(view.show_error)
        worker.finished.connect(window.history_view.refresh)
        current["worker"] = worker
        worker.start()

    def pause():
        if current["worker"]:
            current["worker"].pause()

    def resume():
        if current["worker"]:
            current["worker"].resume()

    def calibrate():
        if current["worker"]:
            current["worker"].calibrate()

    view.start_requested.connect(start)
    view.pause_requested.connect(pause)
    view.resume_requested.connect(resume)
    view.stop_requested.connect(stop_current)
    view.calibrate_requested.connect(calibrate)
    app.aboutToQuit.connect(stop_current)

    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()