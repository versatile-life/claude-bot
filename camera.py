import cv2
import os
import datetime
import numpy as np

IMAGES_DIR = "issue_images"
os.makedirs(IMAGES_DIR, exist_ok=True)

class CameraModule:
    def __init__(self):
        self.cap = None
        self.current_frame = None

    def start(self):
        self.cap = cv2.VideoCapture(0)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        print("[Camera] Started")

    def stop(self):
        if self.cap:
            self.cap.release()

    def capture_issue_image(self, worker_id: str, issue_type: str) -> str:
        """Capture and save issue photo"""
        if not self.cap or not self.cap.isOpened():
            return None
        ret, frame = self.cap.read()
        if not ret:
            return None
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{IMAGES_DIR}/issue_{worker_id}_{timestamp}.jpg"
        cv2.imwrite(filename, frame)
        print(f"[Camera] Issue image saved: {filename}")
        return filename

    def get_frame_base64(self):
        """Get current frame as base64 for web display"""
        import base64
        if not self.cap or not self.cap.isOpened():
            return None
        ret, frame = self.cap.read()
        if not ret:
            return None
        _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 70])
        return base64.b64encode(buffer).decode('utf-8')

    def detect_face(self):
        """Basic face presence detection using Haar cascade (no GPU needed)"""
        if not self.cap:
            return False, None
        ret, frame = self.cap.read()
        if not ret:
            return False, None
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
        faces = face_cascade.detectMultiScale(gray, 1.1, 5, minSize=(80,80))
        if len(faces) > 0:
            return True, frame
        return False, frame