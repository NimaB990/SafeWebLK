import joblib
from feature_extraction import extract_features
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "url_rf_model.pkl")

model = joblib.load(MODEL_PATH)

test_urls = [
    "https://www.google.com",
    "http://secure-google-login.xyz"
]

for url in test_urls:
    result = model.predict([extract_features(url)])
    print(url, "=>", "PHISHING" if result[0] == 1 else "LEGIT")
