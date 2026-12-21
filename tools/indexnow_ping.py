#!/usr/bin/env python3
"""Ping IndexNow (Bing, Yandex, Seznam) for riyalkum.github.io after a content change.

IndexNow is the only free way to tell Bing/Yandex that a page changed.
Google ignores it, but a Bing/Yandex crawl is still an outside signal.

Usage:
    python3 tools/indexnow_ping.py                # pings the homepage
    python3 tools/indexnow_ping.py URL [URL ...]  # pings given URLs

Exit code 0 means the endpoint accepted the submission (HTTP 200 or 202).
"""
import json
import sys
import urllib.request

HOST = "riyalkum.github.io"
KEY = "098c5ce0c2cf5b0e806ea492dc1bf523"
ENDPOINT = "https://api.indexnow.org/indexnow"


def main() -> int:
    urls = sys.argv[1:] or [f"https://{HOST}/"]
    payload = {
        "host": HOST,
        "key": KEY,
        "keyLocation": f"https://{HOST}/{KEY}.txt",
        "urlList": urls,
    }
    req = urllib.request.Request(
        ENDPOINT,
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json; charset=utf-8"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            print(f"HTTP {r.status} accepted {len(urls)} url(s): {', '.join(urls)}")
            return 0 if r.status in (200, 202) else 1
    except urllib.error.HTTPError as e:
        print(f"HTTP {e.code} rejected: {e.read()[:300]!r}")
        return 1
    except Exception as e:
        print(f"failed: {e}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
