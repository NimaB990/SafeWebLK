"""
Utility script to help manage phishing sites dataset for SafeWebLK
This script provides functions to add, remove, and organize phishing site images
"""

import os
import cv2
import shutil
from datetime import datetime

class PhishingSitesManager:
    def __init__(self, phishing_sites_dir=None):
        if phishing_sites_dir is None:
            # Default to the phishing_sites directory relative to this script
            current_dir = os.path.dirname(os.path.abspath(__file__))
            phishing_sites_dir = os.path.join(current_dir, "phishing_sites")
        self.phishing_sites_dir = os.path.abspath(phishing_sites_dir)
        if not os.path.exists(self.phishing_sites_dir):
            os.makedirs(self.phishing_sites_dir)
    
    def add_phishing_image(self, image_path, site_name=None):
        """
        Add a phishing site image to the dataset
        
        Args:
            image_path (str): Path to the image file
            site_name (str): Optional name for the site (will use timestamp if not provided)
        
        Returns:
            str: Path to the saved image
        """
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"Image not found: {image_path}")
        
        # Generate filename
        if site_name is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"phishing_{timestamp}.png"
        else:
            # Clean the site name for filename
            clean_name = "".join(c for c in site_name if c.isalnum() or c in ('-', '_')).lower()
            filename = f"phishing_{clean_name}.png"
        
        destination = os.path.join(self.phishing_sites_dir, filename)
        
        # Copy and convert to PNG if necessary
        img = cv2.imread(image_path)
        if img is None:
            raise ValueError("Invalid image file")
        
        # Resize to standard size for consistency
        img_resized = cv2.resize(img, (300, 300))
        cv2.imwrite(destination, img_resized)
        
        print(f"Added phishing site image: {filename}")
        return destination
    
    def list_phishing_images(self):
        """List all phishing images in the dataset"""
        images = [f for f in os.listdir(self.phishing_sites_dir) if f.endswith('.png')]
        return sorted(images)
    
    def remove_phishing_image(self, filename):
        """Remove a phishing image from the dataset"""
        file_path = os.path.join(self.phishing_sites_dir, filename)
        if os.path.exists(file_path):
            os.remove(file_path)
            print(f"Removed phishing site image: {filename}")
        else:
            print(f"File not found: {filename}")
    
    def get_dataset_info(self):
        """Get information about the phishing sites dataset"""
        images = self.list_phishing_images()
        return {
            "total_images": len(images),
            "images": images,
            "dataset_path": self.phishing_sites_dir
        }

def create_sample_phishing_data():
    """Create some sample phishing site patterns for testing"""
    phishing_dir = os.path.join(os.path.dirname(__file__), "../datasets/phishing_sites/")
    os.makedirs(phishing_dir, exist_ok=True)
    
    # Create sample phishing patterns (these would normally be actual screenshots)
    sample_patterns = [
        "fake_paypal.png",
        "fake_amazon.png", 
        "fake_banking.png",
        "suspicious_login.png"
    ]
    
    print(f"Created sample phishing dataset structure in: {phishing_dir}")
    print("Note: Add actual phishing site screenshots to these files for real detection")
    
    return phishing_dir

if __name__ == "__main__":
    # Example usage
    manager = PhishingSitesManager()
    info = manager.get_dataset_info()
    print(f"Phishing Sites Dataset Info:")
    print(f"- Total images: {info['total_images']}")
    print(f"- Dataset path: {info['dataset_path']}")
    print(f"- Images: {info['images']}")
    
    if info['total_images'] == 0:
        print("\nDataset is empty. You can add phishing site images using:")
        print("manager.add_phishing_image('/path/to/phishing/screenshot.png', 'site_name')")