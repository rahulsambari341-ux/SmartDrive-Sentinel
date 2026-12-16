import time
import threading
import winsound
import pyttsx3


class AlertSystem:

    def __init__(self):

        # ====================================================
        # ALERT TIMING
        # ====================================================

        # First drowsiness alert
        self.DROWSINESS_BEEP_TIME = 1.5

        # Voice alert after continuous eye closure
        self.DROWSINESS_VOICE_TIME = 2.0


        # ====================================================
        # ALERT STATE
        # ====================================================

        self.previous_status = "NORMAL"


        # Drowsiness event state
        self.drowsiness_beep_sent = False

        # Becomes True when eyes have remained
        # closed for 2 seconds.
        self.drowsiness_voice_pending = False


        # ====================================================
        # AUDIO THREAD PROTECTION
        # ====================================================

        self.warning_running = False
        self.critical_running = False
        self.voice_running = False

        # Separate state for continuous
        # eye-closure drowsiness beep.
        self.drowsiness_beep_running = False

        self.lock = threading.Lock()


        print("[INFO] Smart Alert System Ready")


    # ========================================================
    # DROWSINESS BASS ALERT
    # ========================================================

    # Continuous drowsiness beep.
    #
    # Starts after 1.5 seconds of continuous
    # eye closure and continues until eyes open.
    #
    # Yawning beep logic is NOT changed.

    def _drowsiness_beep(self):

        try:

            while True:

                # Check whether the eye-closure
                # beep should continue.

                with self.lock:

                    if not self.drowsiness_beep_running:
                        break


                winsound.Beep(
                    1000,
                    500
                )

                time.sleep(0.10)


                with self.lock:

                    if not self.drowsiness_beep_running:
                        break


                winsound.Beep(
                    800,
                    500
                )

                time.sleep(0.10)


        except Exception as error:

            print(
                "[WARNING] Drowsiness beep error:",
                error
            )

        finally:

            with self.lock:
                self.drowsiness_beep_running = False


    # ========================================================
    # WARNING BEEP
    # ========================================================
    # EXISTING WORKING CODE - PRESERVED

    def _warning_beep(self):

        try:

            winsound.Beep(
                1800,
                400
            )

        except Exception as error:

            print(
                "[WARNING] Warning beep error:",
                error
            )

        finally:

            with self.lock:
                self.warning_running = False


    # ========================================================
    # CRITICAL BEEP
    # ========================================================
    # EXISTING WORKING CODE - PRESERVED

    def _critical_beep(self):

        try:

            for _ in range(3):

                winsound.Beep(
                    2500,
                    400
                )

                time.sleep(0.15)

        except Exception as error:

            print(
                "[WARNING] Critical beep error:",
                error
            )

        finally:

            with self.lock:
                self.critical_running = False


    # ========================================================
    # VOICE ALERT
    # ========================================================

    # Voice plays only after the driver
    # opens eyes following at least 2 seconds
    # of continuous eye closure.

    def _voice_alert(self):

        try:

            engine = pyttsx3.init()

            engine.setProperty(
                "rate",
                165
            )

            engine.setProperty(
                "volume",
                1.0
            )

            engine.say(
                "Driver eyes opened. "
                "Please stay alert."
            )

            engine.runAndWait()

            engine.stop()

        except Exception as error:

            print(
                "[WARNING] Voice alert error:",
                error
            )

        finally:

            with self.lock:
                self.voice_running = False


    # ========================================================
    # START DROWSINESS BEEP
    # ========================================================

    def _start_drowsiness_beep(self):

        with self.lock:

            if self.drowsiness_beep_running:
                return

            self.drowsiness_beep_running = True


        thread = threading.Thread(
            target=self._drowsiness_beep,
            daemon=True
        )

        thread.start()


    # ========================================================
    # STOP DROWSINESS BEEP
    # ========================================================

    def _stop_drowsiness_beep(self):

        with self.lock:

            self.drowsiness_beep_running = False


    # ========================================================
    # START WARNING THREAD
    # ========================================================
    # EXISTING WORKING CODE - PRESERVED

    def _start_warning(self):

        with self.lock:

            if self.warning_running:
                return

            self.warning_running = True


        thread = threading.Thread(
            target=self._warning_beep,
            daemon=True
        )

        thread.start()


    # ========================================================
    # START CRITICAL THREAD
    # ========================================================
    # EXISTING WORKING CODE - PRESERVED

    def _start_critical(self):

        with self.lock:

            if self.critical_running:
                return

            self.critical_running = True


        thread = threading.Thread(
            target=self._critical_beep,
            daemon=True
        )

        thread.start()


    # ========================================================
    # START VOICE THREAD
    # ========================================================

    def _start_voice(self):

        with self.lock:

            if self.voice_running:
                return

            self.voice_running = True


        thread = threading.Thread(
            target=self._voice_alert,
            daemon=True
        )

        thread.start()


    # ========================================================
    # MAIN ALERT DECISION ENGINE
    # ========================================================

    def trigger(
        self,
        status,
        closed_duration=0.0,
        hybrid_drowsy=False
    ):

        # ====================================================
        # SAFE STATUS
        # ====================================================

        status = str(
            status
        ).upper().strip()


        if status not in {
            "NORMAL",
            "WARNING",
            "CRITICAL"
        }:

            status = "NORMAL"


        # ====================================================
        # EYES CURRENTLY CLOSED
        # ====================================================

        if closed_duration > 0.0:

            # ------------------------------------------------
            # 1.5 SECOND CONTINUOUS BEEP
            # ------------------------------------------------

            if (
                closed_duration
                >= self.DROWSINESS_BEEP_TIME
                and
                not self.drowsiness_beep_sent
            ):

                print(
                    "[ALERT] DROWSINESS - "
                    "1.5s eye closure detected"
                )

                self._start_drowsiness_beep()

                self.drowsiness_beep_sent = True


            # ------------------------------------------------
            # 2 SECOND VOICE PENDING
            # ------------------------------------------------
            #
            # Do NOT speak while eyes are closed.
            #
            # Just remember that the driver kept
            # eyes closed for 2 seconds.
            #
            # Voice will play when eyes open.

            if (
                closed_duration
                >= self.DROWSINESS_VOICE_TIME
                and
                not self.drowsiness_voice_pending
            ):

                print(
                    "[ALERT] DROWSINESS - "
                    "2.0s eye closure reached"
                )

                self.drowsiness_voice_pending = True


        # ====================================================
        # EYES OPEN
        # ====================================================

        else:

            # ------------------------------------------------
            # STOP CONTINUOUS BEEP
            # ------------------------------------------------

            if self.drowsiness_beep_running:

                print(
                    "[ALERT] Eyes opened - "
                    "stopping drowsiness beep"
                )

                self._stop_drowsiness_beep()


            # ------------------------------------------------
            # PLAY VOICE AFTER EYES OPEN
            # ------------------------------------------------

            if self.drowsiness_voice_pending:

                print(
                    "[ALERT] Eyes opened after "
                    "2.0s eye closure - "
                    "playing voice"
                )

                self._start_voice()


            # ------------------------------------------------
            # RESET DROWSINESS EVENT
            # ------------------------------------------------

            self.drowsiness_beep_sent = False
            self.drowsiness_voice_pending = False


        # ====================================================
        # NORMAL DRIVER STATUS
        # ====================================================
        # EXISTING WORKING LOGIC - PRESERVED

        if status == "NORMAL":

            if self.previous_status != "NORMAL":

                print(
                    "[ALERT] Driver status returned to NORMAL"
                )

            self.previous_status = "NORMAL"

            return


        # ====================================================
        # WARNING DRIVER STATUS
        # ====================================================
        # EXISTING WORKING LOGIC - PRESERVED

        if status == "WARNING":

            if self.previous_status != "WARNING":

                print(
                    "[ALERT] WARNING - "
                    "Driver fatigue increasing"
                )

                self._start_warning()


            self.previous_status = "WARNING"

            return


        # ====================================================
        # CRITICAL DRIVER STATUS
        # ====================================================
        # EXISTING LOGIC PRESERVED

        if status == "CRITICAL":

            if self.previous_status != "CRITICAL":

                print(
                    "[ALERT] CRITICAL DRIVER STATUS"
                )


            self.previous_status = "CRITICAL"

            return