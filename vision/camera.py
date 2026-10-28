
import cv2


def main():
    camera = cv2.VideoCapture(0)

    if not camera.isOpened():
        print("Erro: não foi possível abrir a webcam.")
        return

    try:
        while True:
            success, frame = camera.read()

            if not success:
                print("Erro ao capturar imagem.")
                break

            cv2.imshow("ErgoMaker - Webcam", frame)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    finally:
        camera.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
