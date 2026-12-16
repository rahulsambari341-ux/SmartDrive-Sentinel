import cv2
import time

from modules.face_monitor import FaceMonitor
from modules.fatigue import FatigueDetector
from modules.alerts import AlertSystem
from modules.head_pose import HeadPoseDetector
from modules.eye_cnn import EyeCNN
from modules.hybrid_detector import HybridDetector
from modules.event_logger import EventLogger

# ROAD MONITORING
from modules.road_monitor import RoadMonitor
from modules.collision import CollisionDetector

# FINAL DRIVER + ROAD DECISION
from modules.decision_engine import SmartDecisionEngine


# ============================================================
# SMARTDRIVE SENTINEL
#
# DRIVER MONITORING
# +
# ROAD MONITORING
# +
# COLLISION PREVENTION
# +
# SMART DECISION ENGINE
# ============================================================


# ============================================================
# INITIALIZE MODULES
# ============================================================

print("[INFO] Initializing SmartDrive Sentinel...")


# ------------------------------------------------------------
# DRIVER MONITORING MODULES
# ------------------------------------------------------------

face_monitor = FaceMonitor()

fatigue_detector = FatigueDetector()

alert_system = AlertSystem()

head_pose_detector = HeadPoseDetector()

event_logger = EventLogger()


# ------------------------------------------------------------
# CNN EYE MODEL
# ------------------------------------------------------------

eye_cnn = EyeCNN()


# ------------------------------------------------------------
# HYBRID EAR + CNN
# ------------------------------------------------------------

hybrid_detector = HybridDetector(
    ear_threshold=0.23,
    closed_time_threshold=1.5
)


# ------------------------------------------------------------
# ROAD MONITORING
# ------------------------------------------------------------

road_monitor = RoadMonitor()

collision_detector = CollisionDetector()


# ------------------------------------------------------------
# FINAL SMART DECISION ENGINE
# ------------------------------------------------------------

decision_engine = SmartDecisionEngine()


# ============================================================
# CAMERA
# ============================================================

cap = cv2.VideoCapture(0)


if not cap.isOpened():

    print("[ERROR] Camera could not be opened.")

    exit()


print("[INFO] SmartDrive Sentinel Started")

print("[INFO] MediaPipe Face Monitoring Enabled")

print("[INFO] CNN Eye Detection Enabled")

print("[INFO] Hybrid EAR + CNN Detection Enabled")

print("[INFO] Head Pose Monitoring Enabled")

print("[INFO] Smart Fatigue Engine Enabled")

print("[INFO] YOLOv8 Road Monitoring Enabled")

print("[INFO] Collision Risk Engine Enabled")

print("[INFO] Smart Decision Engine Enabled")

print("[INFO] Alert System Enabled")

print("[INFO] Event Logging Enabled")

print("[INFO] Press Q to quit")


# ============================================================
# FPS VARIABLES
# ============================================================

start_time = time.time()

frame_count = 0


# ============================================================
# DEFAULT DRIVER VALUES
#
# These values are useful if no face is detected.
# ============================================================

fatigue_score = 0

driver_status = "NORMAL"

hybrid_drowsy = False

closed_duration = 0.0

yawning = False

distraction_duration = 0.0

distracted = False


# ============================================================
# MAIN LOOP
# ============================================================

while True:

    ret, frame = cap.read()


    if not ret:

        print("[ERROR] Unable to read camera frame.")

        break


    # Mirror webcam
    frame = cv2.flip(
        frame,
        1
    )


    frame_height, frame_width = (
        frame.shape[:2]
    )


    # ========================================================
    # 1. DRIVER FACE MONITORING
    # ========================================================

    face_data = face_monitor.process(
        frame
    )


    # ========================================================
    # DRIVER DETECTED
    # ========================================================

    if face_data["face_detected"]:


        # ----------------------------------------------------
        # FACE VALUES
        # ----------------------------------------------------

        ear = face_data["ear"]

        mar = face_data["mar"]

        landmarks = face_data[
            "landmarks"
        ]

        left_eye_crop = face_data[
            "left_eye_crop"
        ]

        right_eye_crop = face_data[
            "right_eye_crop"
        ]


        # ====================================================
        # 2. CNN EYE STATE DETECTION
        # ====================================================

        left_state, left_confidence = (
            eye_cnn.predict(
                left_eye_crop
            )
        )


        right_state, right_confidence = (
            eye_cnn.predict(
                right_eye_crop
            )
        )


        # ====================================================
        # 3. COMBINE LEFT + RIGHT CNN
        # ====================================================

        if (
            left_state == "CLOSED"
            and
            right_state == "CLOSED"
        ):

            cnn_state = "CLOSED"


        elif (
            left_state == "OPEN"
            and
            right_state == "OPEN"
        ):

            cnn_state = "OPEN"


        else:

            cnn_state = "UNCERTAIN"


        # ====================================================
        # CNN CONFIDENCE
        # ====================================================

        cnn_confidence = (
            left_confidence
            +
            right_confidence
        ) / 2.0


        # ====================================================
        # 4. HYBRID EAR + CNN DETECTION
        # ====================================================

        hybrid = hybrid_detector.update(
            ear,
            cnn_state,
            cnn_confidence
        )


        ear_state = hybrid[
            "ear_state"
        ]

        hybrid_state = hybrid[
            "hybrid_state"
        ]

        closed_duration = hybrid[
            "closed_duration"
        ]

        hybrid_drowsy = hybrid[
            "drowsy"
        ]


        # ====================================================
        # 5. HEAD POSE + DISTRACTION
        # ====================================================

        head_data = (
            head_pose_detector.estimate_pose(
                landmarks,
                frame_width,
                frame_height
            )
        )


        head_direction = head_data[
            "direction"
        ]

        distracted = head_data[
            "distracted"
        ]

        distraction_duration = (
            head_data["duration"]
        )


        # ====================================================
        # 6. SMART FATIGUE ENGINE
        # ====================================================

        fatigue = fatigue_detector.update(

            ear=ear,

            mar=mar,

            hybrid_state=hybrid_state,

            closed_duration=closed_duration,

            distracted=distracted,

            distraction_duration=distraction_duration
        )


        # ====================================================
        # FATIGUE RESULTS
        # ====================================================

        fatigue_score = fatigue[
            "fatigue_score"
        ]

        driver_status = fatigue[
            "status"
        ]

        yawning = fatigue[
            "yawning"
        ]

        yawn_duration = fatigue[
            "yawn_duration"
        ]

        eye_score = fatigue[
            "eye_score"
        ]

        yawn_score = fatigue[
            "yawn_score"
        ]

        distraction_score = fatigue[
            "distraction_score"
        ]


        # ====================================================
        # 7. DRIVER EVENT LOGGING
        # ====================================================

        event_logger.process_driver_events(

            hybrid_drowsy=hybrid_drowsy,

            closed_duration=closed_duration,

            yawning=yawning,

            distracted=distracted,

            distraction_duration=distraction_duration,

            fatigue_score=fatigue_score,

            status=driver_status
        )


        # ====================================================
        # DRIVER STATUS COLOR
        # ====================================================

        if driver_status == "NORMAL":

            driver_color = (
                0,
                255,
                0
            )


        elif driver_status == "WARNING":

            driver_color = (
                0,
                255,
                255
            )


        else:

            driver_color = (
                0,
                0,
                255
            )


        # ====================================================
        # DRIVER DISPLAY
        # ====================================================

        cv2.putText(
            frame,
            f"EAR: {ear:.2f}",
            (20, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.50,
            (255, 255, 0),
            1
        )


        cv2.putText(
            frame,
            f"MAR: {mar:.2f}",
            (20, 55),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.50,
            (255, 255, 0),
            1
        )


        cv2.putText(
            frame,
            f"Driver Fatigue: {fatigue_score}%",
            (20, 80),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.50,
            driver_color,
            1
        )


        cv2.putText(
            frame,
            f"Driver Status: {driver_status}",
            (20, 105),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            driver_color,
            2
        )


        # ====================================================
        # EAR STATE
        # ====================================================

        if ear_state == "CLOSED":

            ear_color = (
                0,
                0,
                255
            )

        else:

            ear_color = (
                0,
                255,
                0
            )


        cv2.putText(
            frame,
            f"EAR Eyes: {ear_state}",
            (20, 130),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.45,
            ear_color,
            1
        )


        # ====================================================
        # CNN STATE
        # ====================================================

        if cnn_state == "OPEN":

            cnn_color = (
                0,
                255,
                0
            )


        elif cnn_state == "CLOSED":

            cnn_color = (
                0,
                0,
                255
            )


        else:

            cnn_color = (
                0,
                255,
                255
            )


        cv2.putText(
            frame,
            f"CNN: {cnn_state} "
            f"{cnn_confidence * 100:.1f}%",
            (20, 155),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.45,
            cnn_color,
            1
        )


        # ====================================================
        # HYBRID STATE
        # ====================================================

        if hybrid_state == "OPEN":

            hybrid_color = (
                0,
                255,
                0
            )


        elif hybrid_state == "CLOSED":

            hybrid_color = (
                0,
                0,
                255
            )


        else:

            hybrid_color = (
                0,
                255,
                255
            )


        cv2.putText(
            frame,
            f"Hybrid: {hybrid_state}",
            (20, 180),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.45,
            hybrid_color,
            1
        )


        cv2.putText(
            frame,
            f"Closed: {closed_duration:.1f}s",
            (20, 205),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.45,
            (255, 255, 255),
            1
        )


        # ====================================================
        # YAWNING
        # ====================================================

        yawn_text = (
            "YES"
            if yawning
            else "NO"
        )


        cv2.putText(
            frame,
            f"Yawning: {yawn_text}",
            (20, 230),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.45,
            (
                (0, 0, 255)
                if yawning
                else (0, 255, 0)
            ),
            1
        )


        # ====================================================
        # HEAD DIRECTION
        # ====================================================

        cv2.putText(
            frame,
            f"Head: {head_direction}",
            (20, 255),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.45,
            (255, 255, 255),
            1
        )


        # ====================================================
        # DISTRACTION
        # ====================================================

        distraction_text = (
            "YES"
            if distracted
            else "NO"
        )


        cv2.putText(
            frame,
            f"Distracted: {distraction_text}",
            (20, 280),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.45,
            (
                (0, 0, 255)
                if distracted
                else (0, 255, 0)
            ),
            1
        )


        cv2.putText(
            frame,
            f"Distraction: "
            f"{distraction_duration:.1f}s",
            (20, 305),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.45,
            (255, 255, 255),
            1
        )


        # ====================================================
        # FATIGUE SCORE BREAKDOWN
        # ====================================================

        cv2.putText(
            frame,
            f"Eye Score: {eye_score}/50",
            (20, 330),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.42,
            (255, 255, 255),
            1
        )


        cv2.putText(
            frame,
            f"Yawn Score: {yawn_score}/25",
            (20, 352),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.42,
            (255, 255, 255),
            1
        )


        cv2.putText(
            frame,
            f"Distraction Score: "
            f"{distraction_score}/25",
            (20, 374),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.42,
            (255, 255, 255),
            1
        )


        # ====================================================
        # DRIVER ALERT
        # ====================================================

        if hybrid_drowsy:

            cv2.putText(
                frame,
                "DROWSINESS DETECTED!",
                (
                    int(frame_width * 0.30),
                    int(frame_height * 0.80)
                ),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.75,
                (0, 0, 255),
                2
            )


        # ====================================================
        # EYE CROP PREVIEW
        # ====================================================

        if (
            left_eye_crop is not None
            and
            left_eye_crop.size > 0
        ):

            left_preview = cv2.resize(
                left_eye_crop,
                (160, 80)
            )

            cv2.imshow(
                "CNN Input - Left Eye",
                left_preview
            )


        if (
            right_eye_crop is not None
            and
            right_eye_crop.size > 0
        ):

            right_preview = cv2.resize(
                right_eye_crop,
                (160, 80)
            )

            cv2.imshow(
                "CNN Input - Right Eye",
                right_preview
            )


    # ========================================================
    # NO DRIVER DETECTED
    # ========================================================

    else:

        fatigue_score = 0

        driver_status = "NORMAL"

        hybrid_drowsy = False

        closed_duration = 0.0

        yawning = False

        distracted = False

        distraction_duration = 0.0


        cv2.putText(
            frame,
            "NO DRIVER DETECTED",
            (20, 50),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 0, 255),
            2
        )


    # ========================================================
    # 8. ROAD MONITORING - YOLOv8
    # ========================================================

    detections = road_monitor.detect(
        frame
    )


    # ========================================================
    # 9. COLLISION ANALYSIS
    # ========================================================

    collision_data = (
        collision_detector.analyze(
            detections,
            frame_width,
            frame_height
        )
    )


    road_objects = collision_data[
        "objects"
    ]

    collision_risk = collision_data[
        "overall_risk"
    ]

    collision_score = collision_data[
        "risk_score"
    ]


    # ========================================================
    # 10. FINAL SMART DECISION ENGINE
    # ========================================================

    final_decision = (
        decision_engine.evaluate(

            fatigue_status=driver_status,

            fatigue_score=fatigue_score,

            collision_risk=collision_risk,

            collision_score=collision_score
        )
    )


    final_status = final_decision[
        "final_status"
    ]

    final_score = final_decision[
        "final_score"
    ]

    final_reason = final_decision[
        "reason"
    ]


# ========================================================
# 11. FINAL ALERT SYSTEM
# ========================================================

    alert_system.trigger(
        final_status,
        closed_duration=closed_duration,
        hybrid_drowsy=hybrid_drowsy
    )


    # ========================================================
    # ROAD DRIVING PATH
    # ========================================================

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


    # ========================================================
    # 12. DRAW ROAD OBJECTS
    # ========================================================

    for obj in road_objects:

        x1, y1, x2, y2 = obj[
            "bbox"
        ]

        label = obj[
            "label"
        ]

        confidence = obj[
            "confidence"
        ]

        proximity = obj[
            "proximity"
        ]

        object_risk = obj[
            "risk"
        ]


        # ----------------------------------------------------
        # OBJECT RISK COLOR
        # ----------------------------------------------------

        if object_risk == "SAFE":

            object_color = (
                0,
                255,
                0
            )


        elif object_risk == "WARNING":

            object_color = (
                0,
                255,
                255
            )


        else:

            object_color = (
                0,
                0,
                255
            )


        # ----------------------------------------------------
        # BOUNDING BOX
        # ----------------------------------------------------

        cv2.rectangle(
            frame,
            (x1, y1),
            (x2, y2),
            object_color,
            2
        )


        # ----------------------------------------------------
        # OBJECT NAME
        # ----------------------------------------------------

        cv2.putText(
            frame,
            (
                f"{label} "
                f"{confidence * 100:.0f}%"
            ),
            (
                x1,
                max(
                    y1 - 30,
                    20
                )
            ),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.45,
            object_color,
            1
        )


        # ----------------------------------------------------
        # PROXIMITY + RISK
        # ----------------------------------------------------

        cv2.putText(
            frame,
            (
                f"{proximity} | "
                f"{object_risk}"
            ),
            (
                x1,
                max(
                    y1 - 10,
                    40
                )
            ),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.45,
            object_color,
            1
        )


    # ========================================================
    # ROAD RISK COLOR
    # ========================================================

    if collision_risk == "SAFE":

        road_color = (
            0,
            255,
            0
        )


    elif collision_risk == "WARNING":

        road_color = (
            0,
            255,
            255
        )


    else:

        road_color = (
            0,
            0,
            255
        )


    # ========================================================
    # FINAL STATUS COLOR
    # ========================================================

    if final_status == "NORMAL":

        final_color = (
            0,
            255,
            0
        )


    elif final_status == "WARNING":

        final_color = (
            0,
            255,
            255
        )


    else:

        final_color = (
            0,
            0,
            255
        )


    # ========================================================
    # RIGHT SIDE - ROAD INFORMATION
    # ========================================================

    right_x = max(
        frame_width - 300,
        330
    )


    cv2.putText(
        frame,
        "ROAD MONITORING",
        (right_x, 30),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.55,
        (255, 255, 0),
        2
    )


    cv2.putText(
        frame,
        f"Objects: {len(road_objects)}",
        (right_x, 60),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.50,
        (255, 255, 255),
        1
    )


    cv2.putText(
        frame,
        f"Collision: {collision_risk}",
        (right_x, 90),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.50,
        road_color,
        2
    )


    cv2.putText(
        frame,
        f"Road Score: {collision_score}/100",
        (right_x, 120),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.50,
        road_color,
        1
    )


    # ========================================================
    # FINAL SMART DECISION DISPLAY
    # ========================================================

    cv2.putText(
        frame,
        "SMART DECISION ENGINE",
        (right_x, 175),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.50,
        (255, 255, 0),
        2
    )


    cv2.putText(
        frame,
        f"Driver: {driver_status}",
        (right_x, 205),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.48,
        (255, 255, 255),
        1
    )


    cv2.putText(
        frame,
        f"Road: {collision_risk}",
        (right_x, 230),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.48,
        road_color,
        1
    )


    cv2.putText(
        frame,
        f"FINAL: {final_status}",
        (right_x, 265),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.65,
        final_color,
        2
    )


    cv2.putText(
        frame,
        f"Final Score: {final_score}/100",
        (right_x, 295),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.50,
        final_color,
        2
    )


    # ========================================================
    # FINAL REASON
    # ========================================================

    reason_text = final_reason

    if len(reason_text) > 34:

        reason_text = (
            reason_text[:34]
            + "..."
        )


    cv2.putText(
        frame,
        f"Reason: {reason_text}",
        (right_x, 325),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.38,
        final_color,
        1
    )


    # ========================================================
    # COLLISION WARNING
    # ========================================================

    if collision_risk == "DANGER":

        cv2.putText(
            frame,
            "COLLISION WARNING!",
            (
                int(frame_width * 0.30),
                int(frame_height * 0.88)
            ),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.85,
            (0, 0, 255),
            3
        )


    # ========================================================
    # FINAL CRITICAL WARNING
    # ========================================================

    if final_status == "CRITICAL":

        cv2.putText(
            frame,
            "CRITICAL RISK!",
            (
                int(frame_width * 0.38),
                int(frame_height * 0.95)
            ),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.85,
            (0, 0, 255),
            3
        )


    # ========================================================
    # EVENT LOGGER STATUS
    # ========================================================

    cv2.putText(
        frame,
        "EVENT LOGGER: ACTIVE",
        (
            right_x,
            355
        ),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.40,
        (0, 255, 0),
        1
    )


    # ========================================================
    # FPS
    # ========================================================

    frame_count += 1


    elapsed = (
        time.time()
        -
        start_time
    )


    fps = (
        frame_count / elapsed
        if elapsed > 0
        else 0
    )


    cv2.putText(
        frame,
        f"FPS: {fps:.1f}",
        (
            20,
            frame_height - 20
        ),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.50,
        (255, 255, 255),
        1
    )


    # ========================================================
    # MAIN WINDOW
    # ========================================================

    cv2.imshow(
        "SmartDrive Sentinel - Final Integrated System",
        frame
    )


    # ========================================================
    # Q = EXIT
    # ========================================================

    if (
        cv2.waitKey(1)
        & 0xFF
        == ord("q")
    ):

        break


# ============================================================
# CLEANUP
# ============================================================

cap.release()

cv2.destroyAllWindows()


print(
    "[INFO] SmartDrive Sentinel Stopped"
)