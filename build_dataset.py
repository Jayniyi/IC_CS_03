# build_dataset.py
import csv
import random
import pandas as pd
from urllib.parse import urlparse

# file names produced by earlier scripts
OPENPHISH = "openphish_urls.txt"
PHISHTANK = "phishtank_urls.csv"
TRANCO = "tranco_top1m.csv"
OUT = "phishing_dataset.csv"

def read_openphish(fn=OPENPHISH):
    urls = []
    with open(fn, encoding="utf-8") as f:
        for line in f:
            u = line.strip()
            if u: urls.append(u)
    return urls

def read_phishtank(fn=PHISHTANK):
    urls = []
    with open(fn, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for r in reader:
            u = r.get("url") or next(iter(r.values()), None)
            if u: urls.append(u.strip())
    return urls

def read_tranco(fn=TRANCO):
    domains = []
    with open(fn, encoding="utf-8") as f:
        for line in f:
            parts = line.strip().split(",")
            if parts:
                # tranco CSV format usually: rank,domain
                domain = parts[-1].strip()
                if domain and domain != "domain":
                    domains.append(domain)
    return domains

def make_full_url(domain):
    # prefer https for legit
    if domain.startswith("http"):
        return domain
    return "https://" + domain

def build(out=OUT, phishtank_file=PHISHTANK, openphish_file=OPENPHISH, tranco_file=TRANCO, negatives_sample=200000):
    print("Reading phishing feeds...")
    p1 = read_openphish(openphish_file)
    p2 = []
    try:
        p2 = read_phishtank(phishtank_file)
    except FileNotFoundError:
        print("PhishTank file not found; continuing with OpenPhish only.")
    phish_urls = set(p1 + p2)
    print(f"Total unique phishing URLs: {len(phish_urls)}")

    print("Reading legit list (Tranco)...")
    domains = read_tranco(tranco_file)
    print(f"Total Tranco domains: {len(domains)}")
    # sample negatives
    sample_count = min(negatives_sample, len(domains))
    sampled = random.sample(domains, sample_count)
    legit_urls = [make_full_url(d) for d in sampled]
    print(f"Sampled {len(legit_urls)} legit URLs")

    # Merge and label
    rows = []
    for u in phish_urls:
        rows.append({"url": u, "label": 1})
    for u in legit_urls:
        rows.append({"url": u, "label": 0})

    # dedupe by URL
    df = pd.DataFrame(rows).drop_duplicates(subset=["url"]).sample(frac=1, random_state=42)  # shuffle
    print("Final dataset shape:", df.shape)
    df.to_csv(out, index=False)
    print("Saved dataset:", out)
    return out

if __name__ == "__main__":
    build()
