LANDMARKS = {
    "nose": 0,
    "left_ear": 7,
    "right_ear": 8,
    "left_shoulder": 11,
    "right_shoulder": 12,
    "left_hip": 23,
    "right_hip": 24,
}


def extract_landmarks(pose_landmarks):
    if not pose_landmarks:
        return None

    extracted = {}

    for name, index in LANDMARKS.items():
        point = pose_landmarks[index]

        extracted[name] = {
            "x": point.x,
            "y": point.y,
            "z": point.z,
            "visibility": point.visibility,
            "presence": point.presence,
        }

    return extracted


