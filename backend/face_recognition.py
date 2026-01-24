import face_recognition
import cv2
import numpy as np
import pickle
import os
from datetime import datetime
import base64

class FaceRecognitionSystem:
    def __init__(self, encodings_path='data/face_encodings'):
        self.encodings_path = encodings_path
        self.known_face_encodings = []
        self.known_face_ids = []
        self.load_encodings()
    
    def load_encodings(self):
        """Load saved face encodings"""
        if os.path.exists(f'{self.encodings_path}/encodings.pkl'):
            with open(f'{self.encodings_path}/encodings.pkl', 'rb') as f:
                data = pickle.load(f)
                self.known_face_encodings = data['encodings']
                self.known_face_ids = data['ids']
    
    def save_encodings(self):
        """Save face encodings to file"""
        os.makedirs(self.encodings_path, exist_ok=True)
        with open(f'{self.encodings_path}/encodings.pkl', 'wb') as f:
            pickle.dump({
                'encodings': self.known_face_encodings,
                'ids': self.known_face_ids
            }, f)
    
    def register_face(self, image_path, staff_id):
        """Register a new face"""
        # Load image
        image = face_recognition.load_image_file(image_path)
        
        # Find face locations
        face_locations = face_recognition.face_locations(image)
        
        if len(face_locations) == 0:
            return None, "No face detected"
        
        if len(face_locations) > 1:
            return None, "Multiple faces detected"
        
        # Get face encoding
        face_encoding = face_recognition.face_encodings(image, face_locations)[0]
        
        # Convert to base64 string for database storage
        encoding_str = base64.b64encode(pickle.dumps(face_encoding)).decode('utf-8')
        
        # Update in-memory storage
        self.known_face_encodings.append(face_encoding)
        self.known_face_ids.append(staff_id)
        
        # Save to file
        self.save_encodings()
        
        return encoding_str, "Face registered successfully"
    
    def recognize_face(self, image_path, tolerance=0.6):
        """Recognize face from image"""
        # Load image
        unknown_image = face_recognition.load_image_file(image_path)
        
        # Find face locations
        face_locations = face_recognition.face_locations(unknown_image)
        
        if len(face_locations) == 0:
            return None, "No face detected"
        
        # Get face encodings
        face_encodings = face_recognition.face_encodings(unknown_image, face_locations)
        
        results = []
        for face_encoding in face_encodings:
            # Compare with known faces
            matches = face_recognition.compare_faces(
                self.known_face_encodings, 
                face_encoding, 
                tolerance=tolerance
            )
            
            face_distances = face_recognition.face_distance(
                self.known_face_encodings, 
                face_encoding
            )
            
            if True in matches:
                # Find the best match
                best_match_index = np.argmin(face_distances)
                staff_id = self.known_face_ids[best_match_index]
                confidence = 1 - face_distances[best_match_index]
                
                if confidence >= (1 - tolerance):
                    results.append({
                        'staff_id': staff_id,
                        'confidence': float(confidence),
                        'location': face_locations[0]
                    })
        
        return results if results else (None, "No match found")
    
    def verify_presence(self, image_path, expected_staff_id, tolerance=0.6):
        """Verify if the face belongs to expected staff"""
        result, message = self.recognize_face(image_path, tolerance)
        
        if result:
            if result[0]['staff_id'] == expected_staff_id:
                return True, result[0]['confidence']
            else:
                return False, f"Face does not match. Detected ID: {result[0]['staff_id']}"
        
        return False, message
    
    def capture_from_webcam(self, save_path='capture.jpg'):
        """Capture image from webcam"""
        cap = cv2.VideoCapture(0)
        
        if not cap.isOpened():
            return False, "Cannot open webcam"
        
        ret, frame = cap.read()
        cap.release()
        
        if ret:
            cv2.imwrite(save_path, frame)
            return True, save_path
        else:
            return False, "Failed to capture image"