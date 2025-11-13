# feature_extraction.py
import re
import tldextract
from urllib.parse import urlparse
from datetime import datetime
import whois

def has_ssl(url):
    try:
        return 1 if urlparse(url).scheme == "https" else 0
    except:
        return 0

def count_subdomains(domain):
    extracted = tldextract.extract(domain)
    sub = extracted.subdomain
    return len(sub.split('.')) if sub else 0

def get_domain_age(domain):
    try:
        w = whois.whois(domain)
        cd = w.creation_date
        if isinstance(cd, list): cd = cd[0]
        if cd:
            return (datetime.now() - cd).days
    except:
        pass
    return -1

def extract_features(url):
    if not url.startswith(('http://', 'https://')):
        url = 'http://' + url
    parsed = urlparse(url)
    hostname = parsed.hostname or ""
    features = {
        'url_length': len(url),
        'num_dots': url.count('.'),
        'has_at': 1 if '@' in url else 0,
        'has_dash': 1 if '-' in hostname else 0,
        'has_ssl': has_ssl(url),
        'num_subdomains': count_subdomains(hostname),
        'domain_age': get_domain_age(hostname),
        'uses_ip': 1 if re.match(r'^\d+\.\d+\.\d+\.\d+$', hostname) else 0
    }
    return features
