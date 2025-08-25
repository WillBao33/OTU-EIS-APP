import cv2
import easyocr
import numpy as np
import re
import subprocess

# Initialize EasyOCR
reader = easyocr.Reader(['en'])

# Open USB camera (video device 1)
cap = cv2.VideoCapture(1)

# Disable autofocus
subprocess.run(['v4l2-ctl', '-d', '/dev/video1', '-c', 'focus_automatic_continuous=0'])
# Set manual focus (adjust value as needed)
subprocess.run(['v4l2-ctl', '-d', '/dev/video1', '-c', 'focus_absolute=70'])

if not cap.isOpened():
    print("Failed to open camera.")
    exit()

print("OCR scanner ready. Present your digital ID...")

# Initialize flags
name_found = False
id_found = False

while True:
    ret, frame = cap.read()
    if not ret:
        print("Failed to grab frame.")
        break

    # Optional: Crop to ROI (bottom half of frame)
    height, width, _ = frame.shape
    roi = frame[int(height * 0.5):, :]  # Crop lower 50% of the frame

    # Preprocess: Convert to grayscale and enhance contrast
    gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
    enhanced = cv2.convertScaleAbs(gray, alpha=2.0, beta=0)

    # Run OCR
    results = reader.readtext(enhanced)

    for (bbox, text, prob) in results:
        text_clean = text.strip()

        # --- Detect Student ID (must be like ID# 100622339) ---
        if (not id_found) and re.match(r'^ID#\s*\d{5,}', text_clean, re.IGNORECASE):
            print(f"Student ID found: {text_clean}")
            id_found = True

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

            # Draw bounding box
            (top_left, top_right, bottom_right, bottom_left) = bbox
            pts = np.array([top_left, top_right, bottom_right, bottom_left], np.int32)
            pts = pts.reshape((-1, 1, 2))
            cv2.polylines(roi, [pts], isClosed=True, color=(0, 255, 0), thickness=2)
            cv2.putText(roi, text_clean, (int(top_left[0]), int(top_left[1]) - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)

    # Show live OCR with bounding boxes
    cv2.imshow("OCR Scanner", roi)

    # If both found, exit loop
    if name_found and id_found:
        print("Both Name and ID detected. Exiting...")
        cv2.waitKey(1000)  # Wait 1 sec so user sees the last frame
        break

    # Exit manually with 'q'
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
