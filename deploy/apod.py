#!/usr/bin/env python3
"""Fetch today's NASA Astronomy Picture of the Day and write apod.json for the footer widget.

APOD moved to https://science.nasa.gov/apod/ (old apod.nasa.gov URLs all redirect there),
and that page is the only reliable source, so this reads its HTML. The widget is static
JS and cannot read NASA's page itself (no CORS), so cron runs this hourly on the server.

Writes to $APOD_JSON (default: ~/docker/caddy/sites/ben/apod.json). On any failure it
exits non-zero and leaves the previous apod.json in place, so the widget keeps working.
Standard library only.
"""
import json
import os
import re
import sys
import tempfile
import urllib.request
from datetime import datetime, timezone
from html import unescape
from html.parser import HTMLParser
from pathlib import Path

PAGE = "https://science.nasa.gov/apod/"
DEST = Path(os.environ.get("APOD_JSON", Path.home() / "docker/caddy/sites/ben/apod.json"))
THUMB = "?w=300&fit=clip"  # NASA's image server resizes on request
MONTHS = ["january", "february", "march", "april", "may", "june", "july",
          "august", "september", "october", "november", "december"]


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.headings, self.imgs, self.frames, self.text = [], [], [], []
        self._h = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("h1", "h2"):
            self._h = []
        elif tag == "img" and "/cds/apod/" in (a.get("src") or ""):
            self.imgs.append(a)
        elif tag in ("iframe", "video", "source") and re.search(
                r"youtube|vimeo|\.mp4", a.get("src") or ""):
            self.frames.append(a["src"])

    def handle_endtag(self, tag):
        if tag in ("h1", "h2") and self._h is not None:
            self.headings.append(" ".join("".join(self._h).split()))
            self._h = None

    def handle_data(self, data):
        if self._h is not None:
            self._h.append(data)
        self.text.append(data)


def fetch():
    req = urllib.request.Request(PAGE, headers={"User-Agent": "Mozilla/5.0 (compatible; apod-widget)"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read().decode("utf-8", "replace")


def parse(html):
    p = Page()
    p.feed(html)
    text = " ".join(" ".join(p.text).split())

    m = re.search(r"\bDate\s+([A-Z][a-z]+ \d{1,2}, \d{4})", text)
    if not m:
        raise ValueError("no 'Date <Month D, YYYY>' on the page")
    day = datetime.strptime(m.group(1), "%B %d, %Y").date()

    # Title: the heading right after the "Astronomy Picture of the Day" banner heading.
    hs = p.headings
    i = next((k for k, h in enumerate(hs) if h.lower() == "astronomy picture of the day"), None)
    if i is None or i + 1 >= len(hs):
        raise ValueError(f"no title heading found in {hs!r}")
    title = hs[i + 1]

    # Image: prefer one filed under this date's year/month (skips the page's fixed promo
    # image), and the primary one where the page offers a hover/rollover pair.
    folder = f"/{day.year}/{MONTHS[day.month - 1]}/"
    imgs = [a for a in p.imgs if folder in a["src"]] or p.imgs
    imgs.sort(key=lambda a: "--secondary" in (a.get("class") or ""))
    out = {"date": day.isoformat(), "title": title, "url": PAGE}
    if imgs and not p.frames:
        base = unescape(imgs[0]["src"]).split("?")[0]
        out.update(media_type="image", image=base + THUMB, image_full=base,
                   alt=unescape(imgs[0].get("alt") or title))
    elif p.frames:
        out.update(media_type="video", video=unescape(p.frames[0]))
    else:
        raise ValueError("found neither an APOD image nor a video")
    return out


def main():
    data = parse(fetch())
    try:
        old = json.loads(DEST.read_text())
        old.pop("fetched", None)
    except (OSError, ValueError):
        old = None
    if old == data:
        return  # unchanged since the last run
    data["fetched"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    fd, tmp = tempfile.mkstemp(dir=DEST.parent, prefix=".apod-", suffix=".json")
    with os.fdopen(fd, "w") as f:
        json.dump(data, f, indent=1)
    os.chmod(tmp, 0o644)  # Caddy's container must be able to read it
    os.replace(tmp, DEST)
    print(f"{data['fetched']} {data['date']} {data['media_type']}: {data['title']}")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # cron logs this; the old apod.json stays in place
        print(f"{datetime.now(timezone.utc).isoformat(timespec='seconds')} apod: {e}", file=sys.stderr)
        sys.exit(1)
