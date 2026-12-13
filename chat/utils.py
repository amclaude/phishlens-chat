"""Find URLs in message text and build avatars. No Streamlit dependency."""
import base64
import hashlib
import html
import re

URL_RE = re.compile(r"(?:https?://|www\.)[^\s<>\"']+", re.IGNORECASE)
TRAILING = ".,;:!?)]}"
AVATAR_COLORS = ["#1f77b4", "#d62728", "#2ca02c", "#9467bd", "#e07b00", "#17848f", "#c2185b", "#5d4037"]


def avatar_for(username, profile=None):
    """Return an initials avatar as an SVG data URI. Same user gives the same colour."""
    name = (profile or {}).get("name") or username
    initial = html.escape(name.strip()[:1].upper() or "?")
    color = AVATAR_COLORS[int(hashlib.sha256(username.encode()).hexdigest(), 16) % len(AVATAR_COLORS)]
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64">'
        f'<rect width="64" height="64" rx="32" fill="{color}"/>'
        '<text x="32" y="32" font-family="Arial,sans-serif" font-size="30" fill="white" '
        f'text-anchor="middle" dominant-baseline="central">{initial}</text></svg>'
    )
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


def side_for(sender, me):
    """Return 'mine' for my own messages and 'theirs' for the other person's."""
    return "mine" if sender == me else "theirs"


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


PUNCT_RE = re.compile(r"([!-/:-@\[-`{-~])")


def code_span(url):
    """Wrap a URL in a markdown code span. Use a longer fence if the URL has backticks."""
    longest = max((len(run) for run in re.findall(r"`+", url)), default=0)
    fence = "`" * (longest + 1)
    pad = " " if url.startswith("`") or url.endswith("`") else ""
    return f"{fence}{pad}{url}{pad}{fence}"


def plain_text(part):
    """Escape every markdown symbol, so the text shows as typed. Keep line breaks."""
    return PUNCT_RE.sub(r"\\\1", part).replace("\n", "  \n")


def safe_text(text):
    """Return markdown that shows text as plain text with no links. URLs become code spans."""
    out = []
    last = 0
    for match in URL_RE.finditer(text):
        out.append(plain_text(text[last:match.start()]))
        out.append(code_span(match.group(0)))
        last = match.end()
    out.append(plain_text(text[last:]))
    return "".join(out)
