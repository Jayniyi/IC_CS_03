# fetch_tranco.py
import requests, zipfile, io, csv
OUT = "tranco_top1m.csv"
URL = "https://tranco-list.eu/top-1m.csv.zip"

def fetch_tranco(out=OUT):
    print("Downloading Tranco top-1M (zip)...")
    r = requests.get(URL, stream=True, timeout=60)
    r.raise_for_status()
    z = zipfile.ZipFile(io.BytesIO(r.content))
    # the zip usually contains top-1m.csv or similar
    fname = None
    for n in z.namelist():
        if n.endswith(".csv"):
            fname = n
            break
    if fname is None:
        raise RuntimeError("CSV not found inside Tranco zip")
    print("Found inside zip:", fname)
    with z.open(fname) as f_in, open(out, "wb") as f_out:
        f_out.write(f_in.read())
    print("Saved:", out)
    return out

if __name__ == "__main__":
    fetch_tranco()
