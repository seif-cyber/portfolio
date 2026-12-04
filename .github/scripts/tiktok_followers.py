#!/usr/bin/env python3
"""Fetch the TikTok follower count for the card page (seifhossam.com/card).

Uses TikTok's official API (Login Kit + Display API, scope user.info.stats).
Run by .github/workflows/tiktok-followers.yml.

Environment:
  TIKTOK_CLIENT_KEY, TIKTOK_CLIENT_SECRET   the TikTok app's keys
  TIKTOK_AUTH_CODE       (first run only) code from /card/tiktok-callback/
  TIKTOK_REFRESH_TOKEN   (later runs) saved refresh token
  NEW_REFRESH_TOKEN_FILE where to write the refresh token to save as a secret
  SOCIAL_JSON            path of the JSON file the page reads
  TIKTOK_API             optional base URL (for tests)
"""
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

API = os.environ.get("TIKTOK_API", "https://open.tiktokapis.com")
REDIRECT_URI = "https://seifhossam.com/card/tiktok-callback/"


def fail(msg):
    print(f"::error::{msg}")
    sys.exit(1)


def mask(value):
    if value:
        print(f"::add-mask::{value}")


def call(req):
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")[:500]
        fail(f"TikTok API HTTP {e.code}: {body}")


def token(params):
    data = urllib.parse.urlencode(params).encode()
    req = urllib.request.Request(
        f"{API}/v2/oauth/token/",
        data=data,
        headers={"Content-Type": "application/x-www-form-urlencoded", "Cache-Control": "no-cache"},
    )
    res = call(req)
    if "access_token" not in res:
        fail(f"TikTok token error: {res.get('error')} {res.get('error_description', '')}".strip())
    mask(res["access_token"])
    mask(res.get("refresh_token"))
    return res


def main():
    key = os.environ.get("TIKTOK_CLIENT_KEY", "").strip()
    secret = os.environ.get("TIKTOK_CLIENT_SECRET", "").strip()
    code = os.environ.get("TIKTOK_AUTH_CODE", "").strip()
    refresh = os.environ.get("TIKTOK_REFRESH_TOKEN", "").strip()
    out_json = os.environ.get("SOCIAL_JSON", "assets/data/social.json")
    out_token = os.environ.get("NEW_REFRESH_TOKEN_FILE", "")
    mask(secret)
    mask(code)
    mask(refresh)

    if not key or not secret:
        fail("Missing TIKTOK_CLIENT_KEY / TIKTOK_CLIENT_SECRET repository secrets (see TIKTOK-SETUP.md).")

    base = {"client_key": key, "client_secret": secret}
    if code:
        tok = token({**base, "code": urllib.parse.unquote(code), "grant_type": "authorization_code",
                     "redirect_uri": REDIRECT_URI})
    elif refresh:
        tok = token({**base, "grant_type": "refresh_token", "refresh_token": refresh})
    else:
        fail("Not connected yet: run the workflow once with auth_code (see TIKTOK-SETUP.md).")

    if "user.info.stats" not in tok.get("scope", ""):
        fail("The TikTok permission user.info.stats was not granted. Add it to the app and connect again.")

    if out_token and tok.get("refresh_token"):
        with open(out_token, "w") as f:
            f.write(tok["refresh_token"])

    req = urllib.request.Request(
        f"{API}/v2/user/info/?fields=follower_count",
        headers={"Authorization": f"Bearer {tok['access_token']}"},
    )
    res = call(req)
    err = (res.get("error") or {}).get("code", "ok")
    if err != "ok":
        fail(f"TikTok user info error: {err} {(res.get('error') or {}).get('message', '')}".strip())
    count = ((res.get("data") or {}).get("user") or {}).get("follower_count")
    if not isinstance(count, int):
        fail("TikTok did not return follower_count.")

    try:
        with open(out_json) as f:
            data = json.load(f)
    except (OSError, ValueError):
        data = {}
    old = (data.get("tiktok") or {}).get("followers")
    print(f"TikTok followers: {count} (was {old})")
    if old == count:
        return
    data["tiktok"] = {"followers": count, "updated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
    os.makedirs(os.path.dirname(out_json) or ".", exist_ok=True)
    with open(out_json, "w") as f:
        json.dump(data, f, indent=2)
        f.write("\n")


if __name__ == "__main__":
    main()
