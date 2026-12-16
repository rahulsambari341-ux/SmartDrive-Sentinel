class SmartDecisionEngine:

    def __init__(self):

        print("[INFO] Smart Decision Engine Ready")


    # ========================================================
    # FINAL RISK DECISION
    # ========================================================

    def evaluate(
        self,
        fatigue_status,
        fatigue_score,
        collision_risk,
        collision_score
    ):

        # ----------------------------------------------------
        # Convert incoming values safely
        # ----------------------------------------------------

        fatigue_score = float(fatigue_score)
        collision_score = float(collision_score)


        # ----------------------------------------------------
        # DRIVER RISK LEVEL
        # ----------------------------------------------------

        if fatigue_status == "CRITICAL":

            driver_level = 2

        elif fatigue_status == "WARNING":

            driver_level = 1

        else:

            driver_level = 0


        # ----------------------------------------------------
        # ROAD / COLLISION RISK LEVEL
        # ----------------------------------------------------

        if collision_risk == "DANGER":

            road_level = 2

        elif collision_risk == "WARNING":

            road_level = 1

        else:

            road_level = 0


        # ====================================================
        # FINAL DECISION
        # ====================================================

        final_level = max(
            driver_level,
            road_level
        )


        if final_level == 2:

            final_status = "CRITICAL"

        elif final_level == 1:

            final_status = "WARNING"

        else:

            final_status = "NORMAL"


        # ====================================================
        # FINAL SCORE
        # ====================================================
        #
        # Driver monitoring = 60%
        # Road monitoring   = 40%
        #
        # Both scores remain in range 0 - 100.
        # ====================================================

        final_score = (
            (fatigue_score * 0.60)
            +
            (collision_score * 0.40)
        )


        final_score = round(
            min(
                max(final_score, 0),
                100
            ),
            1
        )


        # ====================================================
        # REASON FOR DECISION
        # ====================================================

        if (
            fatigue_status == "CRITICAL"
            and collision_risk == "DANGER"
        ):

            reason = (
                "Driver fatigue and collision risk detected"
            )


        elif fatigue_status == "CRITICAL":

            reason = (
                "Critical driver fatigue detected"
            )


        elif collision_risk == "DANGER":

            reason = (
                "High collision risk detected"
            )


        elif (
            fatigue_status == "WARNING"
            and collision_risk == "WARNING"
        ):

            reason = (
                "Driver fatigue and road risk warning"
            )


        elif fatigue_status == "WARNING":

            reason = (
                "Driver fatigue warning"
            )


        elif collision_risk == "WARNING":

            reason = (
                "Road collision warning"
            )


        else:

            reason = (
                "Driver and road conditions normal"
            )


        # ====================================================
        # RETURN FINAL DECISION
        # ====================================================

        return {

            "final_status": final_status,

            "final_score": final_score,

            "reason": reason,

            "driver_status": fatigue_status,

            "driver_score": fatigue_score,

            "collision_risk": collision_risk,

            "collision_score": collision_score
        }