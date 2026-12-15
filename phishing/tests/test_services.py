

from phishing import services as analyzer
from phishing.reasons import build_reasons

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


def test_load_model_loads_once_when_called_concurrently(monkeypatch):
    import threading
    import time

    calls = []

    def slow_load():
        calls.append(1)
        time.sleep(0.2)
        return "model", {}

    monkeypatch.setattr(analyzer, "_cache", {})
    monkeypatch.setattr(analyzer, "_load_uncached", slow_load)
    results = []
    threads = [threading.Thread(target=lambda: results.append(analyzer.load_model())) for _ in range(5)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert len(calls) == 1
    assert results == [("model", {})] * 5


def test_load_failure_in_background_is_retried(monkeypatch):
    attempts = []

    def flaky_load():
        attempts.append(1)
        if len(attempts) == 1:
            raise OSError("missing")
        return "model", {}

    monkeypatch.setattr(analyzer, "_cache", {})
    monkeypatch.setattr(analyzer, "_load_uncached", flaky_load)
    analyzer._background_load()  # must not raise
    assert analyzer.load_model() == ("model", {})
    assert len(attempts) == 2


def test_start_background_load_starts_once(monkeypatch):
    monkeypatch.setattr(analyzer, "_started", False)
    monkeypatch.setattr(analyzer, "_background_load", lambda: None)
    assert analyzer.start_background_load() is True
    assert analyzer.start_background_load() is False


def test_reasons_only_when_triggered():
    r = analyzer.analyze_url("http://185.23.44.9/verify/login.php")
    text = " ".join(r["reasons"])
    assert "IP address" in text
    clean = analyzer.analyze_url("https://www.google.com")
    assert clean["reasons"] == []


def test_deployed_model_is_config_d():
    _, meta = analyzer.load_model()
    assert len(meta["selected_features"]) == 17
    mail = analyzer.analyze_url("https://mail.google.com/mail/u/0/")
    assert mail["level"] == "Low"
    assert 0 <= mail["score"] <= 100
    ip = analyzer.analyze_url("http://185.23.44.9/verify/login.php")
    assert ip["level"] == "High"
    assert 0 <= ip["score"] <= 100
