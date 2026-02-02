import re
from urllib.parse import urlparse
import tldextract

def extract_features_legacy(url):
    """Extract original 6 features for compatibility with existing model"""
    features = []

    # 1. Length of URL
    features.append(len(url))

    # 2. Number of dots
    features.append(url.count('.'))

    # 3. Number of hyphens
    features.append(url.count('-'))

    # 4. Number of @ symbols
    features.append(url.count('@'))

    # 5. HTTPS present or not
    features.append(1 if url.startswith("https") else 0)

    # 6. IP address in URL
    features.append(1 if re.search(r'\d+\.\d+\.\d+\.\d+', url) else 0)

    return features

def extract_features(url):
    """Extract comprehensive features from URL for phishing detection"""
    features = []
    
    try:
        # Parse URL components
        parsed = urlparse(url)
        extracted = tldextract.extract(url)
        domain = extracted.domain
        subdomain = extracted.subdomain
        tld = extracted.suffix
        
        # 1. Length-based features
        features.append(len(url))  # Total URL length
        features.append(len(domain) if domain else 0)  # Domain length
        features.append(len(subdomain) if subdomain else 0)  # Subdomain length
        
        # 2. Character-based features
        features.append(url.count('.'))  # Number of dots
        features.append(url.count('-'))  # Number of hyphens
        features.append(url.count('_'))  # Number of underscores
        features.append(url.count('@'))  # Number of @ symbols
        features.append(url.count('?'))  # Number of query parameters
        features.append(url.count('&'))  # Number of parameter separators
        features.append(url.count('%'))  # Number of encoded characters
        
        # 3. Security features
        features.append(1 if url.startswith("https") else 0)  # HTTPS present
        features.append(1 if re.search(r'\d+\.\d+\.\d+\.\d+', url) else 0)  # IP address in URL
        
        # 4. Suspicious patterns
        features.append(1 if subdomain and len(subdomain.split('.')) > 2 else 0)  # Multiple subdomains
        features.append(1 if any(word in url.lower() for word in ['secure', 'account', 'update', 'verify', 'login', 'bank']) else 0)  # Suspicious keywords
        features.append(1 if domain and re.search(r'[0-9]+[a-zA-Z]+[0-9]+', domain) else 0)  # Mixed alphanumeric in domain
        
        # 5. Domain reputation features
        features.append(1 if tld in ['tk', 'ml', 'ga', 'cf'] else 0)  # Suspicious TLDs
        features.append(len(parsed.path.split('/')) if parsed.path else 0)  # Path depth
        features.append(1 if parsed.port and parsed.port not in [80, 443] else 0)  # Non-standard ports
        
        # 6. URL structure features
        features.append(url.count('//'))  # Double slashes (protocol confusion)
        features.append(1 if len(url) > 75 else 0)  # Very long URL
        features.append(1 if url.count('.') > 4 else 0)  # Too many dots
        
    except Exception as e:
        print(f"Error extracting features from {url}: {e}")
        # Return default features if parsing fails
        features = [0] * 21  # Ensure consistent feature count
    
    return features

if __name__ == "__main__":
    test_url = "http://secure-google-login.xyz"
    print(extract_features(test_url))
