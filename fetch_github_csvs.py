# fetch_github_csvs.py
import requests, os

OUT_DIR = "github_feeds"
RAW_URLS = [
    # Add raw URLs to public CSV files here (example placeholders)
    # "https://raw.githubusercontent.com/<user>/<repo>/main/phishing_urls.csv",
    # "https://raw.githubusercontent.com/<user>/<repo>/master/legit_sites.csv",
]

os.makedirs(OUT_DIR, exist_ok=True)

def fetch_all(urls=RAW_URLS, out_dir=OUT_DIR):
    saved = []
    for i, u in enumerate(urls, 1):
        try:
            print(f"Fetching ({i}/{len(urls)}) {u} ...")
            r = requests.get(u, timeout=30)
            r.raise_for_status()
            fn = os.path.join(out_dir, f"feed_{i}.csv")
            with open(fn, "w", encoding="utf-8") as f:
                f.write(r.text)
            saved.append(fn)
            print("Saved", fn)
        except Exception as e:
            print("Failed to fetch", u, ":", e)
    return saved

if __name__ == "__main__":
    fetch_all()
