import csv
import os
import time
from datetime import datetime


class EventLogger:

    def __init__(
        self,
        log_file="logs/events.csv"
    ):

        self.log_file = log_file

        # =====================================
        # EVENT COOLDOWNS
        # =====================================

        # Same event every frame CSV lo
        # save kakunda cooldown use chestham.

        self.cooldowns = {
            "DROWSINESS": 5.0,
            "YAWNING": 8.0,
            "DISTRACTION": 8.0,
            "FATIGUE_WARNING": 8.0,
            "FATIGUE_CRITICAL": 5.0,
            "COLLISION_WARNING": 5.0,
            "COLLISION_DANGER": 3.0
        }

        self.last_event_times = {}

        # Create logs folder automatically
        folder = os.path.dirname(
            self.log_file
        )

        if folder:
            os.makedirs(
                folder,
                exist_ok=True
            )

        # Create CSV if it does not exist
        self._create_log_file()

        print(
            f"[INFO] Event Logger Ready: "
            f"{self.log_file}"
        )


    # =========================================
    # CREATE CSV FILE
    # =========================================

    def _create_log_file(self):

        if os.path.exists(
            self.log_file
        ):
            return

        with open(
            self.log_file,
            mode="w",
            newline="",
            encoding="utf-8"
        ) as file:

            writer = csv.writer(file)

            writer.writerow([
                "timestamp",
                "event",
                "status",
                "score",
                "details"
            ])


    # =========================================
    # CHECK COOLDOWN
    # =========================================

    def _can_log(
        self,
        event_type
    ):

        current_time = time.time()

        last_time = self.last_event_times.get(
            event_type,
            0
        )

        cooldown = self.cooldowns.get(
            event_type,
            5.0
        )

        if (
            current_time - last_time
            >= cooldown
        ):

            self.last_event_times[
                event_type
            ] = current_time

            return True

        return False


    # =========================================
    # WRITE EVENT
    # =========================================

    def log(
        self,
        event_type,
        status,
        score=0,
        details=""
    ):

        if not self._can_log(
            event_type
        ):
            return False

        timestamp = datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )

        with open(
            self.log_file,
            mode="a",
            newline="",
            encoding="utf-8"
        ) as file:

            writer = csv.writer(file)

            writer.writerow([
                timestamp,
                event_type,
                status,
                score,
                details
            ])

        print(
            f"[EVENT] {timestamp} | "
            f"{event_type} | "
            f"{status} | "
            f"Score: {score}"
        )

        return True


    # =========================================
    # DRIVER EVENT PROCESSOR
    # =========================================

    def process_driver_events(
        self,
        hybrid_drowsy,
        closed_duration,
        yawning,
        distracted,
        distraction_duration,
        fatigue_score,
        status
    ):

        # -------------------------------------
        # DROWSINESS
        # -------------------------------------

        if hybrid_drowsy:

            self.log(
                event_type="DROWSINESS",
                status=status,
                score=fatigue_score,
                details=(
                    f"Eyes closed for "
                    f"{closed_duration:.1f} seconds"
                )
            )


        # -------------------------------------
        # YAWNING
        # -------------------------------------

        if yawning:

            self.log(
                event_type="YAWNING",
                status=status,
                score=fatigue_score,
                details="Driver yawn detected"
            )


        # -------------------------------------
        # DISTRACTION
        # -------------------------------------

        if (
            distracted
            and distraction_duration >= 2.0
        ):

            self.log(
                event_type="DISTRACTION",
                status=status,
                score=fatigue_score,
                details=(
                    f"Driver distracted for "
                    f"{distraction_duration:.1f} seconds"
                )
            )


        # -------------------------------------
        # FATIGUE WARNING
        # -------------------------------------

        if status == "WARNING":

            self.log(
                event_type="FATIGUE_WARNING",
                status="WARNING",
                score=fatigue_score,
                details=(
                    "Smart fatigue engine "
                    "detected warning condition"
                )
            )


        # -------------------------------------
        # FATIGUE CRITICAL
        # -------------------------------------

        elif status == "CRITICAL":

            self.log(
                event_type="FATIGUE_CRITICAL",
                status="CRITICAL",
                score=fatigue_score,
                details=(
                    "Smart fatigue engine "
                    "detected critical condition"
                )
            )


    # =========================================
    # COLLISION EVENT PROCESSOR
    # =========================================

    def process_collision_event(
        self,
        overall_risk,
        risk_score,
        object_count=0
    ):

        if overall_risk == "WARNING":

            self.log(
                event_type="COLLISION_WARNING",
                status="WARNING",
                score=risk_score,
                details=(
                    f"{object_count} road objects "
                    f"detected"
                )
            )


        elif overall_risk == "DANGER":

            self.log(
                event_type="COLLISION_DANGER",
                status="DANGER",
                score=risk_score,
                details=(
                    f"High collision risk with "
                    f"{object_count} detected objects"
                )
            )