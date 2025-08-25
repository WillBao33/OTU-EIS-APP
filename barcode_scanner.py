import cv2
from pyzbar import pyzbar
import subprocess

class BarcodeScanner:
    def scan(self):
        cap = cv2.VideoCapture(1)
        # Disable autofocus
        subprocess.run(['v4l2-ctl', '-d', '/dev/video1', '-c', 'focus_automatic_continuous=0'])

        # Set manual focus (adjust value as needed)
        subprocess.run(['v4l2-ctl', '-d', '/dev/video1', '-c', 'focus_absolute=70'])

        if not cap.isOpened():
            print("Failed to open camera.")
            return None

        print("Barcode scanner ready. Please present your student ID...")

        while True:
            ret, frame = cap.read()
            if not ret:
                print("Failed to capture frame")
                break

            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            barcodes = pyzbar.decode(gray)

            for barcode in barcodes:
                barcode_data = barcode.data.decode("utf-8")
                barcode_type = barcode.type
                print(f"Scanned {barcode_type}: {barcode_data}")

                cap.release()
                cv2.destroyAllWindows()
                return barcode_data

            cv2.imshow("Barcode Scanner", frame)

            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        cap.release()
        cv2.destroyAllWindows()
        return None
