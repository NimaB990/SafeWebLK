import pandas as pd
from sklearn.ensemble import RandomForestClassifier
import joblib

from feature_extraction import extract_features

# Load dataset
df = pd.read_csv("../datasets/urls.csv")

# Extract features
X = df["url"].apply(extract_features).tolist()
y = df["label"]

# Train model
model = RandomForestClassifier(
    n_estimators=100,
    random_state=42
)

model.fit(X, y)

# Save model
joblib.dump(model, "url_rf_model.pkl")

print("URL Random Forest model trained and saved successfully!")
