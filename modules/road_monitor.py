from ultralytics import YOLO
import cv2


class RoadMonitor:

    def __init__(self):

        print("[INFO] Loading YOLOv8 Road Monitoring Model...")

        # Lightweight YOLOv8 model
        self.model = YOLO("yolov8n.pt")

        # Minimum confidence threshold
        self.confidence_threshold = 0.40

        # Objects useful for road monitoring
        self.road_classes = {
            "bicycle",
            "car",
            "motorcycle",
            "bus",
            "truck"
            "auto_rickshaw",
            "bike", 
        }

        print("[INFO] YOLOv8 Road Monitor Ready")


    # ========================================================
    # OBJECT DETECTION
    # ========================================================

    def detect(self, frame):

        detections = []

        # Run YOLO detection
        results = self.model(
            frame,
            verbose=False
        )

        # Process YOLO results
        for result in results:

            if result.boxes is None:
                continue

            for box in result.boxes:

                # =================================================
                # CONFIDENCE
                # =================================================

                confidence = float(
                    box.conf[0]
                )

                if confidence < self.confidence_threshold:
                    continue


                # =================================================
                # OBJECT CLASS
                # =================================================

                class_id = int(
                    box.cls[0]
                )

                class_name = self.model.names[
                    class_id
                ]


                # Only keep road-related objects
                if class_name not in self.road_classes:
                    continue


                # =================================================
                # BOUNDING BOX
                # =================================================

                x1, y1, x2, y2 = map(
                    int,
                    box.xyxy[0].tolist()
                )


                # =================================================
                # BOX SIZE
                # =================================================

                box_width = max(
                    x2 - x1,
                    0
                )

                box_height = max(
                    y2 - y1,
                    0
                )


                # =================================================
                # CENTER POINT
                # =================================================

                center_x = int(
                    (x1 + x2) / 2
                )

                center_y = int(
                    (y1 + y2) / 2
                )


                # =================================================
                # DETECTION INFORMATION
                # =================================================
                #
                # IMPORTANT:
                #
                # "class" is used by RoadMonitor
                #
                # "label" is used by CollisionDetector
                #
                # Both contain the same object name.
                #
                # =================================================

                detection = {

                    "class": class_name,

                    "label": class_name,

                    "confidence": confidence,

                    "bbox": (
                        x1,
                        y1,
                        x2,
                        y2
                    ),

                    "width": box_width,

                    "height": box_height,

                    "center": (
                        center_x,
                        center_y
                    )
                }


                # Add detection to list
                detections.append(
                    detection
                )


        return detections


    # ========================================================
    # DRAW DETECTIONS
    # ========================================================

    def draw_detections(
        self,
        frame,
        detections
    ):

        for detection in detections:

            # =================================================
            # GET DETECTION DATA
            # =================================================

            x1, y1, x2, y2 = detection[
                "bbox"
            ]

            center_x, center_y = detection[
                "center"
            ]

            class_name = detection[
                "class"
            ]

            confidence = detection[
                "confidence"
            ]


            # =================================================
            # BOUNDING BOX
            # =================================================

            cv2.rectangle(
                frame,
                (x1, y1),
                (x2, y2),
                (0, 255, 0),
                2
            )


            # =================================================
            # OBJECT CENTER
            # =================================================

            cv2.circle(
                frame,
                (center_x, center_y),
                4,
                (0, 255, 255),
                -1
            )


            # =================================================
            # OBJECT LABEL
            # =================================================

            label_text = (
                f"{class_name.upper()} "
                f"{confidence * 100:.1f}%"
            )


            cv2.putText(
                frame,
                label_text,
                (
                    x1,
                    max(
                        y1 - 10,
                        20
                    )
                ),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                (0, 255, 0),
                2
            )


        return frame