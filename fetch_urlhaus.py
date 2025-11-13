# fetch_urlhaus.py
import requests
OUT = "urlhaus_urls.csv"
URL = "https://urlhaus.abuse.ch/downloads/csv/"  # public CSV of all URLhaus entries

def fetch_urlhaus(out=OUT):
    print("Fetching URLhaus CSV (may be large)...")
    r = requests.get(URL, timeout=60)
    r.raise_for_status()
    # URLhaus returns a CSV with header and comment lines beginning with '#'
    text = r.text
    lines = []
    for line in text.splitlines():
        if not line or line.startswith("#"):
            continue
        lines.append(line)
    # Save raw CSV lines
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"Saved ~{len(lines)} CSV rows to {out}")
    return out

if __name__ == "__main__":
    fetch_urlhaus()
