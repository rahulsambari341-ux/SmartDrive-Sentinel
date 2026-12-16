import time


class HybridDetector:

    def __init__(
        self,
        ear_threshold=0.23,
        closed_time_threshold=1.5
    ):

        self.ear_threshold = ear_threshold
        self.closed_time_threshold = closed_time_threshold

        self.closed_start_time = None


    def update(
        self,
        ear,
        cnn_state,
        cnn_confidence
    ):

        # =====================================
        # EAR DECISION
        # =====================================

        if ear < self.ear_threshold:
            ear_state = "CLOSED"
        else:
            ear_state = "OPEN"


        # =====================================
        # HYBRID DECISION
        # =====================================

        # EAR + CNN both say CLOSED
        if (
            ear_state == "CLOSED"
            and cnn_state == "CLOSED"
        ):

            hybrid_state = "CLOSED"


        # EAR + CNN both say OPEN
        elif (
            ear_state == "OPEN"
            and cnn_state == "OPEN"
        ):

            hybrid_state = "OPEN"


        # CNN highly confident CLOSED
        elif (
            cnn_state == "CLOSED"
            and cnn_confidence >= 0.90
        ):

            hybrid_state = "CLOSED"


        # CNN highly confident OPEN
        elif (
            cnn_state == "OPEN"
            and cnn_confidence >= 0.90
        ):

            hybrid_state = "OPEN"


        # Methods disagree
        else:

            hybrid_state = "UNCERTAIN"


        # =====================================
        # DROWSINESS EYE-CLOSURE DURATION
        # =====================================
        #
        # IMPORTANT:
        # The drowsiness timer follows the
        # proven EAR-based logic from the
        # previous working project.
        #
        # This prevents CNN uncertainty from
        # resetting the continuous eye-closure
        # timer.
        #
        # hybrid_state itself is NOT changed.
        # =====================================

        closed_duration = 0.0

        if ear_state == "CLOSED":

            if self.closed_start_time is None:

                self.closed_start_time = time.time()

            closed_duration = (
                time.time()
                - self.closed_start_time
            )

        else:

            self.closed_start_time = None


        # =====================================
        # DROWSINESS DECISION
        # =====================================
        #
        # Drowsiness timing is based on
        # continuous EAR eye closure.
        #
        # This matches the old working
        # drowsiness implementation.
        # =====================================

        drowsy = (
            ear_state == "CLOSED"
            and closed_duration
            >= self.closed_time_threshold
        )


        # =====================================
        # RETURN COMPLETE DATA
        # =====================================

        return {

            "ear_state": ear_state,

            "cnn_state": cnn_state,

            "hybrid_state": hybrid_state,

            "closed_duration": closed_duration,

            "drowsy": drowsy
        }