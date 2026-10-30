import cv2


class Camera:
    def __init__(self, camera_index=0, width=640, height=480):
        self.camera = cv2.VideoCapture(camera_index)

        if not self.camera.isOpened():
            raise RuntimeError("Não foi possível abrir a webcam.")

        self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, width)
        self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, height)

    def read(self):
        success, frame = self.camera.read()

        if not success:
            raise RuntimeError("Não foi possível capturar a imagem.")

        return frame

    def release(self):
        if self.camera.isOpened():
            self.camera.release()

