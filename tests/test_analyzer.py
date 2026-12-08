import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import analyzer  # noqa: E402

KEYS = {"score", "level", "probability", "reasons", "features"}


def test_result_shape():
    r = analyzer.analyze_url("https://www.google.com")
    assert set(r) == KEYS
    assert 0 <= r["score"] <= 100
    assert r["level"] in {"Low", "Medium", "High"}
    assert isinstance(r["reasons"], list)
    assert len(r["reasons"]) <= 4
    assert isinstance(r["features"], dict)


def test_level_matches_bands():
    _, meta = analyzer.load_model()
    bands = meta["risk_bands"]
    assert analyzer.level_for(0.0, bands) == "Low"
    assert analyzer.level_for(0.29, bands) == "Low"
    assert analyzer.level_for(0.3, bands) == "Medium"
    assert analyzer.level_for(0.69, bands) == "Medium"
    assert analyzer.level_for(0.7, bands) == "High"
    assert analyzer.level_for(1.0, bands) == "High"
    r = analyzer.analyze_url("http://192.168.0.1/login.php")
    assert r["level"] == analyzer.level_for(r["probability"], bands)


def test_missing_scheme_is_handled():
    assert analyzer.normalize_url("example.com/a") == "http://example.com/a"
    assert analyzer.normalize_url("https://example.com") == "https://example.com"
    r = analyzer.analyze_url("example.com/a")
    assert r["features"]["is_https"] == 0


def test_ip_scores_higher_than_google():
    google = analyzer.analyze_url("https://www.google.com")["score"]
    ip = analyzer.analyze_url("http://185.23.44.9/verify/login.php")["score"]
    assert ip > google


def test_shortener_scores_higher_than_google():
    google = analyzer.analyze_url("https://www.google.com")["score"]
    short = analyzer.analyze_url("http://bit.ly/3xYz9Qa")["score"]
    assert short > google


def test_reasons_only_when_triggered():
    r = analyzer.analyze_url("http://185.23.44.9/verify/login.php")
    text = " ".join(r["reasons"])
    assert "IP address" in text
    clean = analyzer.analyze_url("https://www.google.com")
    assert clean["reasons"] == []
