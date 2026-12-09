"""Plain-language reasons for a link warning. No Streamlit dependency."""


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
