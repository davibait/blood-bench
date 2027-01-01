#!/usr/bin/env python3
"""Weekly news collector for the Bleeding Edge newsletter (Blood language).

stdlib only; no API keys required. Sources:
  - Hacker News (Algolia API, no rate limit issues at this volume)
  - GitHub via Atom feeds (releases + commits; immune to REST rate limits)
  - Reddit RSS (r/opencode, r/ProgrammingLanguages) filtered on keyword

Usage: python3 collect_news.py [--days 7] [--out digest.md]
"""
import argparse
import datetime as dt
import json
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

UA = {"User-Agent": "bleeding-edge-digest/1.0 (newsletter research)"}
KEYWORDS = ("blood", "anomalyco", "opencode")


def fetch(url: str) -> bytes:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read()


def slug_for_hit(title: str, url: str) -> bool:
    t = title.lower()
    u = url.lower()
    return any(k in t or k in u for k in ("blood", "anomalyco", "opencode"))


def hn_stories(days: int):
    since = int((dt.datetime.now(dt.UTC).timestamp() - days * 86400))
    out = []
    for query in ("blood language", "anomalyco blood", "opencode blood"):
        url = ("https://hn.algolia.com/api/v1/search_by_date?query="
               + urllib.parse.quote(query) + f"&tags=story&hitsPerPage=50"
               f"&numericFilters=created_at_i>{since}")
        try:
            data = json.loads(fetch(url))
        except Exception as e:  # noqa: BLE001
            out.append(f"- (HN query failed: {e})")
            continue
        seen = set()
        for h in data.get("hits", []):
            if h["objectID"] in seen or not slug_for_hit(h.get("title", ""), h.get("url") or ""):
                continue
            seen.add(h["objectID"])
            pts, cmt = h.get("points") or 0, h.get("num_comments") or 0
            if pts < 3 and cmt < 3:
                continue
            link = h.get("url") or f"https://news.ycombinator.com/item?id={h['objectID']}"
            out.append(f"- [HN] **{h['title']}** ({pts} pts, {cmt} comments) — {link} "
                       f"[thread: https://news.ycombinator.com/item?id={h['objectID']}]")
    return out


def github_atoms(days: int):
    out, cutoff = [], (dt.datetime.now(dt.UTC) - dt.timedelta(days=days)).replace(tzinfo=None)
    feeds = {
        "releases": "https://github.com/anomalyco/blood/releases.atom",
        "commits": "https://github.com/anomalyco/blood/commits.atom",
    }
    ns = {"a": "http://www.w3.org/2005/Atom"}
    for kind, url in feeds.items():
        try:
            root = ET.fromstring(fetch(url))
        except Exception as e:  # noqa: BLE001
            out.append(f"- (GitHub {kind} feed failed: {e})")
            continue
        for e in root.findall("a:entry", ns)[:15]:
            updated = dt.datetime.fromisoformat(
                e.findtext("a:updated", default="", namespaces=ns).replace("Z", "+00:00"))
            if updated.replace(tzinfo=None) < cutoff:
                continue
            title = (e.findtext("a:title", default="", namespaces=ns) or "").strip()
            link = e.find("a:link", ns).get("href")
            out.append(f"- [GitHub {kind}] {title} — {link}")
    return out


def reddit_rss(days: int):
    out, cutoff = [], (dt.datetime.now(dt.UTC) - dt.timedelta(days=days)).replace(tzinfo=None)
    ns = {"a": "http://www.w3.org/2005/Atom"}
    for sub in ("opencode", "ProgrammingLanguages", "rust"):
        url = f"https://www.reddit.com/r/{sub}/.rss"
        try:
            root = ET.fromstring(fetch(url))
        except Exception as e:  # noqa: BLE001
            out.append(f"- (Reddit r/{sub} failed: {e})")
            continue
        for e in root.findall("a:entry", ns):
            updated = dt.datetime.fromisoformat(
                e.findtext("a:updated", default="", namespaces=ns).replace("Z", "+00:00"))
            if updated.replace(tzinfo=None) < cutoff:
                continue
            title = (e.findtext("a:title", default="", namespaces=ns) or "")
            link = e.find("a:link", ns).get("href")
            body = (e.findtext("a:content", default="", namespaces=ns) or "").lower()
            if any(k in title.lower() or k in body for k in KEYWORDS):
                out.append(f"- [r/{sub}] {title} — {link}")
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=7)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    lines = [
        f"# Bleeding Edge news digest — window: last {args.days} days",
        f"_Generated {dt.datetime.now(dt.UTC).isoformat(timespec='seconds')}Z_",
        "", "## Hacker News"] + hn_stories(args.days) + ["", "## GitHub"] + github_atoms(args.days) \
        + ["", "## Reddit"] + reddit_rss(args.days)

    report = "\n".join(lines)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(report)
        print(f"written to {args.out}")
    print(report)


if __name__ == "__main__":
    main()
