import time


class FatigueDetector:

    def __init__(self):

        # =====================================
        # CONFIGURATION
        # =====================================

        # Mouth Aspect Ratio threshold
        self.MAR_THRESHOLD = 0.35

        # Yawn must continue for this duration
        self.YAWN_TIME = 1.0

        # Hybrid closed-eye duration levels
        self.EYE_WARNING_TIME = 1.5
        self.EYE_CRITICAL_TIME = 3.0

        # Distraction duration levels
        self.DISTRACTION_WARNING_TIME = 2.0
        self.DISTRACTION_CRITICAL_TIME = 4.0

        # Yawn timer
        self.yawn_start_time = None


    # =========================================
    # UPDATE FATIGUE STATE
    # =========================================

    def update(
        self,
        ear,
        mar,
        hybrid_state="OPEN",
        closed_duration=0.0,
        distracted=False,
        distraction_duration=0.0
    ):

        current_time = time.time()


        # =====================================
        # 1. YAWNING DETECTION
        # =====================================

        yawning = False
        yawn_duration = 0.0

        if mar > self.MAR_THRESHOLD:

            if self.yawn_start_time is None:

                self.yawn_start_time = current_time

            yawn_duration = (
                current_time
                - self.yawn_start_time
            )

            if yawn_duration >= self.YAWN_TIME:

                yawning = True

        else:

            self.yawn_start_time = None


        # =====================================
        # 2. HYBRID EYE STATE
        # =====================================

        eyes_closed = (
            hybrid_state == "CLOSED"
        )


        # =====================================
        # 3. FATIGUE SCORE
        # =====================================

        fatigue_score = 0


        # -------------------------------------
        # A. EYE CLOSURE SCORE
        # Maximum contribution = 50
        # -------------------------------------

        eye_score = 0

        if hybrid_state == "CLOSED":

            if closed_duration >= self.EYE_CRITICAL_TIME:

                eye_score = 50

            elif closed_duration >= self.EYE_WARNING_TIME:

                eye_score = 35

            elif closed_duration >= 0.5:

                eye_score = 15


        fatigue_score += eye_score


        # -------------------------------------
        # B. YAWNING SCORE
        # Maximum contribution = 25
        # -------------------------------------

        yawn_score = 0

        if yawning:

            yawn_score = 25

        elif mar > self.MAR_THRESHOLD:

            # Mouth currently open but has not
            # crossed the yawn-duration threshold
            yawn_score = 10


        fatigue_score += yawn_score


        # -------------------------------------
        # C. DISTRACTION SCORE
        # Maximum contribution = 25
        # -------------------------------------

        distraction_score = 0

        if distracted:

            if (
                distraction_duration
                >= self.DISTRACTION_CRITICAL_TIME
            ):

                distraction_score = 25

            elif (
                distraction_duration
                >= self.DISTRACTION_WARNING_TIME
            ):

                distraction_score = 15

            else:

                distraction_score = 5


        fatigue_score += distraction_score


        # =====================================
        # LIMIT SCORE TO 0–100
        # =====================================

        fatigue_score = min(
            int(fatigue_score),
            100
        )


        # =====================================
        # 4. SMART STATUS DECISION
        # =====================================

        # Immediate critical condition:
        # eyes continuously closed >= 3 sec

        if (
            hybrid_state == "CLOSED"
            and closed_duration
            >= self.EYE_CRITICAL_TIME
        ):

            status = "CRITICAL"


        # Combined high-risk score

        elif fatigue_score >= 70:

            status = "CRITICAL"


        # Medium-risk condition

        elif fatigue_score >= 40:

            status = "WARNING"


        # Safe condition

        else:

            status = "NORMAL"


        # =====================================
        # 5. RETURN COMPLETE DATA
        # =====================================

        return {

            # Basic states
            "eyes_closed": eyes_closed,
            "yawning": yawning,
            "distracted": distracted,

            # Durations
            "closed_duration": closed_duration,
            "yawn_duration": yawn_duration,
            "distraction_duration": distraction_duration,

            # Individual scores
            "eye_score": eye_score,
            "yawn_score": yawn_score,
            "distraction_score": distraction_score,

            # Final score
            "fatigue_score": fatigue_score,

            # Final decision
            "status": status
        }