import mediapipe as mp

class PoseDetector:
    def __init__(self, model_path):
        BaseOptions = mp.tasks.BaseOptions
        PoseLandmarker = mp.tasks.vision.PoseLandmarker
        PoseLandmarkerOptions = mp.tasks.vision.PoseLandmarkerOptions
        VisionRunningMode = mp.tasks.vision.RunningMode

        options = PoseLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=model_path),
            running_mode=VisionRunningMode.VIDEO,
            num_poses=1
        )

        self.detector = PoseLandmarker.create_from_options(options)

    def detect(self, frame, timestamp_ms):
        import cv2

        mp_image = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        )

        result = self.detector.detect_for_video(
            mp_image,
            timestamp_ms
        )

        if not result.pose_landmarks:
            return None

        landmarks = result.pose_landmarks[0]

        return {
            "nose": landmarks[0],
            "left_shoulder": landmarks[11],
            "right_shoulder": landmarks[12],
            "left_hip": landmarks[23],
            "right_hip": landmarks[24]
        }

    def close(self):
        self.detector.close()