import face_recognition
import cv2
import numpy as np

def compare_faces(image1_path, image2_path, tolerance=0.6):
    """
    Compare two face images and return True if they are similar, False otherwise.
    Also returns the distance score.
    """
    try:
        # Load both images
        img1 = face_recognition.load_image_file(image1_path)
        img2 = face_recognition.load_image_file(image2_path)

        # Encode faces (128-d embeddings)
        encodings1 = face_recognition.face_encodings(img1)
        encodings2 = face_recognition.face_encodings(img2)

        if len(encodings1) == 0 or len(encodings2) == 0:
            return None, None  # No face found in one of the images

        # Compare the first face found in each image
        face_distance = face_recognition.face_distance([encodings1[0]], encodings2[0])[0]
        is_match = face_distance < tolerance

        return is_match, float(face_distance)

    except Exception as e:
        print(f"Error comparing faces: {e}")
        return None, None
