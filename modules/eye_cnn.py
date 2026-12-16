import os
import cv2
import numpy as np

from keras.models import load_model


class EyeCNN:

    def __init__(self):

        # Get project root folder
        project_dir = os.path.dirname(
            os.path.dirname(
                os.path.abspath(__file__)
            )
        )

        # Trained CNN model path
        model_path = os.path.join(
            project_dir,
            "models",
            "eye_state_model.keras"
        )

        # Check model exists
        if not os.path.exists(model_path):
            raise FileNotFoundError(
                f"Eye CNN model not found: {model_path}"
            )

        print("[INFO] Loading CNN Eye Model...")

        # Load trained CNN
        self.model = load_model(model_path)

        print("[INFO] CNN Eye Model Loaded Successfully.")

        # CNN input size
        self.img_size = 64


    def predict(self, eye_image):

        # Invalid crop check
        if eye_image is None:
            return "UNKNOWN", 0.0

        if eye_image.size == 0:
            return "UNKNOWN", 0.0

        # OpenCV BGR -> RGB
        eye_rgb = cv2.cvtColor(
            eye_image,
            cv2.COLOR_BGR2RGB
        )

        # Resize to training size
        eye_rgb = cv2.resize(
            eye_rgb,
            (self.img_size, self.img_size)
        )

        # Convert to float array
        eye_array = np.array(
            eye_rgb,
            dtype=np.float32
        )

        # Add batch dimension
        eye_array = np.expand_dims(
            eye_array,
            axis=0
        )

        # Prediction
        prediction = float(
            self.model.predict(
                eye_array,
                verbose=0
            )[0][0]
        )

        # Dataset mapping:
        # close eyes = 0
        # open eyes  = 1

        if prediction >= 0.5:

            state = "OPEN"
            confidence = prediction

        else:

            state = "CLOSED"
            confidence = 1.0 - prediction

        return state, confidence