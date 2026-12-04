#!/usr/bin/env python3
"""Read the follower count from the public TikTok profile page and save it for
the card page (seifhossam.com/card). Run weekly by
.github/workflows/tiktok-followers.yml.

This reads TikTok's public web page, not an official API, so TikTok may block
it or change the page at any time. When that happens the script keeps the last
saved number and only prints a warning, so the card keeps working.

Environment:
  TIKTOK_USER   profile handle (default: khoz3a)
  SOCIAL_JSON   JSON file the card reads (default: assets/data/social.json)
  TIKTOK_URL    optional page URL override (for tests)
"""
import gzip
import json
import os
import re
import urllib.request
from datetime import datetime, timezone

USER = os.environ.get("TIKTOK_USER", "khoz3a")
URL = os.environ.get("TIKTOK_URL", f"https://www.tiktok.com/@{USER}")
OUT = os.environ.get("SOCIAL_JSON", "assets/data/social.json")
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
    "Accept-Encoding": "gzip",
}


def warn(msg):
    print(f"::warning::{msg} The card keeps the last saved number.")


def fetch():
    req = urllib.request.Request(URL, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=30) as r:
        body = r.read()
        if r.headers.get("Content-Encoding") == "gzip":
            body = gzip.decompress(body)
    return body.decode("utf-8", "replace")


def from_page_data(html):
    """The profile data TikTok embeds in the page as JSON."""
    m = re.search(r'<script[^>]+id="__UNIVERSAL_DATA_FOR_REHYDRATION__"[^>]*>(.*?)</script>', html, re.S)
    if not m:
        return None
    try:
        data = json.loads(m.group(1))
        info = data["__DEFAULT_SCOPE__"]["webapp.user-detail"]["userInfo"]
        if info["user"]["uniqueId"].lower() != USER.lower():
            return None
        stats = info.get("statsV2") or info.get("stats") or {}
        return int(stats["followerCount"])
    except (ValueError, KeyError, TypeError):
        return None


def from_raw_text(html):
    """Fallback: the first "followerCount" number anywhere in the page."""
    m = re.search(r'"followerCount"\s*:\s*"?(\d+)"?', html)
    return int(m.group(1)) if m else None


def main():
    try:
        html = fetch()
    except Exception as e:  # network error, blocked, timeout
        warn(f"Couldn't open the TikTok page ({e}).")
        return
    if "__UNIVERSAL_DATA_FOR_REHYDRATION__" in html:
        count = from_page_data(html)  # page data present: trust only that (and only for @khoz3a)
    else:
        count = from_raw_text(html)
    if count is None or count < 0:
        warn("TikTok page loaded but had no follower count (TikTok may have blocked or changed the page).")
        return

    try:
        with open(OUT) as f:
            data = json.load(f)
    except (OSError, ValueError):
        data = {}
    old = (data.get("tiktok") or {}).get("followers")
    print(f"TikTok followers: {count} (was {old})")
    if old == count:
        return
    data["tiktok"] = {"followers": count, "updated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
    os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=2)
        f.write("\n")


if __name__ == "__main__":
    main()
