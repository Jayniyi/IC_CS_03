# build_dataset_noauth.py
import pandas as pd
import csv, random, os
from urllib.parse import urlparse

OPENPHISH = "openphish_urls.txt"
URLHAUS = "urlhaus_urls.csv"
TRONCO = "tranco_top1m.csv"
GITHUB_DIR = "github_feeds"  # optional
OUT = "phishing_dataset.csv"

def read_openphish(fn=OPENPHISH):
    if not os.path.exists(fn): return []
    with open(fn, encoding="utf-8") as f:
        return [l.strip() for l in f if l.strip()]

def read_urlhaus(fn=URLHAUS):
    if not os.path.exists(fn): return []
    urls = []
    with open(fn, encoding="utf-8", errors="ignore") as f:
        reader = csv.reader(f)
        # URLhaus CSV columns vary; common format: id, dateadded, url, url_status, ...
        for row in reader:
            if len(row) >= 3:
                # heuristics: find the cell that looks like a URL
                for cell in row:
                    if cell.startswith("http") or cell.count(".") >= 1:
                        if "http" in cell or cell.count(".") >= 1:
                            urls.append(cell.strip())
                            break
    return urls

def read_github_feeds(dir=GITHUB_DIR):
    urls = []
    if not os.path.isdir(dir): return urls
    for fn in os.listdir(dir):
        path = os.path.join(dir, fn)
        try:
            df = pd.read_csv(path, low_memory=False)
            # try common column names
            for col in ["url", "URL", "link", "site"]:
                if col in df.columns:
                    urls += df[col].astype(str).tolist()
                    break
            else:
                # fallback: take first column
                urls += df.iloc[:,0].astype(str).tolist()
        except Exception:
            # fallback: read lines
            with open(path, encoding="utf-8", errors="ignore") as f:
                for line in f:
                    line=line.strip()
                    if line:
                        urls.append(line)
    return urls

def read_tranco(fn=TRONCO):
    if not os.path.exists(fn): return []
    domains = []
    with open(fn, encoding="utf-8", errors="ignore") as f:
        for line in f:
            parts = line.strip().split(",")
            domain = parts[-1].strip() if parts else None
            if domain and domain != "domain":
                domains.append(domain)
    return domains

def make_full_url(domain):
    if domain.startswith("http"):
        return domain
    return "https://" + domain

def build(out=OUT, neg_sample=200000):
    phish = set()
    phish.update(read_openphish())
    phish.update(read_urlhaus())
    phish.update(read_github_feeds())
    phish = {u for u in phish if u and not u.startswith("#")}
    print("Phishing URLs gathered:", len(phish))

    domains = read_tranco()
    print("Tranco domains:", len(domains))
    sample_count = min(len(domains), neg_sample)
    sampled = random.sample(domains, sample_count)
    legit = [make_full_url(d) for d in sampled]

    rows = []
    for u in phish:
        rows.append({"url": u, "label": 1})
    for u in legit:
        rows.append({"url": u, "label": 0})

    df = pd.DataFrame(rows).drop_duplicates(subset=["url"]).sample(frac=1, random_state=42)
    print("Final dataset size:", df.shape)
    df.to_csv(out, index=False)
    print("Saved:", out)
    return out

if __name__ == "__main__":
    build()
