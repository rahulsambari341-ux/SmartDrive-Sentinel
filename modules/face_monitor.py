import cv2
import mediapipe as mp
import numpy as np


class FaceMonitor:

    def __init__(self):

        # ==========================================
        # MEDIAPIPE FACE MESH
        # ==========================================

        self.mp_face_mesh = mp.solutions.face_mesh

        self.face_mesh = self.mp_face_mesh.FaceMesh(
            static_image_mode=False,
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )

        # ==========================================
        # EYE LANDMARKS
        # ==========================================

        self.LEFT_EYE = [
            33, 160, 158,
            133, 153, 144
        ]

        self.RIGHT_EYE = [
            362, 385, 387,
            263, 373, 380
        ]

        # ==========================================
        # MOUTH LANDMARKS
        # ==========================================

        self.MOUTH = [
            61,
            13,
            291,
            14
        ]


    # ==============================================
    # DISTANCE
    # ==============================================

    def distance(self, p1, p2):

        return np.linalg.norm(
            np.array(p1) - np.array(p2)
        )


    # ==============================================
    # EAR - EYE ASPECT RATIO
    # ==============================================

    def calculate_ear(self, eye):

        A = self.distance(
            eye[1],
            eye[5]
        )

        B = self.distance(
            eye[2],
            eye[4]
        )

        C = self.distance(
            eye[0],
            eye[3]
        )

        if C == 0:
            return 0.0

        ear = (A + B) / (2.0 * C)

        return ear


    # ==============================================
    # MAR - MOUTH ASPECT RATIO
    # ==============================================

    def calculate_mar(self, mouth):

        vertical = self.distance(
            mouth[1],
            mouth[3]
        )

        horizontal = self.distance(
            mouth[0],
            mouth[2]
        )

        if horizontal == 0:
            return 0.0

        mar = vertical / horizontal

        return mar


    # ==============================================
    # CONVERT MEDIAPIPE LANDMARKS TO PIXELS
    # ==============================================

    def get_points(
        self,
        landmarks,
        indices,
        width,
        height
    ):

        points = []

        for index in indices:

            landmark = landmarks.landmark[index]

            x = int(
                landmark.x * width
            )

            y = int(
                landmark.y * height
            )

            points.append(
                (x, y)
            )

        return points


    # ==============================================
    # DRAW LANDMARK POINTS
    # ==============================================

    def draw_points(
        self,
        frame,
        points
    ):

        for point in points:

            cv2.circle(
                frame,
                point,
                2,
                (0, 255, 0),
                -1
            )


    # ==============================================
    # CROP EYE REGION
    # ==============================================

    def crop_eye(
        self,
        frame,
        eye_points
    ):

        # Check points
        if eye_points is None:
            return None

        if len(eye_points) == 0:
            return None

        # Get all X coordinates
        xs = [
            point[0]
            for point in eye_points
        ]

        # Get all Y coordinates
        ys = [
            point[1]
            for point in eye_points
        ]

        # Padding around eye
        padding_x = 12
        padding_y = 8

        # Calculate bounding box
        x1 = max(
            min(xs) - padding_x,
            0
        )

        x2 = min(
            max(xs) + padding_x,
            frame.shape[1]
        )

        y1 = max(
            min(ys) - padding_y,
            0
        )

        y2 = min(
            max(ys) + padding_y,
            frame.shape[0]
        )

        # Invalid bounding box check
        if x2 <= x1 or y2 <= y1:
            return None

        # Crop eye
        eye_crop = frame[
            y1:y2,
            x1:x2
        ]

        # Empty crop check
        if eye_crop.size == 0:
            return None

        return eye_crop


    # ==============================================
    # PROCESS CAMERA FRAME
    # ==============================================

    def process(
        self,
        frame
    ):

        # Get frame size
        height, width, _ = frame.shape

        # OpenCV BGR -> RGB
        rgb = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB
        )

        # MediaPipe processing
        results = self.face_mesh.process(
            rgb
        )

        # ==========================================
        # DEFAULT OUTPUT
        # ==========================================

        data = {

            "face_detected": False,

            "ear": 0.0,

            "mar": 0.0,

            "landmarks": None,

            "left_eye_crop": None,

            "right_eye_crop": None
        }


        # ==========================================
        # NO FACE
        # ==========================================

        if not results.multi_face_landmarks:

            return data


        # ==========================================
        # GET FIRST FACE
        # ==========================================

        face = results.multi_face_landmarks[0]


        # ==========================================
        # LEFT EYE POINTS
        # ==========================================

        left_eye = self.get_points(
            face,
            self.LEFT_EYE,
            width,
            height
        )


        # ==========================================
        # RIGHT EYE POINTS
        # ==========================================

        right_eye = self.get_points(
            face,
            self.RIGHT_EYE,
            width,
            height
        )


        # ==========================================
        # MOUTH POINTS
        # ==========================================

        mouth = self.get_points(
            face,
            self.MOUTH,
            width,
            height
        )


        # ==========================================
        # CALCULATE EAR
        # ==========================================

        left_ear = self.calculate_ear(
            left_eye
        )

        right_ear = self.calculate_ear(
            right_eye
        )

        ear = (
            left_ear + right_ear
        ) / 2.0


        # ==========================================
        # CALCULATE MAR
        # ==========================================

        mar = self.calculate_mar(
            mouth
        )


        # ==========================================
        # CROP LEFT EYE
        # ==========================================

        left_eye_crop = self.crop_eye(
            frame,
            left_eye
        )


        # ==========================================
        # CROP RIGHT EYE
        # ==========================================

        right_eye_crop = self.crop_eye(
            frame,
            right_eye
        )


        # ==========================================
        # DRAW LANDMARKS
        # ==========================================

        self.draw_points(
            frame,
            left_eye
        )

        self.draw_points(
            frame,
            right_eye
        )

        self.draw_points(
            frame,
            mouth
        )


        # ==========================================
        # STORE RESULTS
        # ==========================================

        data["face_detected"] = True

        data["ear"] = ear

        data["mar"] = mar

        data["landmarks"] = face

        data["left_eye_crop"] = left_eye_crop

        data["right_eye_crop"] = right_eye_crop


        # ==========================================
        # RETURN RESULTS
        # ==========================================

        return data