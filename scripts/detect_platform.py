#!/usr/bin/env python3
"""
detect_platform.py — classify a video URL into one of: bilibili / youtube / generic

Usage:
    python detect_platform.py <url>

Output (stdout, one line):
    bilibili
    youtube
    generic

Exit codes:
    0 — successfully classified
    1 — URL malformed / empty
"""

import re
import sys
from urllib.parse import urlparse


def detect(url: str) -> str:
    """Return 'bilibili' | 'youtube' | 'generic'."""
    url = url.strip()
    if not url:
        raise ValueError("empty URL")

    # Normalize: prepend https:// if missing scheme
    if not re.match(r"^https?://", url, re.I):
        url = "https://" + url

    parsed = urlparse(url)
    host = (parsed.netloc or "").lower()

    # Strip leading "www." / "m." / "mobile."
    host = re.sub(r"^(www\.|m\.|mobile\.)", "", host)

    if host in ("bilibili.com", "b23.tv"):
        return "bilibili"
    if host.endswith(".bilibili.com"):
        return "bilibili"

    if host in ("youtube.com", "youtu.be", "youtube-nocookie.com"):
        return "youtube"

    return "generic"


def main():
    if len(sys.argv) != 2:
        print("usage: detect_platform.py <url>", file=sys.stderr)
        sys.exit(1)
    try:
        print(detect(sys.argv[1]))
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
