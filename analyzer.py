"""URL risk analysis with the PhishLens model. Core logic has no Streamlit dependency."""
import json
import sys
from pathlib import Path

import joblib
import pandas as pd

MODEL_DIR = Path(__file__).parent / "model"
sys.path.insert(0, str(MODEL_DIR))

from phishlens_features import extract_features  # noqa: E402

_cache = {}


def _load_uncached():
    model = joblib.load(MODEL_DIR / "phishlens_model.joblib")
    with open(MODEL_DIR / "phishlens_metadata.json", encoding="utf-8") as f:
        meta = json.load(f)
    return model, meta


def load_model():
    """Load model and metadata once per process."""
    if "m" not in _cache:
        _cache["m"] = _load_uncached()
    return _cache["m"]


def normalize_url(url):
    url = url.strip()
    if "://" not in url[:12]:
        url = "http://" + url
    return url


def level_for(probability, bands):
    for band in bands:
        if band["min"] <= probability < band["max"]:
            return band["level"]
    return bands[-1]["level"]


def build_reasons(f):
    """Plain-language reasons, only for rules that are triggered."""
    reasons = []
    if f["is_ip"]:
        reasons.append("The link uses an IP address instead of a website name.")
    if f["has_punycode"]:
        reasons.append("The domain uses look-alike characters (punycode).")
    if f["is_shortener"]:
        reasons.append("The link is shortened, so the real destination is hidden.")
    if f["suspicious_word_count"] > 0:
        reasons.append("The link has words often used in scams (like login or verify).")
    if f["brand_outside_domain"]:
        reasons.append("A well-known brand name appears outside the real domain.")
    if f["num_subdomains"] >= 3:
        reasons.append("The link has many subdomains.")
    if not f["is_https"]:
        reasons.append("The link does not use HTTPS.")
    if f["has_risky_extension"]:
        reasons.append("The link points to a risky file type.")
    if f["num_at"] > 0:
        reasons.append("The link contains an '@' symbol that can hide the real address.")
    if f["hostname_digits"] >= 4 or f["hostname_hyphens"] >= 3:
        reasons.append("The domain name has many digits or hyphens.")
    return reasons[:4]


def analyze_url(url):
    """Score a URL. Never fetches it. Returns score, level, probability, reasons, features."""
    model, meta = load_model()
    url = normalize_url(url)
    features = extract_features(url)
    row = pd.DataFrame([{k: features[k] for k in meta["selected_features"]}])
    probability = float(model.predict_proba(row)[:, 1][0])
    return {
        "score": round(probability * 100),
        "level": level_for(probability, meta["risk_bands"]),
        "probability": probability,
        "reasons": build_reasons(features),
        "features": features,
    }
