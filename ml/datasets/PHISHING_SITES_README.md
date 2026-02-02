# Phishing Sites Visual Detection - SafeWebLK

## Overview
The phishing sites detection feature enhances SafeWebLK's visual analysis by comparing user screenshots against both legitimate and known phishing site images.

## How It Works

### Visual Analysis Process
1. **Screenshot Comparison**: User's website screenshot is compared against two datasets:
   - **Legitimate Sites** (`ml/datasets/legit_sites/`): Known safe websites
   - **Phishing Sites** (`ml/datasets/phishing_sites/`): Known phishing websites

2. **Risk Assessment**:
   - **PHISHING**: High similarity to known phishing sites (>50 matches)
   - **SAFE**: High similarity to legitimate sites (>50 matches) 
   - **SUSPICIOUS**: Low similarity to both datasets

3. **Final Risk Calculation**:
   - **CRITICAL RISK**: URL flagged as phishing AND visual matches phishing sites
   - **HIGH RISK**: Either URL or visual indicates phishing
   - **MEDIUM RISK**: URL flagged as phishing OR visual is suspicious
   - **LOW RISK**: Both URL and visual appear safe

## Adding Phishing Site Images

### Method 1: Manual Addition
1. Place phishing site screenshots in `ml/datasets/phishing_sites/`
2. Use `.png` format, preferably 300x300 pixels
3. Name files descriptively (e.g., `fake_paypal.png`, `phishing_amazon.png`)

### Method 2: Using the Management Script
```python
from ml.datasets.manage_phishing_sites import PhishingSitesManager

manager = PhishingSitesManager()

# Add a phishing site image
manager.add_phishing_image('/path/to/screenshot.png', 'fake_bank_site')

# List all phishing images
print(manager.list_phishing_images())

# Get dataset info
info = manager.get_dataset_info()
print(f"Total phishing images: {info['total_images']}")
```

## API Response Format

The updated `/analyze` endpoint now returns:

```json
{
    "url_risk": 0,                    // 0=LEGIT, 1=PHISHING
    "legit_visual_matches": 45,       // Matches with legitimate sites
    "phishing_visual_matches": 78,    // Matches with phishing sites  
    "visual_risk": "PHISHING",        // SAFE, SUSPICIOUS, or PHISHING
    "final_risk": "CRITICAL RISK"     // LOW/MEDIUM/HIGH/CRITICAL RISK
}
```

## Dataset Structure
```
ml/datasets/
├── legit_sites/          # Legitimate website screenshots
│   ├── amazon.png
│   ├── paypal.png
│   ├── boc.png
│   └── ...
├── phishing_sites/       # Phishing website screenshots  
│   ├── fake_paypal.png
│   ├── fake_amazon.png
│   └── ...
└── urls.csv             # URL training data
```

## Best Practices

### Collecting Phishing Images
1. **Source Variety**: Collect phishing sites targeting different brands
2. **Quality**: Use clear, full-page screenshots
3. **Preprocessing**: Ensure consistent sizing (300x300px)
4. **Organization**: Use descriptive filenames

### Threshold Tuning
- Current threshold: 50 feature matches
- Adjust based on testing with real phishing sites
- Monitor false positives/negatives

### Security Considerations
⚠️ **WARNING**: Only handle phishing site screenshots in a secure environment. Never visit actual phishing sites directly.

## Example Usage

```python
# Test the phishing detection
import requests
import base64

# Encode a screenshot
with open('suspicious_screenshot.png', 'rb') as f:
    screenshot_b64 = base64.b64encode(f.read()).decode()

# Analyze with SafeWebLK
response = requests.post('http://localhost:5000/analyze', json={
    'url': 'https://suspicious-site.com',
    'screenshot': screenshot_b64
})

result = response.json()
print(f"Visual Risk: {result['visual_risk']}")
print(f"Final Risk: {result['final_risk']}")
```

## Future Enhancements
- Machine learning-based visual classification
- Automatic phishing site detection and dataset updates
- Advanced image preprocessing and feature extraction
- Real-time phishing site database synchronization