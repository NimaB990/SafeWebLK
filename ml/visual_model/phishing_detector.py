"""
Enhanced phishing detection using visual features
This module provides advanced visual analysis specifically for phishing site detection
"""

import cv2
import numpy as np
from .preprocess import preprocess_image
from .orb_features import compare_images

class PhishingVisualDetector:
    def __init__(self, legit_sites_dir, phishing_sites_dir):
        self.legit_sites_dir = legit_sites_dir
        self.phishing_sites_dir = phishing_sites_dir
        self.match_threshold = 50
        
    def analyze_screenshot(self, screenshot_path):
        """
        Comprehensive visual analysis of a screenshot
        
        Args:
            screenshot_path (str): Path to the screenshot to analyze
            
        Returns:
            dict: Analysis results with risk assessment
        """
        import os
        
        # Get all reference images
        legit_images = [
            os.path.join(self.legit_sites_dir, f) 
            for f in os.listdir(self.legit_sites_dir) 
            if f.endswith('.png') and f != 'temp_user.png'
        ] if os.path.exists(self.legit_sites_dir) else []
        
        phishing_images = [
            os.path.join(self.phishing_sites_dir, f) 
            for f in os.listdir(self.phishing_sites_dir) 
            if f.endswith('.png')
        ] if os.path.exists(self.phishing_sites_dir) else []
        
        # Compare against legitimate sites
        legit_matches = []
        legit_details = []
        for legit_path in legit_images:
            try:
                matches = compare_images(legit_path, screenshot_path)
                legit_matches.append(matches)
                legit_details.append({
                    'site': os.path.basename(legit_path),
                    'matches': matches
                })
            except Exception as e:
                print(f"Error comparing with {legit_path}: {e}")
                legit_matches.append(0)
                legit_details.append({
                    'site': os.path.basename(legit_path),
                    'matches': 0,
                    'error': str(e)
                })
        
        # Compare against phishing sites
        phishing_matches = []
        phishing_details = []
        for phishing_path in phishing_images:
            try:
                matches = compare_images(phishing_path, screenshot_path)
                phishing_matches.append(matches)
                phishing_details.append({
                    'site': os.path.basename(phishing_path),
                    'matches': matches
                })
            except Exception as e:
                print(f"Error comparing with {phishing_path}: {e}")
                phishing_matches.append(0)
                phishing_details.append({
                    'site': os.path.basename(phishing_path),
                    'matches': 0,
                    'error': str(e)
                })
        
        # Calculate results
        max_legit = max(legit_matches) if legit_matches else 0
        max_phishing = max(phishing_matches) if phishing_matches else 0
        
        # Determine risk level
        if max_phishing > self.match_threshold:
            risk_level = "PHISHING"
            confidence = min(max_phishing / 100.0, 1.0)  # Convert to confidence score
        elif max_legit > self.match_threshold:
            risk_level = "SAFE"
            confidence = min(max_legit / 100.0, 1.0)
        else:
            risk_level = "SUSPICIOUS" 
            confidence = 0.5  # Medium confidence for suspicious
        
        return {
            'risk_level': risk_level,
            'confidence': confidence,
            'max_legit_matches': max_legit,
            'max_phishing_matches': max_phishing,
            'legit_details': legit_details,
            'phishing_details': phishing_details,
            'total_legit_sites': len(legit_images),
            'total_phishing_sites': len(phishing_images)
        }
    
    def extract_phishing_indicators(self, screenshot_path):
        """
        Extract visual indicators commonly found in phishing sites
        
        Args:
            screenshot_path (str): Path to screenshot
            
        Returns:
            dict: Phishing indicators found
        """
        # Load and preprocess image
        img = cv2.imread(screenshot_path)
        if img is None:
            return {'error': 'Could not load image'}
        
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        indicators = {
            'has_login_form': self._detect_login_form(gray),
            'has_urgent_text': self._detect_urgent_text(gray),
            'color_analysis': self._analyze_colors(img),
            'layout_analysis': self._analyze_layout(gray)
        }
        
        return indicators
    
    def _detect_login_form(self, gray_img):
        """Detect potential login form elements"""
        # Simple detection of rectangular regions (input fields)
        edges = cv2.Canny(gray_img, 50, 150)
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        rectangular_regions = 0
        for contour in contours:
            # Approximate contour
            epsilon = 0.02 * cv2.arcLength(contour, True)
            approx = cv2.approxPolyDP(contour, epsilon, True)
            
            # Check if it's roughly rectangular and appropriate size
            if len(approx) == 4:
                x, y, w, h = cv2.boundingRect(contour)
                if 50 < w < 400 and 20 < h < 60:  # Typical input field dimensions
                    rectangular_regions += 1
        
        return rectangular_regions > 2  # Likely has login form if 2+ input-like regions
    
    def _detect_urgent_text(self, gray_img):
        """Detect areas that might contain urgent/warning text"""
        # This is a simplified approach - in practice, you'd use OCR
        # For now, we'll look for high contrast regions
        _, binary = cv2.threshold(gray_img, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        # Count white pixels (potential text)
        white_pixels = np.sum(binary == 255)
        total_pixels = binary.shape[0] * binary.shape[1]
        text_ratio = white_pixels / total_pixels
        
        return text_ratio > 0.3  # High text content might indicate urgent messages
    
    def _analyze_colors(self, img):
        """Analyze color distribution for phishing indicators"""
        # Convert to HSV for better color analysis
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        
        # Calculate color distribution
        hist_h = cv2.calcHist([hsv], [0], None, [180], [0, 180])
        hist_s = cv2.calcHist([hsv], [1], None, [256], [0, 256])
        hist_v = cv2.calcHist([hsv], [2], None, [256], [0, 256])
        
        # Check for red dominance (often used in warnings/alerts)
        red_regions = hist_h[0:10] + hist_h[170:180]
        red_dominance = np.sum(red_regions) / np.sum(hist_h)
        
        return {
            'red_dominance': float(red_dominance),
            'color_variance': float(np.var(hist_h)),
            'brightness_avg': float(np.mean(hsv[:,:,2]))
        }
    
    def _analyze_layout(self, gray_img):
        """Analyze layout characteristics"""
        height, width = gray_img.shape
        
        # Detect edges
        edges = cv2.Canny(gray_img, 50, 150)
        
        # Count horizontal and vertical lines
        horizontal_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (25, 1))
        vertical_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (1, 25))
        
        horizontal_lines = cv2.morphologyEx(edges, cv2.MORPH_OPEN, horizontal_kernel)
        vertical_lines = cv2.morphologyEx(edges, cv2.MORPH_OPEN, vertical_kernel)
        
        h_line_count = np.sum(horizontal_lines > 0)
        v_line_count = np.sum(vertical_lines > 0)
        
        return {
            'aspect_ratio': width / height,
            'horizontal_structure': h_line_count / (width * height),
            'vertical_structure': v_line_count / (width * height),
            'edge_density': np.sum(edges > 0) / (width * height)
        }