import cv2
import easyocr
import numpy as np
import re
import subprocess

class IDReader:
    def __init__(self):
        self.reader = easyocr.Reader(['en'])

    def scan(self):
        cap = cv2.VideoCapture(1)

        # Disable autofocus and set manual focus
        subprocess.run(['v4l2-ctl', '-d', '/dev/video1', '-c', 'focus_automatic_continuous=0'])
        subprocess.run(['v4l2-ctl', '-d', '/dev/video1', '-c', 'focus_absolute=70'])

        if not cap.isOpened():
            print("Failed to open camera.")
            return None

        print("OCR scanner ready. Present your digital ID...")

        name_found = False
        id_found = False
        detected_name = None
        detected_id = None

        while True:
            ret, frame = cap.read()
            if not ret:
                print("Failed to grab frame.")
                break

            # Crop lower 50% of the frame
            height, width, _ = frame.shape
            roi = frame[int(height * 0.5):, :]

            # Grayscale + contrast enhancement
            gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
            enhanced = cv2.convertScaleAbs(gray, alpha=2.0, beta=0)

            # OCR
            results = self.reader.readtext(enhanced)

            for (bbox, text, prob) in results:
                text_clean = text.strip()

                # --- Detect Student ID ---
                if (not id_found) and re.match(r'^ID#\s*\d{5,}', text_clean, re.IGNORECASE):
                    print(f"Student ID found: {text_clean}")
                    id_found = True
                    detected_id = text_clean

                    # Draw bounding box
                    (top_left, top_right, bottom_right, bottom_left) = bbox
                    pts = np.array([top_left, top_right, bottom_right, bottom_left], np.int32)
                    pts = pts.reshape((-1, 1, 2))
                    cv2.polylines(roi, [pts], isClosed=True, color=(0, 255, 0), thickness=2)
                    cv2.putText(roi, text_clean, (int(top_left[0]), int(top_left[1]) - 10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)

                # --- Detect Name (ALL CAPS, 2+ words) ---
                elif (not name_found) and re.match(r'^([A-Z]{2,}\s+){1,}[A-Z]{2,}$', text_clean):
                    print(f"Name found: {text_clean}")
                    name_found = True
                    detected_name = text_clean

                    # Draw bounding box
                    (top_left, top_right, bottom_right, bottom_left) = bbox
                    pts = np.array([top_left, top_right, bottom_right, bottom_left], np.int32)
                    pts = pts.reshape((-1, 1, 2))
                    cv2.polylines(roi, [pts], isClosed=True, color=(0, 255, 0), thickness=2)
                    cv2.putText(roi, text_clean, (int(top_left[0]), int(top_left[1]) - 10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)

            # Show live feed
            cv2.imshow("OCR Scanner", roi)

            # Stop when both found
            if name_found and id_found:
                print("Both Name and ID detected. Exiting...")
                cv2.waitKey(1000)
                break

            # Optional manual exit
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        cap.release()
        cv2.destroyAllWindows()

        return {"name": detected_name, "id": detected_id}
