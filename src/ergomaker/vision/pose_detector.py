import cv2
import mediapipe as mp

from ergomaker.vision.landmarks import extract_landmarks


class PoseDetector:
    CONNECTIONS = [
        (7, 8),
        (11, 12),
        (11, 23),
        (12, 24),
        (23, 24),
        (7, 11),
        (8, 12),
    ]

    def __init__(self, model_path):
        options = mp.tasks.vision.PoseLandmarkerOptions(
            base_options=mp.tasks.BaseOptions(
                model_asset_path=model_path
            ),
            running_mode=mp.tasks.vision.RunningMode.VIDEO,
            num_poses=1,
            min_pose_detection_confidence=0.5,
            min_pose_presence_confidence=0.5,
            min_tracking_confidence=0.5,
        )

        self.detector = mp.tasks.vision.PoseLandmarker.create_from_options(
            options
        )

        self.last_pose = None

    def detect(self, frame, timestamp_ms):
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        mp_image = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=rgb_frame
        )

        result = self.detector.detect_for_video(mp_image, timestamp_ms)

        if not result.pose_landmarks:
            self.last_pose = None
            return None

        self.last_pose = result.pose_landmarks[0]

        return extract_landmarks(self.last_pose)

    def draw_landmarks(self, frame):
        if self.last_pose is None:
            return frame

        height, width = frame.shape[:2]

        # Desenha as conexões entre os pontos.
        for start, end in self.CONNECTIONS:
            point_a = self.last_pose[start]
            point_b = self.last_pose[end]

            if point_a.visibility < 0.5 or point_b.visibility < 0.5:
                continue

            x1, y1 = int(point_a.x * width), int(point_a.y * height)
            x2, y2 = int(point_b.x * width), int(point_b.y * height)

            cv2.line(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)

        # Desenha os pontos relevantes.
        for index in [0, 7, 8, 11, 12, 23, 24]:
            point = self.last_pose[index]

            if point.visibility < 0.5:
                continue

            x = int(point.x * width)
            y = int(point.y * height)

            cv2.circle(frame, (x, y), 5, (0, 0, 255), -1)

        return frame

    def close(self):
        self.detector.close()