#!/usr/bin/env python3
"""
fetch_article.py — Fetch full article text from a URL.

Usage: python fetch_article.py <url>

Strategy:
  1. Try requests with full browser headers
  2. On 403/blocked, fall back to headless Chrome (--dump-dom)
  3. Parse and strip boilerplate with BeautifulSoup
  4. Output plain text to stdout (max 8000 chars), exit 0
  5. On total failure, exit 1 with no output (caller uses RSS summary)
"""

import sys
import subprocess
import re

try:
    import requests
    from bs4 import BeautifulSoup
except ImportError:
    sys.exit(1)

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
MAX_CHARS = 8000

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept": (
        "text/html,application/xhtml+xml,application/xml;q=0.9,"
        "image/avif,image/webp,image/apng,*/*;q=0.8"
    ),
    "Accept-Language": "en-US,en;q=0.9",
    "Accept-Encoding": "gzip, deflate",
    "Referer": "https://www.google.com/",
    "Sec-Fetch-Dest": "document",
    "Sec-Fetch-Mode": "navigate",
    "Sec-Fetch-Site": "cross-site",
    "Upgrade-Insecure-Requests": "1",
    "Cache-Control": "max-age=0",
}

BOILERPLATE_TAGS = ["nav", "footer", "script", "style", "aside", "header",
                    "form", "noscript", "iframe", "svg"]


def extract_text(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(BOILERPLATE_TAGS):
        tag.decompose()
    text = soup.get_text(separator=" ", strip=True)
    # Collapse whitespace
    text = re.sub(r"\s{3,}", "\n\n", text)
    return text[:MAX_CHARS]


def fetch_with_requests(url: str) -> str | None:
    try:
        resp = requests.get(url, headers=HEADERS, timeout=15,
                            allow_redirects=True, verify=True)
        if resp.status_code == 200:
            return extract_text(resp.text)
        return None
    except Exception:
        return None


def fetch_with_chrome(url: str) -> str | None:
    try:
        result = subprocess.run(
            [
                CHROME,
                "--headless=new",
                "--disable-gpu",
                "--no-sandbox",
                "--disable-extensions",
                "--dump-dom",
                "--virtual-time-budget=5000",
                url,
            ],
            capture_output=True,
            text=True,
            timeout=30,
        )
        if result.returncode == 0 and result.stdout:
            return extract_text(result.stdout)
        return None
    except Exception:
        return None


def main():
    if len(sys.argv) < 2:
        sys.exit(1)

    url = sys.argv[1]

    # Try requests first (fast path)
    text = fetch_with_requests(url)
    if text and len(text.strip()) > 200:
        print(text)
        sys.exit(0)

    # Fall back to headless Chrome (handles Cloudflare JS challenges)
    text = fetch_with_chrome(url)
    if text and len(text.strip()) > 200:
        print(text)
        sys.exit(0)

    # Total failure — caller should use RSS summary
    sys.exit(1)


if __name__ == "__main__":
    main()
