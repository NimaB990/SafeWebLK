import cv2
import numpy as np
from .preprocess import preprocess_image

def extract_orb_features(image_path, max_features=1000):
    """Extract ORB features from an image with enhanced parameters"""
    try:
        # Preprocess image
        gray = preprocess_image(image_path)
        
        if gray is None:
            return None, None

        # Create ORB detector with enhanced parameters for better accuracy
        orb = cv2.ORB_create(
            nfeatures=max_features,
            scaleFactor=1.2,
            nlevels=8,
            edgeThreshold=31,
            firstLevel=0,
            WTA_K=2,
            scoreType=cv2.ORB_HARRIS_SCORE,
            patchSize=31,
            fastThreshold=20
        )

        # Detect keypoints and compute descriptors
        keypoints, descriptors = orb.detectAndCompute(gray, None)

        return keypoints, descriptors
    except Exception as e:
        print(f"Error extracting ORB features from {image_path}: {e}")
        return None, None

def compare_images(img1_path, img2_path):
    """Enhanced image comparison with quality filtering"""
    try:
        kp1, des1 = extract_orb_features(img1_path)
        kp2, des2 = extract_orb_features(img2_path)

        # Check if descriptors were extracted successfully
        if des1 is None or des2 is None or len(des1) == 0 or len(des2) == 0:
            print(f"No features extracted from one or both images: {img1_path}, {img2_path}")
            return 0

        # Create BFMatcher object
        bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)

        # Match descriptors
        matches = bf.match(des1, des2)

        # Enhanced filtering with adaptive thresholding
        if len(matches) > 4:
            # Sort matches by distance
            matches = sorted(matches, key=lambda x: x.distance)
            
            # Adaptive distance threshold based on match quality
            distance_threshold = min(50, np.median([m.distance for m in matches]) * 1.5)
            good_matches = [m for m in matches if m.distance < distance_threshold]
            
            # Additional geometric verification for high-confidence matching
            if len(good_matches) > 10:
                try:
                    # Extract matched keypoints
                    src_pts = np.float32([kp1[m.queryIdx].pt for m in good_matches]).reshape(-1, 1, 2)
                    dst_pts = np.float32([kp2[m.trainIdx].pt for m in good_matches]).reshape(-1, 1, 2)
                    
                    # Find homography and filter outliers
                    _, mask = cv2.findHomography(src_pts, dst_pts, cv2.RANSAC, 5.0)
                    if mask is not None:
                        inlier_matches = [good_matches[i] for i in range(len(good_matches)) if mask[i]]
                        return len(inlier_matches)
                except:
                    pass  # Fall back to regular good_matches if homography fails
            
            return len(good_matches)
        else:
            return len(matches)
    
    except Exception as e:
        print(f"Error comparing images {img1_path} and {img2_path}: {e}")
        return 0
import os

if __name__ == "__main__":
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

    img1 = os.path.join(BASE_DIR, "../datasets/legit_sites/boc.png")
    img2 = os.path.join(BASE_DIR, "../datasets/legit_sites/peoplesbank.png")

    # Normalize path for OS
    img1 = os.path.normpath(img1)
    img2 = os.path.normpath(img2)

    num_matches = compare_images(img1, img2)
    print(f"Number of ORB matches between images: {num_matches}")
