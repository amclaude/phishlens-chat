"""URL risk analysis with the PhishLens model. Core logic has no Streamlit dependency."""
import json
import sys

import joblib
import pandas as pd

from config import settings
from phishing.reasons import build_reasons

sys.path.insert(0, str(settings.ARTIFACTS_DIR))

from phishlens_features import extract_features  # noqa: E402

_cache = {}


def _load_uncached():
    model = joblib.load(settings.ARTIFACTS_DIR / "phishlens_model.joblib")
    with open(settings.ARTIFACTS_DIR / "phishlens_metadata.json", encoding="utf-8") as f:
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
