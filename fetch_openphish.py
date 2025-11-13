# fetch_openphish.py
import requests
import csv

OUT = "openphish_urls.txt"
URL = "https://openphish.com/feed.txt"

def fetch_openphish(out=OUT):
    print("Fetching OpenPhish community feed...")
    r = requests.get(URL, timeout=30)
    r.raise_for_status()
    lines = [l.strip() for l in r.text.splitlines() if l.strip()]
    print(f"Got {len(lines)} URLs from OpenPhish")
    with open(out, "w", encoding="utf-8") as f:
        for u in lines:
            f.write(u + "\n")
    print("Saved:", out)
    return out

if __name__ == "__main__":
    fetch_openphish()
