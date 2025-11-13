# email_features.py
import re

def extract_email_features(email):
    """
    Extract simple features from an email dictionary:
    email = {
        "from": "sender@example.com",
        "subject": "Verify your account",
        "body": "Click this link to update..."
        "attachments": []  # list of attachment filenames
    }
    Returns a dict of feature_name -> value
    """

    features = {}

    # 1. Suspicious sender check (example: look for keywords)
    sender = email.get("from", "").lower()
    suspicious_keywords = ["paypal", "google", "amazon", "apple", "microsoft"]
    features["has_suspicious_sender"] = int(any(k in sender for k in suspicious_keywords))

    # 2. Subject urgency / action words
    subject = email.get("subject", "")
    features["subject_urgent"] = int(bool(re.search(r"(urgent|verify|account|password|reset|action required)", subject, re.I)))

    # 3. Count links in body
    body = email.get("body", "")
    features["num_links"] = len(re.findall(r"https?://", body))

    # 4. Count attachments
    attachments = email.get("attachments", [])
    features["num_attachments"] = len(attachments)

    # 5. Presence of phishing keywords in body
    phishing_words = ["login", "confirm", "secure", "update", "verify", "account", "password"]
    features["body_phishing_words"] = int(any(w in body.lower() for w in phishing_words))

    return features
