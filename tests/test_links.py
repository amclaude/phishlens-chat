import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import links  # noqa: E402


def test_extracts_http_and_https():
    text = "see http://a.com/x and https://b.org/y?z=1 now"
    assert links.extract_urls(text) == ["http://a.com/x", "https://b.org/y?z=1"]


def test_extracts_www_without_scheme():
    assert links.extract_urls("go to www.example.com/page") == ["www.example.com/page"]


def test_strips_trailing_punctuation():
    assert links.extract_urls("Visit https://a.com/x.") == ["https://a.com/x"]
    assert links.extract_urls("(https://a.com/x), ok") == ["https://a.com/x"]
    assert links.extract_urls("really https://a.com?") == ["https://a.com"]


def test_no_urls():
    assert links.extract_urls("hello there, no links") == []
    assert links.extract_urls("") == []


def test_duplicates_removed_order_kept():
    text = "https://b.com https://a.com https://b.com"
    assert links.extract_urls(text) == ["https://b.com", "https://a.com"]


def test_case_insensitive_scheme():
    assert links.extract_urls("HTTPS://A.COM/x") == ["HTTPS://A.COM/x"]


def test_shorten_url():
    assert links.shorten_url("https://a.com") == "https://a.com"
    long = "https://example.com/" + "a" * 100
    short = links.shorten_url(long, limit=30)
    assert len(short) == 30
    assert short.endswith("...")
