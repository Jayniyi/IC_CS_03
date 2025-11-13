# app.py
from flask import Flask, render_template, request, jsonify
import joblib
import pandas as pd
import json
from feature_extraction import extract_features          # URL features
from email_features import extract_email_features       # Email features

app = Flask(__name__)

# --- Load trained URL model ---
data = joblib.load("phish_model.joblib")
model = data["model"]
features = data["features"]

# --- Baseline & reason templates ---
FEATURE_BASELINE = {
    "url_length": 60,
    "num_dots": 2,
    "has_at": 0,
    "has_dash": 0,
    "has_ssl": 1,
    "num_subdomains": 0,
    "domain_age": 1000,
    "uses_ip": 0,
    "has_suspicious_sender": 0,
    "subject_urgent": 0,
    "num_links": 0,
    "num_attachments": 0,
}

FEATURE_REASON_TEMPLATES = {
    "has_at": "URL contains an '@' symbol — attackers use this to obscure real domains.",
    "uses_ip": "URL uses an IP address instead of a domain name.",
    "num_subdomains": "Unusually many subdomains — may try to mimic legitimate sites.",
    "has_dash": "Use of '-' in domain, often used in fake URLs.",
    "has_ssl": "Missing HTTPS — most phishing sites lack valid certificates.",
    "domain_age": "Newly created domain — suspicious for phishing activity.",
    "has_suspicious_sender": "Email sender domain looks suspicious.",
    "subject_urgent": "Email subject contains urgent or action-required words.",
    "num_links": "Email contains multiple links — could be phishing.",
    "num_attachments": "Email has attachments — could be malicious.",
}

# --- Helper functions ---
def compute_top_feature_contributions(feat_dict, model_ref=model, feat_list=features):
    """Compute top 6 contributing features based on difference from baseline"""
    fi = getattr(model_ref, "feature_importances_", [1] * len(feat_list))
    contribs = []
    for i, fname in enumerate(feat_list):
        val = feat_dict.get(fname, 0)
        base = FEATURE_BASELINE.get(fname, 0)
        diff = float(val) - float(base)
        score = float(fi[i]) * abs(diff)
        contribs.append((fname, val, score))
    contribs.sort(key=lambda x: x[2], reverse=True)
    return [{"name": n, "value": v, "score": s} for n, v, s in contribs[:6]]

def reasons_from_features(feat_dict, top_features):
    """Generate human-readable reasons from features"""
    reasons = []
    for f, desc in FEATURE_REASON_TEMPLATES.items():
        if feat_dict.get(f):
            reasons.append(desc)
    for tf in top_features[:3]:
        if tf["name"] not in FEATURE_REASON_TEMPLATES:
            reasons.append(f"Feature '{tf['name']}' has value {tf['value']} — flagged as unusual.")
    return reasons

# New helper: build DataFrame using the model's expected feature order
def build_input_df(feat_dict, model_feature_list=features):
    """
    Construct a single-row DataFrame with columns in model_feature_list order.
    Missing features are filled with -1.
    """
    row = [feat_dict.get(f, -1) for f in model_feature_list]
    return pd.DataFrame([row], columns=model_feature_list)

# Robust JSON/form parsing helper
def parse_request_data():
    """
    Try to parse JSON robustly (silent), fallback to raw body attempted as JSON,
    then fallback to form data. Returns a dict.
    """
    # log headers for debugging (appears on console)
    content_type = request.headers.get("Content-Type", "")
    try:
        data = request.get_json(silent=True)
        if data is not None:
            return data
    except Exception:
        pass

    # try raw body
    raw = request.get_data(as_text=True)
    if raw:
        try:
            return json.loads(raw)
        except Exception:
            # not JSON — continue to form fallback
            pass

    # form fallback
    return request.form.to_dict()

# --- Routes ---
@app.route("/")
def index():
    return render_template("index.html")

# allow GET so visiting /predict in a browser shows the UI instead of raw JSON
@app.route("/predict", methods=["GET", "POST"])
def predict():
    if request.method == "GET":
        # Return the HTML UI when /predict is opened directly in a browser
        return render_template("index.html")

    data = parse_request_data() or {}

    # --- URL Input ---
    url_input = data.get("url")

    # --- Email Input ---
    email_sender = data.get("email_sender")
    email_subject = data.get("email_subject")
    email_body = data.get("email_body")

    if url_input:
        # --- URL Prediction ---
        feats = extract_features(url_input)
        # Build DataFrame using model's expected features
        X = build_input_df(feats, model_feature_list=features)
        prob = float(model.predict_proba(X)[0][1])
        label = "Phishing ⚠️" if prob > 0.5 else "Safe ✅"
        top_feats = compute_top_feature_contributions(feats, feat_list=features)
        reasons = reasons_from_features(feats, top_feats)
        return jsonify({
            "url": url_input,
            "email": None,
            "probability": prob,
            "label": label,
            "top_features": [{"name": t["name"], "value": t["value"]} for t in top_feats],
            "reasons": reasons
        })

    elif email_body:
        # --- Email Prediction ---
        feats = extract_email_features({
            "from": email_sender or "",
            "subject": email_subject or "",
            "body": email_body or "",
            "attachments": []
        })
        # Use the model's feature list for the input row (fill missing with -1).
        X = build_input_df(feats, model_feature_list=features)
        prob = float(model.predict_proba(X)[0][1])
        label = "Phishing ⚠️" if prob > 0.5 else "Safe ✅"
        top_feats = compute_top_feature_contributions(feats, feat_list=features)
        reasons = reasons_from_features(feats, top_feats)
        return jsonify({
            "url": None,
            "email": email_body,
            "email_sender": email_sender,
            "email_subject": email_subject,
            "probability": prob,
            "label": label,
            "top_features": [{"name": t["name"], "value": t["value"]} for t in top_feats],
            "reasons": reasons
        })

    else:
        return jsonify({"error": "URL or Email required"}), 400

# --- Run app ---
if __name__ == "__main__":
    app.run(debug=True)
