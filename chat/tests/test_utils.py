

import base64

from chat import utils as links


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


def test_avatar_is_deterministic_with_uppercase_initial():
    first = links.avatar_for("alice", {"name": "zed"})
    assert first == links.avatar_for("alice", {"name": "zed"})
    assert first.startswith("data:image/svg+xml;base64,")
    svg = base64.b64decode(first.split(",")[1]).decode()
    assert ">Z</text>" in svg


def test_side_for_marks_own_messages_mine():
    assert links.side_for("alice", "alice") == "mine"
    assert links.side_for("bob", "alice") == "theirs"


def test_avatar_falls_back_to_username():
    svg = base64.b64decode(links.avatar_for("bobby", {}).split(",")[1]).decode()
    assert ">B</text>" in svg
