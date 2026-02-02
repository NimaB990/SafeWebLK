from flask import Flask, request, jsonify
from flask_cors import CORS
import base64
import numpy as np
import cv2
import joblib
import os
import sys
import os

# Add project root to sys.path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(PROJECT_ROOT)

# Local imports
from ml.url_model.feature_extraction import extract_features_legacy, extract_features
from ml.visual_model.orb_features import compare_images

app = Flask(__name__)
CORS(app)

# Load URL ML model
URL_MODEL_PATH = os.path.normpath(os.path.join(os.path.dirname(__file__), "../ml/url_model/url_rf_model.pkl"))
url_model = joblib.load(URL_MODEL_PATH)

# Load visual dataset folders
LEGIT_DATASET_DIR = os.path.normpath(os.path.join(os.path.dirname(__file__), "../ml/datasets/legit_sites/"))
PHISHING_DATASET_DIR = os.path.normpath(os.path.join(os.path.dirname(__file__), "../ml/datasets/phishing_sites/"))

legit_images = [os.path.join(LEGIT_DATASET_DIR, f) for f in os.listdir(LEGIT_DATASET_DIR) if f.endswith(".png") and f != "temp_user.png"]
phishing_images = [os.path.join(PHISHING_DATASET_DIR, f) for f in os.listdir(PHISHING_DATASET_DIR) if f.endswith(".png")] if os.path.exists(PHISHING_DATASET_DIR) else []

# Whitelist of known legitimate domains for improved accuracy
LEGITIMATE_DOMAINS = {
    'google.com', 'google.lk', 'gmail.com', 'youtube.com', 'googlesource.com',
    'facebook.com', 'instagram.com', 'whatsapp.com', 'messenger.com',
    'amazon.com', 'amazon.lk', 'aws.amazon.com',
    'microsoft.com', 'outlook.com', 'office.com', 'xbox.com',
    'apple.com', 'icloud.com', 'itunes.com',
    'github.com', 'stackoverflow.com', 'reddit.com',
    'wikipedia.org', 'wikimedia.org',
    'paypal.com', 'visa.com', 'mastercard.com',
    'boc.lk', 'combank.lk', 'peoplesbank.lk', 'nsb.lk', 'hnb.lk',
    'linkedin.com', 'twitter.com', 'x.com',
    'netflix.com', 'spotify.com', 'zoom.us'
}

def is_legitimate_domain(url):
    """Check if URL belongs to a known legitimate domain"""
    try:
        import tldextract
        extracted = tldextract.extract(url)
        domain = f"{extracted.domain}.{extracted.suffix}"
        return domain.lower() in LEGITIMATE_DOMAINS
    except:
        # Fallback to simple parsing
        from urllib.parse import urlparse
        parsed = urlparse(url)
        hostname = parsed.hostname
        if hostname:
            return any(legit_domain in hostname.lower() for legit_domain in LEGITIMATE_DOMAINS)
        return False

def decode_image(base64_str):
    img_bytes = base64.b64decode(base64_str)
    img_arr = np.frombuffer(img_bytes, np.uint8)
    img = cv2.imdecode(img_arr, cv2.IMREAD_COLOR)
    return img

def preprocess_user_image(img):
    img = cv2.resize(img, (300, 300))
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    return gray

@app.route('/analyze', methods=['POST'])
def analyze():
    data = request.json

    # 1️⃣ Extract URL and screenshot
    url = data.get("url")
    screenshot_b64 = data.get("screenshot")

    if not url or not screenshot_b64:
        return jsonify({"error": "Missing url or screenshot"}), 400

    # 2️⃣ URL Analysis
    # Use legacy features for existing model (6 features)
    url_features_legacy = extract_features_legacy(url)
    url_prediction = url_model.predict([url_features_legacy])[0]  # 0 = LEGIT, 1 = PHISHING
    
    # Extract enhanced features for additional analysis
    url_features_enhanced = extract_features(url)
    
    # Enhanced suspicious pattern detection using new features
    enhanced_suspicious_score = 0
    if len(url_features_enhanced) >= 21:
        # Check for suspicious TLD
        if url_features_enhanced[16]:  # Suspicious TLD detected
            enhanced_suspicious_score += 1
        # Check for suspicious keywords
        if url_features_enhanced[14]:  # Suspicious keywords detected
            enhanced_suspicious_score += 1
        # Check for very long URL
        if url_features_enhanced[19]:  # Very long URL
            enhanced_suspicious_score += 1

    # 3️⃣ Decode & preprocess screenshot
    user_img = decode_image(screenshot_b64)
    user_img_gray = preprocess_user_image(user_img)

    # Save temp image for comparison
    temp_path = os.path.join(os.path.dirname(__file__), "../ml/datasets/legit_sites/temp_user.png")
    cv2.imwrite(temp_path, user_img_gray)

    # 4️⃣ Visual Analysis
    # Compare with legitimate sites
    legit_match_counts = []
    for legit_path in legit_images:
        try:
            count = compare_images(
                legit_path,
                temp_path
            )
            legit_match_counts.append(count if count is not None else 0)
        except Exception as e:
            print(f"Error comparing with legit site {legit_path}: {e}")
            legit_match_counts.append(0)

    # Compare with phishing sites
    phishing_match_counts = []
    for phishing_path in phishing_images:
        try:
            count = compare_images(
                phishing_path,
                temp_path
            )
            phishing_match_counts.append(count if count is not None else 0)
        except Exception as e:
            print(f"Error comparing with phishing site {phishing_path}: {e}")
            phishing_match_counts.append(0)

    # Determine visual similarity
    max_legit_matches = max(legit_match_counts) if legit_match_counts else 0
    max_phishing_matches = max(phishing_match_counts) if phishing_match_counts else 0
    
    # Visual risk assessment logic with improved accuracy
    # Use adaptive thresholds based on dataset size and quality
    legit_threshold = max(30, min(80, len(legit_images) * 8))  # Dynamic threshold
    phishing_threshold = max(25, min(60, len(phishing_images) * 6))  # Lower threshold for phishing detection
    
    # Check domain whitelist first for known legitimate sites
    if is_legitimate_domain(url):
        # For whitelisted domains, be more lenient
        if max_phishing_matches > phishing_threshold * 1.5:  # Higher threshold for false positive
            visual_risk = "PHISHING"
        else:
            visual_risk = "SAFE"  # Trust whitelisted domains
    else:
        # Standard logic for unknown domains
        if max_phishing_matches > phishing_threshold:
            visual_risk = "PHISHING"
        elif max_legit_matches > legit_threshold:
            visual_risk = "SAFE"
        else:
            # Enhanced logic: If URL is predicted as legitimate, give benefit of doubt
            if url_prediction == 0:
                visual_risk = "SAFE"
            else:
                visual_risk = "SUSPICIOUS"

    # 5️⃣ Enhanced Final Decision with Confidence Scoring
    confidence_score = 0.5  # Base confidence
    
    # Calculate confidence based on multiple factors
    if is_legitimate_domain(url):
        confidence_score += 0.3  # High confidence for whitelisted domains
    
    if max_legit_matches > legit_threshold:
        confidence_score += 0.2  # Visual confirmation adds confidence
    elif max_phishing_matches > phishing_threshold:
        confidence_score += 0.3  # Strong phishing indicators
    
    # Enhanced feature analysis confidence
    if enhanced_suspicious_score > 2:  # Multiple suspicious indicators
        confidence_score += 0.2
    elif enhanced_suspicious_score > 0:  # Some suspicious indicators
        confidence_score += 0.1
    
    # URL model confidence (simplified)
    url_confidence = 0.2  # Base URL analysis confidence
    confidence_score += url_confidence
    
    # Ensure confidence is within bounds
    confidence_score = min(1.0, max(0.1, confidence_score))
    
    # Enhanced risk assessment
    if url_prediction == 1 and visual_risk == "PHISHING":
        final_risk = "CRITICAL RISK"
        confidence_score = min(1.0, confidence_score + 0.2)
    elif url_prediction == 1:  # URL is phishing
        # Check if enhanced features also indicate high suspicion
        if enhanced_suspicious_score >= 2:
            final_risk = "CRITICAL RISK"  # Both URL and enhanced features suspicious
        elif visual_risk == "SUSPICIOUS":
            final_risk = "HIGH RISK"
        else:  # visual_risk == "SAFE" but URL is still phishing
            final_risk = "HIGH RISK"
    elif visual_risk == "PHISHING":
        if is_legitimate_domain(url):
            final_risk = "MEDIUM RISK"  # Conflicting signals, reduce risk
            confidence_score *= 0.7
        else:
            final_risk = "HIGH RISK"
    elif enhanced_suspicious_score >= 2:  # Multiple enhanced indicators even if URL seems OK
        final_risk = "MEDIUM RISK"
    elif visual_risk == "SUSPICIOUS":
        final_risk = "MEDIUM RISK"
    else:
        final_risk = "LOW RISK"

    # 6️⃣ Enhanced JSON Response
    response_data = {
        "url_risk": int(url_prediction),
        "legit_visual_matches": int(max_legit_matches),
        "phishing_visual_matches": int(max_phishing_matches),
        "visual_risk": visual_risk,
        "final_risk": final_risk,
        "confidence_score": round(confidence_score, 2),
        "is_whitelisted": is_legitimate_domain(url),
        "enhanced_suspicious_score": enhanced_suspicious_score,
        "analysis_details": {
            "legit_threshold": legit_threshold,
            "phishing_threshold": phishing_threshold,
            "total_legit_sites": len(legit_images),
            "total_phishing_sites": len(phishing_images)
        }
    }
    
    return jsonify(response_data)

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint for extension to verify server is running"""
    return jsonify({"status": "healthy", "message": "SafeWebLK Backend is running"})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
