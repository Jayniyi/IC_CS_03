# train_model.py
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
import joblib
from feature_extraction import extract_features

# Load dataset
df = pd.read_csv("phishing_dataset.csv")  
# Make sure your CSV has columns: url, label (1 = phishing, 0 = safe)

# Extract features for each URL
feature_rows = []
for _, row in df.iterrows():
    feats = extract_features(row['url'])
    feats['label'] = int(row['label'])
    feature_rows.append(feats)

Xy = pd.DataFrame(feature_rows).fillna(-1)
y = Xy.pop('label')
X = Xy

# Train-test split
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# Train model
model = RandomForestClassifier(n_estimators=200, random_state=42)
model.fit(X_train, y_train)

# Evaluate
pred = model.predict(X_test)
print(classification_report(y_test, pred))

# Save model
joblib.dump({'model': model, 'features': list(X.columns)}, 'phish_model.joblib')
print("✅ Model saved as phish_model.joblib")
