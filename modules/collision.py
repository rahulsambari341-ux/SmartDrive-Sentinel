class CollisionDetector:

    def __init__(self):

        # =====================================
        # COLLISION RISK CONFIGURATION
        # =====================================

        # Bounding-box area relative to
        # complete frame area.
        #
        # Larger object on screen usually
        # indicates that it is closer.

        self.WARNING_AREA_RATIO = 0.08
        self.DANGER_AREA_RATIO = 0.18

        # Horizontal center region.
        # Objects near the center of the
        # driving path receive more attention.

        self.CENTER_MIN = 0.30
        self.CENTER_MAX = 0.70


    # =========================================
    # ANALYZE SINGLE OBJECT
    # =========================================

    def analyze_object(
        self,
        detection,
        frame_width,
        frame_height
    ):

        x1, y1, x2, y2 = detection["bbox"]

        # -------------------------------------
        # Bounding box size
        # -------------------------------------

        box_width = max(
            x2 - x1,
            1
        )

        box_height = max(
            y2 - y1,
            1
        )

        box_area = (
            box_width
            * box_height
        )


        # -------------------------------------
        # Frame area
        # -------------------------------------

        frame_area = (
            frame_width
            * frame_height
        )

        if frame_area <= 0:

            area_ratio = 0.0

        else:

            area_ratio = (
                box_area
                / frame_area
            )


        # -------------------------------------
        # Object center
        # -------------------------------------

        center_x = (
            x1 + x2
        ) / 2.0

        center_y = (
            y1 + y2
        ) / 2.0


        # Normalize center position

        normalized_center_x = (
            center_x
            / frame_width
        )

        normalized_center_y = (
            center_y
            / frame_height
        )


        # -------------------------------------
        # Check driving-path region
        # -------------------------------------

        in_center_path = (
            self.CENTER_MIN
            <= normalized_center_x
            <= self.CENTER_MAX
        )


        # =====================================
        # PROXIMITY LEVEL
        # =====================================

        if (
            area_ratio
            >= self.DANGER_AREA_RATIO
        ):

            proximity = "VERY CLOSE"

        elif (
            area_ratio
            >= self.WARNING_AREA_RATIO
        ):

            proximity = "CLOSE"

        else:

            proximity = "FAR"


        # =====================================
        # COLLISION RISK DECISION
        # =====================================

        risk = "SAFE"


        # -------------------------------------
        # DANGER
        # -------------------------------------

        if (
            area_ratio
            >= self.DANGER_AREA_RATIO
            and in_center_path
        ):

            risk = "DANGER"


        # -------------------------------------
        # WARNING
        # -------------------------------------

        elif (
            area_ratio
            >= self.WARNING_AREA_RATIO
            and in_center_path
        ):

            risk = "WARNING"


        # Object may be close but outside
        # the main driving path

        elif (
            area_ratio
            >= self.DANGER_AREA_RATIO
        ):

            risk = "WARNING"


        # =====================================
        # PROXIMITY SCORE 0–100
        # =====================================

        proximity_score = int(
            min(
                area_ratio
                / self.DANGER_AREA_RATIO
                * 100,
                100
            )
        )


        # =====================================
        # RETURN RESULT
        # =====================================

        return {

            "label":
                detection["label"],

            "confidence":
                detection["confidence"],

            "bbox":
                detection["bbox"],

            "area_ratio":
                area_ratio,

            "center_x":
                normalized_center_x,

            "center_y":
                normalized_center_y,

            "in_center_path":
                in_center_path,

            "proximity":
                proximity,

            "proximity_score":
                proximity_score,

            "risk":
                risk
        }


    # =========================================
    # ANALYZE ALL OBJECTS
    # =========================================

    def analyze(
        self,
        detections,
        frame_width,
        frame_height
    ):

        results = []

        highest_risk = "SAFE"

        highest_score = 0


        risk_priority = {

            "SAFE": 0,

            "WARNING": 1,

            "DANGER": 2
        }

        
        for detection in detections:
            if detection.get("class") == "person":
                continue
            result = self.analyze_object(
                detection,
                frame_width,
                frame_height
            )

            results.append(
                result
            )


            # ---------------------------------
            # Overall highest risk
            # ---------------------------------

            if (
                risk_priority[result["risk"]]
                >
                risk_priority[highest_risk]
            ):

                highest_risk = result[
                    "risk"
                ]


            highest_score = max(
                highest_score,
                result["proximity_score"]
            )


        return {

            "objects": results,

            "overall_risk":
                highest_risk,

            "risk_score":
                highest_score
        }