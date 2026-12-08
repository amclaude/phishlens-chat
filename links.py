"""Find URLs in message text. No Streamlit dependency."""
import re

URL_RE = re.compile(r"(?:https?://|www\.)[^\s<>\"']+", re.IGNORECASE)
TRAILING = ".,;:!?)]}"


def extract_urls(text):
    """Return URLs in order of appearance, without duplicates and trailing punctuation."""
    urls = []
    for match in URL_RE.finditer(text):
        url = match.group(0).rstrip(TRAILING)
        if url and url not in urls:
            urls.append(url)
    return urls


def shorten_url(url, limit=45):
    """Shorten a URL for a button label."""
    return url if len(url) <= limit else url[: limit - 3] + "..."
