import cv2
import numpy as np
import time


class HeadPoseDetector:

    def __init__(self):

        # =====================================================
        # DISTRACTION CONFIGURATION
        # =====================================================

        self.DISTRACTION_TIME = 3.0

        # Allowed movement from calibrated forward position
        self.YAW_THRESHOLD = 18.0
        self.PITCH_THRESHOLD = 15.0

        # =====================================================
        # CALIBRATION
        # =====================================================

        self.calibration_frames = 30
        self.calibration_count = 0

        self.pitch_values = []
        self.yaw_values = []

        self.neutral_pitch = None
        self.neutral_yaw = None

        # =====================================================
        # DISTRACTION TIMER
        # =====================================================

        self.distraction_start = None


    # =========================================================
    # ESTIMATE HEAD POSE
    # =========================================================

    def estimate_pose(
        self,
        face_landmarks,
        frame_width,
        frame_height
    ):

        # =====================================================
        # MEDIAPIPE LANDMARKS
        # =====================================================

        indices = [
            1,      # Nose
            152,    # Chin
            33,     # Left eye
            263,    # Right eye
            61,     # Left mouth
            291     # Right mouth
        ]

        image_points = []

        for idx in indices:

            lm = face_landmarks.landmark[idx]

            x = lm.x * frame_width
            y = lm.y * frame_height

            image_points.append(
                (x, y)
            )


        image_points = np.array(
            image_points,
            dtype=np.float64
        )


        # =====================================================
        # GENERIC 3D FACE MODEL
        # =====================================================

        model_points = np.array([

            (0.0, 0.0, 0.0),

            (0.0, -63.6, -12.5),

            (-43.3, 32.7, -26.0),

            (43.3, 32.7, -26.0),

            (-28.9, -28.9, -24.1),

            (28.9, -28.9, -24.1)

        ], dtype=np.float64)


        # =====================================================
        # CAMERA MATRIX
        # =====================================================

        focal_length = frame_width

        center = (
            frame_width / 2.0,
            frame_height / 2.0
        )

        camera_matrix = np.array([

            [
                focal_length,
                0,
                center[0]
            ],

            [
                0,
                focal_length,
                center[1]
            ],

            [
                0,
                0,
                1
            ]

        ], dtype=np.float64)


        dist_coeffs = np.zeros(
            (4, 1),
            dtype=np.float64
        )


        # =====================================================
        # SOLVE PNP
        # =====================================================

        success, rotation_vector, translation_vector = cv2.solvePnP(

            model_points,

            image_points,

            camera_matrix,

            dist_coeffs,

            flags=cv2.SOLVEPNP_ITERATIVE

        )


        if not success:

            return {

                "direction": "UNKNOWN",

                "pitch": 0.0,

                "yaw": 0.0,

                "distracted": False,

                "duration": 0.0

            }


        # =====================================================
        # ROTATION MATRIX
        # =====================================================

        rotation_matrix, _ = cv2.Rodrigues(
            rotation_vector
        )


        projection_matrix = np.hstack(
            (
                rotation_matrix,
                translation_vector
            )
        )


        # =====================================================
        # EULER ANGLES
        # =====================================================

        _, _, _, _, _, _, euler_angles = (
            cv2.decomposeProjectionMatrix(
                projection_matrix
            )
        )


        raw_pitch = float(
            euler_angles[0][0]
        )

        raw_yaw = float(
            euler_angles[1][0]
        )


        # =====================================================
        # FORWARD POSITION CALIBRATION
        # =====================================================

        if self.neutral_pitch is None:

            self.pitch_values.append(
                raw_pitch
            )

            self.yaw_values.append(
                raw_yaw
            )

            self.calibration_count += 1


            if (
                self.calibration_count
                >= self.calibration_frames
            ):

                self.neutral_pitch = float(
                    np.median(
                        self.pitch_values
                    )
                )

                self.neutral_yaw = float(
                    np.median(
                        self.yaw_values
                    )
                )


        # =====================================================
        # BEFORE CALIBRATION
        # =====================================================

        if (
            self.neutral_pitch is None
            or
            self.neutral_yaw is None
        ):

            return {

                "direction": "CALIBRATING",

                "pitch": 0.0,

                "yaw": 0.0,

                "distracted": False,

                "duration": 0.0

            }


        # =====================================================
        # RELATIVE HEAD MOVEMENT
        # =====================================================

        pitch = (
            raw_pitch
            - self.neutral_pitch
        )

        yaw = (
            raw_yaw
            - self.neutral_yaw
        )


        # =====================================================
        # HEAD DIRECTION
        # =====================================================

        if yaw < -self.YAW_THRESHOLD:

            direction = "LEFT"


        elif yaw > self.YAW_THRESHOLD:

            direction = "RIGHT"


        elif pitch > self.PITCH_THRESHOLD:

            direction = "DOWN"


        elif pitch < -self.PITCH_THRESHOLD:

            direction = "UP"


        else:

            direction = "FORWARD"


        # =====================================================
        # DISTRACTION TIMER
        # =====================================================

        current_time = time.time()


        if direction != "FORWARD":

            if self.distraction_start is None:

                self.distraction_start = (
                    current_time
                )


            duration = (
                current_time
                -
                self.distraction_start
            )


            distracted = (
                duration
                >= self.DISTRACTION_TIME
            )


        else:

            self.distraction_start = None

            duration = 0.0

            distracted = False


        # =====================================================
        # RETURN
        # =====================================================

        return {

            "direction": direction,

            "pitch": pitch,

            "yaw": yaw,

            "distracted": distracted,

            "duration": duration

        }