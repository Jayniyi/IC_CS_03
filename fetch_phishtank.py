# fetch_phishtank.py
import requests
import csv
import os

API_KEY = os.getenv("PHISHTANK_API_KEY")  # set env var or paste key here (not recommended)
OUT = "phishtank_urls.csv"
# PhishTank supports multiple endpoints; here we use the 'download' method (JSON/CSV)
API_URL = "https://phishtank.org/php/search.php"  # example endpoint - use dev docs for exact usage

def fetch_phishtank(out=OUT, api_key=None):
    if api_key is None:
        api_key = API_KEY
    if not api_key:
        raise RuntimeError("PhishTank API key not found. Register at phishtank.net and set PHISHTANK_API_KEY.")
    print("Fetching PhishTank data (may be large)...")
    # The exact parameters depend on PhishTank API; one common approach is to request the 'download' URL:
    # For simplicity, we'll demonstrate a POST that asks for CSV results (check docs for exact params)
    payload = {"app_key": api_key, "format": "json"}  # adjust as per PhishTank docs
    r = requests.post(API_URL, data=payload, timeout=60)
    r.raise_for_status()
    data = r.json()
    # data parsing depends on returned structure; for demonstration, assume data is list of entries
    urls = []
    for item in data.get("results", []):
        urls.append(item.get("url"))
    # fallback: if JSON structure differs, user should inspect r.text and adapt parsing
    print(f"Found {len(urls)} entries (parsed).")
    with open(out, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["url"])
        for u in urls:
            writer.writerow([u])
    print("Saved:", out)
    return out

if __name__ == "__main__":
    import sys
    key = None
    if len(sys.argv) > 1:
        key = sys.argv[1]
    fetch_phishtank(api_key=key)
