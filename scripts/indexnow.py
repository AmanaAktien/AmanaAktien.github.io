"""Notify IndexNow of changed canonical pages after their live deployment."""
import os
import re
import subprocess
import time
import json
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from generate_sitemap import Page, BASE

KEY = "4e9655c806e94d4d9a76b4b45051e2ca"
KEY_URL = BASE + KEY + ".txt"

def git(*args):
    return subprocess.check_output(["git", *args])

def pages(rev):
    result = {}
    if not rev or not rev.strip("0"):
        return result
    for name in git("ls-tree", "--name-only", rev).decode().splitlines():
        if not re.fullmatch(r"[a-zA-Z0-9_-]+\.html", name):
            continue
        if name.startswith("google") or name == "404.html":
            continue
        data = git("show", rev + ":" + name)
        page = Page()
        page.feed(data.decode("utf-8"))
        url = BASE + ("" if name == "index.html" else name)
        result[url] = (data, page.canon == [url] and not {"noindex", "none"}.intersection(page.robots))
    return result

def fetch(url):
    try:
        with urlopen(Request(url, headers={"User-Agent": "AmanaAktien-IndexNow/1.0", "Cache-Control": "no-cache"}), timeout=15) as response:
            return response.status, response.read(), response.geturl()
    except HTTPError as exc:
        return exc.code, b"", exc.geturl()
    except (URLError, TimeoutError):
        return 0, b"", url

def live(url, expected):
    status, data, final = fetch(url)
    if expected is None:
        return status in (404, 410)
    return status == 200 and final == url and data == expected[0]

def main():
    old = pages(os.getenv("BEFORE", ""))
    new = pages("HEAD")
    full = os.getenv("SUBMIT_ALL") == "true"
    targets = {}
    for url in sorted(old.keys() | new.keys()):
        previous, current = old.get(url), new.get(url)
        if current and current[1] and (full or previous != current):
            targets[url] = current
        elif previous and previous[1] and (not current or not current[1]):
            targets[url] = current
    if not targets:
        print("No changed indexable pages.")
        return
    for attempt in range(24):
        status, data, final = fetch(KEY_URL)
        if status == 200 and final == KEY_URL and data.decode("utf-8").strip() == KEY:
            pending = [url for url, expected in targets.items() if not live(url, expected)]
            if not pending:
                break
            print("Waiting for deployed pages:", pending, flush=True)
        else:
            print("Waiting for published key file.", flush=True)
        if attempt < 23:
            time.sleep(25)
    else:
        raise SystemExit("Deployment not verified; no URLs submitted. Re-run after deployment.")
    payload = {"host": "amanaaktien.de", "key": KEY, "keyLocation": KEY_URL, "urlList": list(targets)}
    request = Request("https://api.indexnow.org/indexnow", data=json.dumps(payload).encode("utf-8"), headers={"Content-Type": "application/json; charset=utf-8"}, method="POST")
    try:
        with urlopen(request, timeout=30) as response:
            print("IndexNow HTTP", response.status, "URLs:", len(targets))
            if response.status not in (200, 202):
                raise SystemExit("Unexpected IndexNow response")
    except HTTPError as exc:
        raise SystemExit(f"IndexNow HTTP {exc.code}: {exc.read().decode(errors='replace')}")

if __name__ == "__main__":
    main()
