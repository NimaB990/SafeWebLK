import cv2
import os

def preprocess_image(image_path):
    """Preprocess an image for feature extraction"""
    try:
        # Read image
        img = cv2.imread(image_path)

        if img is None:
            print(f"Error: Image not found or cannot be read: {image_path}")
            return None

        # Resize image (fixed size)
        img = cv2.resize(img, (300, 300))

        # Convert to grayscale
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        return gray
    
    except Exception as e:
        print(f"Error preprocessing image {image_path}: {e}")
        return None


if __name__ == "__main__":
    # Absolute path
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    TEST_IMAGE = os.path.join(BASE_DIR, "../datasets/legit_sites/boc.png")

    # Normalize path
    TEST_IMAGE = os.path.normpath(TEST_IMAGE)

    processed = preprocess_image(TEST_IMAGE)
    print("Image shape:", processed.shape)

