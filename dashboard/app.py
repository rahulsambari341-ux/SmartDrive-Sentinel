from flask import Flask, render_template
import csv
import os
from datetime import datetime


app = Flask(__name__)


# ============================================================
# EVENT LOG FILE
# ============================================================

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

LOG_FILE = os.path.join(
    BASE_DIR,
    "logs",
    "events.csv"
)


# ============================================================
# READ EVENTS
# ============================================================

def read_events():

    events = []

    if not os.path.exists(LOG_FILE):
        return events

    try:

        with open(
            LOG_FILE,
            mode="r",
            encoding="utf-8"
        ) as file:

            reader = csv.DictReader(file)

            events = list(reader)

    except Exception as error:

        print(
            "[ERROR] Unable to read event log:",
            error
        )

    # Latest event first
    events.reverse()

    return events


# ============================================================
# GROUP EVENTS BY DATE
# ============================================================

def group_events_by_date(events):

    grouped_events = {}

    for event in events:

        timestamp = event.get(
            "timestamp",
            ""
        )

        try:

            event_datetime = datetime.strptime(
                timestamp,
                "%Y-%m-%d %H:%M:%S"
            )

            date_key = event_datetime.strftime(
                "%Y-%m-%d"
            )

            display_date = event_datetime.strftime(
                "%d %b %Y"
            )

            display_time = event_datetime.strftime(
                "%H:%M:%S"
            )

        except ValueError:

            date_key = "unknown"

            display_date = "Unknown Date"

            display_time = timestamp


        if date_key not in grouped_events:

            grouped_events[date_key] = {
                "display_date": display_date,
                "events": []
            }


        event_copy = dict(event)

        event_copy["display_time"] = display_time

        grouped_events[date_key]["events"].append(
            event_copy
        )


    return grouped_events


# ============================================================
# DASHBOARD
# ============================================================

@app.route("/")
def dashboard():

    events = read_events()

    total_events = len(events)

    drowsiness_count = 0
    yawn_count = 0
    distraction_count = 0
    critical_count = 0
    collision_count = 0


    for event in events:

        event_type = event.get(
            "event",
            ""
        ).upper()

        status = event.get(
            "status",
            ""
        ).upper()


        # DROWSINESS
        if event_type == "DROWSINESS":

            drowsiness_count += 1


        # YAWNING
        if event_type == "YAWNING":

            yawn_count += 1


        # DISTRACTION
        if event_type == "DISTRACTION":

            distraction_count += 1


        # CRITICAL ALERTS
        if status in [
            "CRITICAL",
            "DANGER"
        ]:

            critical_count += 1


        # COLLISION ALERTS
        if event_type in [
            "COLLISION_WARNING",
            "COLLISION_DANGER"
        ]:

            collision_count += 1


    stats = {

        "total": total_events,

        "drowsiness": drowsiness_count,

        "yawning": yawn_count,

        "distraction": distraction_count,

        "critical": critical_count,

        "collision": collision_count
    }


    # ========================================================
    # ALL EVENTS GROUPED BY DATE
    # ========================================================

    grouped_events = group_events_by_date(
        events
    )


    return render_template(
        "index.html",
        events=events,
        stats=stats,
        grouped_events=grouped_events
    )


# ============================================================
# RUN SERVER
# ============================================================

if __name__ == "__main__":

    print(
        "[INFO] SmartDrive Sentinel Dashboard Started"
    )

    print(
        "[INFO] Reading events from:",
        LOG_FILE
    )

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )