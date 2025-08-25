import time
from person_detector import PersonDetector
from text_to_speech import TextToSpeech
from barcode_scanner import BarcodeScanner

class MainController:
    def __init__(self):
        self.detector = PersonDetector()
        self.tts = TextToSpeech()
        self.scanner = BarcodeScanner()

    def run(self):
        triggered = False
        no_person_counter = 0

        print("Starting Design Studio Sign-In System...")

        while True:
            person_detected = self.detector.detect_person()
            print(f"Person detected: {person_detected}")

            if person_detected and not triggered:
                self.tts.say_message("Welcome to the Design Studio, please scan your student ID")
                time.sleep(3)  # Give time for TTS to finish

                print("Starting barcode scanner...")
                student_id = self.scanner.scan()
                if student_id:
                    print(f" Student ID Scanned: {student_id}")
                else:
                    print("No barcode detected.")
                time.sleep(10)

                triggered = True
                no_person_counter = 0

            elif not person_detected:
                no_person_counter += 1
                if no_person_counter > 10:
                    triggered = False
                    no_person_counter = 0

            time.sleep(0.2)

if __name__ == "__main__":
    controller = MainController()
    controller.run()
