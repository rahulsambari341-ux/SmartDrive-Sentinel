import cv2

from modules.road_monitor import RoadMonitor
from modules.collision import CollisionDetector


# =====================================
# INITIALIZE
# =====================================

print("[INFO] Starting SmartDrive Road Safety Test...")

road_monitor = RoadMonitor()

collision_detector = CollisionDetector()


# =====================================
# CAMERA
# =====================================

cap = cv2.VideoCapture(0)

if not cap.isOpened():

    print("[ERROR] Camera could not be opened.")

    exit()


print("[INFO] YOLOv8 Enabled")
print("[INFO] Collision Risk Engine Enabled")
print("[INFO] Press Q to quit")


# =====================================
# MAIN LOOP
# =====================================

while True:

    ret, frame = cap.read()

    if not ret:
        break


    frame = cv2.flip(
        frame,
        1
    )


    frame_height, frame_width = (
        frame.shape[:2]
    )


    # =================================
    # YOLO OBJECT DETECTION
    # =================================

    detections = road_monitor.detect(
        frame
    )


    # =================================
    # COLLISION ANALYSIS
    # =================================

    collision_data = (
        collision_detector.analyze(
            detections,
            frame_width,
            frame_height
        )
    )


    objects = collision_data[
        "objects"
    ]

    overall_risk = collision_data[
        "overall_risk"
    ]

    risk_score = collision_data[
        "risk_score"
    ]


    # =================================
    # DRAW DRIVING PATH
    # =================================

    center_left = int(
        frame_width * 0.30
    )

    center_right = int(
        frame_width * 0.70
    )


    cv2.line(
        frame,
        (center_left, 0),
        (center_left, frame_height),
        (255, 255, 0),
        1
    )


    cv2.line(
        frame,
        (center_right, 0),
        (center_right, frame_height),
        (255, 255, 0),
        1
    )


    # =================================
    # DRAW DETECTED OBJECTS
    # =================================

    for obj in objects:

        x1, y1, x2, y2 = obj[
            "bbox"
        ]

        label = obj["label"]

        confidence = obj[
            "confidence"
        ]

        proximity = obj[
            "proximity"
        ]

        risk = obj["risk"]


        # -----------------------------
        # COLOR BASED ON RISK
        # -----------------------------

        if risk == "SAFE":

            color = (
                0,
                255,
                0
            )

        elif risk == "WARNING":

            color = (
                0,
                255,
                255
            )

        else:

            color = (
                0,
                0,
                255
            )


        # -----------------------------
        # BOUNDING BOX
        # -----------------------------

        cv2.rectangle(
            frame,
            (x1, y1),
            (x2, y2),
            color,
            2
        )


        # -----------------------------
        # OBJECT NAME
        # -----------------------------

        text = (
            f"{label} "
            f"{confidence * 100:.0f}%"
        )


        cv2.putText(
            frame,
            text,
            (
                x1,
                max(y1 - 35, 20)
            ),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            color,
            2
        )


        # -----------------------------
        # PROXIMITY
        # -----------------------------

        cv2.putText(
            frame,
            f"{proximity} | {risk}",
            (
                x1,
                max(y1 - 12, 40)
            ),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            color,
            2
        )


    # =================================
    # OVERALL RISK COLOR
    # =================================

    if overall_risk == "SAFE":

        risk_color = (
            0,
            255,
            0
        )

    elif overall_risk == "WARNING":

        risk_color = (
            0,
            255,
            255
        )

    else:

        risk_color = (
            0,
            0,
            255
        )


    # =================================
    # DISPLAY OBJECT COUNT
    # =================================

    cv2.putText(
        frame,
        f"Road Objects: {len(objects)}",
        (30, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.65,
        (255, 255, 255),
        2
    )


    # =================================
    # DISPLAY RISK
    # =================================

    cv2.putText(
        frame,
        f"Collision Risk: {overall_risk}",
        (30, 75),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        risk_color,
        2
    )


    # =================================
    # DISPLAY RISK SCORE
    # =================================

    cv2.putText(
        frame,
        f"Proximity Score: {risk_score}/100",
        (30, 110),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        risk_color,
        2
    )


    # =================================
    # DANGER ALERT
    # =================================

    if overall_risk == "DANGER":

        cv2.putText(
            frame,
            "COLLISION WARNING!",
            (
                int(frame_width * 0.25),
                int(frame_height * 0.90)
            ),
            cv2.FONT_HERSHEY_SIMPLEX,
            1.0,
            (0, 0, 255),
            3
        )


    # =================================
    # WINDOW
    # =================================

    cv2.imshow(
        "SmartDrive Sentinel - Collision Prevention",
        frame
    )


    # Q = EXIT

    if (
        cv2.waitKey(1)
        & 0xFF
        == ord("q")
    ):

        break


# =====================================
# CLEANUP
# =====================================

cap.release()

cv2.destroyAllWindows()

print(
    "[INFO] Road Safety Test Stopped"
)