import time
from dataclasses import replace


class MonitoringPipeline:
    """Câmera -> detector -> analisador -> alerta -> persistência. Sem Qt aqui."""

    def __init__(self, camera, detector, analyzer, timer, stats, repo,
                 clock=time.monotonic, notifier=None):
        self._camera = camera
        self._detector = detector
        self._analyzer = analyzer
        self._timer = timer
        self._stats = stats
        self._repo = repo
        self._clock = clock
        self._notifier = notifier   # ex.: ArduinoAlert (opcional)
        self.session_id = None
        self._last_key = None
        self._last_tick = None
        self._last_landmarks = None

    def start(self):
        self.session_id = self._repo.start_session()
        self._last_tick = self._clock()

    def pause(self):
        pass  # o worker simplesmente para de chamar step()

    def resume(self):
        # evita contar o tempo pausado nas estatísticas e no timer de alerta
        self._last_tick = self._clock()
        self._timer.reset()

    def step(self):
        """Processa um frame. Retorna (resultado, frame com landmarks desenhados)."""
        frame = self._camera.read()
        now = self._clock()

        # o MediaPipe em modo VIDEO exige timestamps crescentes, em ms
        landmarks = self._detector.detect(frame, int(now * 1000))
        self._last_landmarks = landmarks
        result = self._analyzer.analyze(landmarks)

        is_bad = result.status.value == "WARNING"
        alert = self._timer.update(is_bad, now)
        result = replace(
            result,
            alert=alert,
            warning_seconds=self._timer.bad_duration(now),
        )

        self._stats.add(result.status, now - self._last_tick)
        self._last_tick = now
        if alert:
            self._stats.alert_count += 1
            if self._notifier is not None:
                self._notifier.alert()

        data = result.to_dict()
        key = (data["status"], tuple(data["issues"]))
        if alert or key != self._last_key:     # grava só mudanças e alertas
            self._repo.save_event(self.session_id, data)
            self._last_key = key

        return result, self._detector.draw_landmarks(frame)

    def calibrate(self) -> bool:
        """Define os últimos landmarks detectados como postura de referência."""
        ok = self._analyzer.calibrate(self._last_landmarks)
        if ok:
            self._timer.reset()
            self._last_key = None
        return ok

    def stop(self):
        self._repo.end_session(self.session_id, self._stats.to_dict())

    def close(self):
        self._camera.release()
        self._detector.close()
        if self._notifier is not None:
            self._notifier.close()