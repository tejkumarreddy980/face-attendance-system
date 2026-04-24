import cv2
import os
import numpy as np
from deepface import DeepFace
import time

FACES_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'faces')
if not os.path.exists(FACES_DIR):
    os.makedirs(FACES_DIR)

class FaceRecognizer:
    def __init__(self):
        self.model_name = "VGG-Face"
        self.detector_backend = "opencv"
        self.load_model()

    def load_model(self):
        """Pre-load the DeepFace model once."""
        try:
            print(f"Loading {self.model_name} model...")
            # We can run a small dummy test to ensure it's loaded
            # DeepFace.build_model(self.model_name)
            pass
        except Exception as e:
            print(f"Model loading error: {str(e)}")

    def recognize(self, frame):
        """Recognize faces in a frame."""
        if not os.listdir(FACES_DIR):
            return []
            
        try:
            # Result is a list of dicts (one for each face detected)
            results = DeepFace.find(
                img_path=frame,
                db_path=FACES_DIR,
                model_name=self.model_name,
                detector_backend=self.detector_backend,
                enforce_detection=False,
                silent=True
            )
            
            recognitions = []
            if len(results) > 0:
                for res in results:
                    if not res.empty:
                        # Highest match (lowest distance)
                        match = res.iloc[0]
                        identity = os.path.basename(match['identity']).split('_')[0]
                        distance = match[f'{self.model_name}_cosine']
                        confidence = round((1 - distance) * 100, 2)
                        
                        recognitions.append({
                            "user_id": identity,
                            "confidence": confidence,
                            "box": {
                                "x": int(match['source_x']),
                                "y": int(match['source_y']),
                                "w": int(match['source_w']),
                                "h": int(match['source_h'])
                            }
                        })
            return recognitions
        except Exception as e:
            print(f"Recognition error: {str(e)}")
            return []

    def register_face(self, user_id, frame):
        """Save a new face image for a user."""
        filename = f"{user_id}_{int(time.time())}.jpg"
        filepath = os.path.join(FACES_DIR, filename)
        cv2.imwrite(filepath, frame)
        return filepath
