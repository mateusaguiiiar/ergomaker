from PySide6.QtCore import QThread, Signal


class MonitorWorker(QThread):
    """Roda o pipeline fora da thread da interface e avisa por sinais."""

    result_ready = Signal(dict)    # PostureResult.to_dict()
    frame_ready = Signal(object)   # frame BGR (numpy) com os landmarks desenhados
    failed = Signal(str)
    calibrated = Signal(bool)

    def __init__(self, pipeline_factory):
        super().__init__()
        self._factory = pipeline_factory   # função que monta o pipeline
        self._stop_requested = False
        self._paused = False
        self._resume_requested = False
        self._calibrate_requested = False

    def stop(self):
        self._stop_requested = True

    def calibrate(self):
        self._calibrate_requested = True
    
    def pause(self):
        self._paused = True

    def resume(self):
        self._paused = False
        self._resume_requested = True

    def run(self):
        pipeline = None
        try:
            # câmera, detector e banco são criados DENTRO desta thread
            pipeline = self._factory()
            pipeline.start()
            while not self._stop_requested:
                if self._paused:
                    self.msleep(100)
                    continue
                if self._resume_requested:
                    pipeline.resume()
                    self._resume_requested = False
                result, frame = pipeline.step()
                if self._calibrate_requested:
                    ok = pipeline.calibrate()
                    self._calibrate_requested = False
                    self.calibrated.emit(ok)
                self.result_ready.emit(result.to_dict())
                self.frame_ready.emit(frame)
        except Exception as exc:
            self.failed.emit(str(exc))
        finally:
            if pipeline is not None:
                if pipeline.session_id is not None:
                    pipeline.stop()      # grava o resumo da sessão
                pipeline.close()         # libera câmera e detector