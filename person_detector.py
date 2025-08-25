from ultralytics import YOLO
from jetcam.csi_camera import CSICamera

class PersonDetector:
    def __init__(self, model_path='/home/jetson/ultralytics/ultralytics/yolo11n.engine'):
        self.model = YOLO(model_path)
        self.camera = CSICamera(capture_device=0, width=640, height=480)

    def detect_person(self):
        frame = self.camera.read()
        if frame is None:
            return False

        results = self.model(frame)
        person_detected = any(int(box.cls) == 0 for box in results[0].boxes)
        return person_detected

    def release(self):
        self.camera.release()
