import sys
import time
from pathlib import Path

import cv2

# Permite importar o pacote localizado dentro de src/
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from ergomaker.vision.camera import Camera
from ergomaker.vision.pose_detector import PoseDetector


MODEL_PATH = Path(__file__).resolve().parents[1] / "models" / "pose_landmarker_lite.task"


def main():
    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Modelo não encontrado: {MODEL_PATH}"
        )

    camera = Camera(width=640, height=480)
    detector = PoseDetector(str(MODEL_PATH))

    start_time = time.monotonic()

    try:
        while True:
            # Captura um frame da webcam
            frame = camera.read()

            # O MediaPipe VIDEO exige timestamps crescentes
            timestamp_ms = int(
                (time.monotonic() - start_time) * 1000
            )

            # Detecta a pessoa e extrai os landmarks
            landmarks = detector.detect(frame, timestamp_ms)

            if landmarks is None:
                print("Nenhuma pessoa detectada.")

            else:
                print("\nPessoa detectada:")

                for name, point in landmarks.items():
                    print(
                        f"{name}: "
                        f"x={point['x']:.2f}, "
                        f"y={point['y']:.2f}, "
                        f"visibility={point['visibility']:.2f}, "
                        f"presence={point['presence']:.2f}"
                    )

                # Desenha os pontos e as conexões
                frame = detector.draw_landmarks(frame)

            # Exibe a imagem
            cv2.imshow(
                "ErgoMaker - Visao Computacional",
                frame
            )

            # Pressione Q para encerrar
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    finally:
        camera.release()
        detector.close()
        cv2.destroyAllWindows()

        print("\nRecursos liberados. Teste encerrado.")


if __name__ == "__main__":
    main()