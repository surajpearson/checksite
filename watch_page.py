#!/usr/bin/env python3
"""
Watch a web page until a given string disappears, then exit printing "Page changed".

Usage:
  ./watch_page.py <URL> <string_to_search> [-t SECONDS]

The script polls the URL every 10 seconds. Use -t/--timeout to control per-request timeout (seconds).
"""
import sys
import time
import urllib.request
import urllib.error
import argparse
INTERVAL_SECONDS = 10


def fetch_html(url: str, timeout: float = 15.0) -> str:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (compatible; PageWatch/1.0; +https://localhost)"
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = resp.read()
    # Decode as UTF-8, replacing undecodable bytes to avoid crashes on odd encodings
    return data.decode("utf-8", errors="replace")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Watch a web page until a given string disappears, then exit printing 'Page changed'."
    )
    parser.add_argument("url", help="The website URL to poll")
    parser.add_argument("string_to_search", help="The exact string to search for on the page")
    parser.add_argument(
        "-t",
        "--timeout",
        type=float,
        default=15.0,
        metavar="SECONDS",
        help="Per-request timeout in seconds (default: 15)",
    )
    args = parser.parse_args()

    url = args.url
    needle = args.string_to_search

    print(
        f"Watching {url!r} for disappearance of {needle!r} every {INTERVAL_SECONDS}s (request timeout {args.timeout:.0f}s). Press Ctrl+C to stop."
    )

    while True:
        try:
            html = fetch_html(url, timeout=args.timeout)
            if needle not in html:
                print("Page changed")
                return 0
            time.sleep(INTERVAL_SECONDS)
        except KeyboardInterrupt:
            print("\nStopped by user.", file=sys.stderr)
            return 130
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError) as e:
            print(
                f"Fetch error: {e}. Retrying in {INTERVAL_SECONDS}s...",
                file=sys.stderr,
            )
            time.sleep(INTERVAL_SECONDS)
        except Exception as e:
            print(
                f"Unexpected error: {e}. Retrying in {INTERVAL_SECONDS}s...",
                file=sys.stderr,
            )
            time.sleep(INTERVAL_SECONDS)


if __name__ == "__main__":
    sys.exit(main())
