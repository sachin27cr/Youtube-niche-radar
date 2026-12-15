#!/usr/bin/env python3
"""
US YouTube Niche Trend Scanner
------------------------------
Pulls what is trending RIGHT NOW in each high-RPM niche for a US audience
and writes scan.json, which you load into the "Niche RPM Radar" tool.

Uses only the official YouTube Data API v3 (free key, 10,000 quota units/day).
No extra packages needed (standard library only).

Quota used per run: ~2 searches x 20 niches x 100 units = ~4,000 units
                    + videos.list + US trending chart = ~50 units
So you can run it twice a day on the free quota.

USAGE
  1. Get a free key: console.cloud.google.com -> APIs & Services ->
     Enable "YouTube Data API v3" -> Credentials -> Create API key
  2. Run:
        export YT_API_KEY=your_key_here        (Windows: set YT_API_KEY=your_key_here)
        python niche_scanner.py
     Optional env vars:
        SCAN_DAYS=7        look-back window for "new" videos (default 7)
        MAX_PER_QUERY=25   results per search query (max 50)
        LONG_ONLY=1        skip Shorts (videos under 3 minutes)
  3. In the GitHub repo this runs automatically via .github/workflows/scan.yml
     (key stored as the repository secret YT_API_KEY) and the page reads scan.json.
"""
import datetime as dt
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from collections import defaultdict

API = "https://www.googleapis.com/youtube/v3/"
KEY = os.environ.get("YT_API_KEY") or (sys.argv[1] if len(sys.argv) > 1 else "")
DAYS = int(os.environ.get("SCAN_DAYS", "7"))
MAX_PER_QUERY = min(int(os.environ.get("MAX_PER_QUERY", "25")), 50)
LONG_ONLY = os.environ.get("LONG_ONLY", "0") == "1"
OUT = os.environ.get("SCAN_OUT", "scan.json")

# Niche id -> search queries (ids must match the Niche RPM Radar page)
NICHES = {
    "finance":       ["personal finance", "investing stocks retirement"],
    "insurance":     ["insurance explained", "medicare health insurance"],
    "legal":         ["lawyer explains", "legal rights explained"],
    "realestate":    ["housing market mortgage rates", "real estate investing"],
    "saas":          ["software review business", "best CRM software"],
    "ai":            ["AI news", "AI tools tutorial"],
    "mmo":           ["make money online", "side hustle"],
    "crypto":        ["crypto news", "bitcoin price analysis"],
    "education":     ["science explained", "how it works documentary"],
    "history":       ["history documentary", "untold history"],
    "tech":          ["tech review", "smartphone review"],
    "auto":          ["car review", "new car buying"],
    "health":        ["health explained doctor", "weight loss nutrition"],
    "parenting":     ["parenting tips", "baby essentials"],
    "travel":        ["travel guide usa", "travel vlog"],
    "diy":           ["diy home improvement", "product review"],
    "beauty":        ["skincare routine", "fashion haul"],
    "gaming":        ["gaming news", "gameplay walkthrough"],
    "entertainment": ["movie trailer breakdown", "celebrity news"],
    "music":         ["new music", "official music video"],
}

STOP = set("""a an the and or but of to in on for with at by from is are was were be been being this that these those it its
i you he she we they me my your our their his her them us vs v how what why who when where which will can do does did
not no yes new best top just more most than then so if as all any up out about into over after before why's it's i'm
you're don't can't won't official video full episode ep part live 2025 2026 2027 shorts short ft feat x |""".split())


def get(endpoint, **params):
    params["key"] = KEY
    url = API + endpoint + "?" + urllib.parse.urlencode(params)
    try:
        with urllib.request.urlopen(url, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "ignore")
        if "quotaExceeded" in body:
            sys.exit("Quota exceeded for today. Try again after midnight Pacific time.")
        raise SystemExit(f"API error {e.code} on {endpoint}: {body[:300]}")


def iso_dur(s):
    m = re.match(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", s or "")
    if not m:
        return 0
    d, h, mi, se = (int(x or 0) for x in m.groups())
    return d * 86400 + h * 3600 + mi * 60 + se


def video_details(ids):
    out = {}
    for i in range(0, len(ids), 50):
        chunk = ids[i:i + 50]
        res = get("videos", part="snippet,statistics,contentDetails", id=",".join(chunk), maxResults=50)
        for v in res.get("items", []):
            out[v["id"]] = v
    return out


def shape(v, now):
    sn, st, cd = v["snippet"], v.get("statistics", {}), v["contentDetails"]
    pub = dt.datetime.fromisoformat(sn["publishedAt"].replace("Z", "+00:00"))
    age_days = max((now - pub).total_seconds() / 86400, 0.25)
    views = int(st.get("viewCount", 0))
    secs = iso_dur(cd.get("duration"))
    return {
        "id": v["id"],
        "title": sn["title"],
        "channel": sn["channelTitle"],
        "published": sn["publishedAt"],
        "ageDays": round(age_days, 2),
        "views": views,
        "likes": int(st.get("likeCount", 0) or 0),
        "comments": int(st.get("commentCount", 0) or 0),
        "viewsPerDay": round(views / age_days),
        "durationSec": secs,
        "isShort": secs < 180,
        "categoryId": sn.get("categoryId", ""),
    }


def keywords(videos, top=15):
    score = defaultdict(float)
    count = defaultdict(int)
    for v in videos:
        words = [w for w in re.findall(r"[a-z0-9$']+", v["title"].lower()) if w not in STOP and len(w) > 2]
        grams = set(words) | {f"{a} {b}" for a, b in zip(words, words[1:])}
        for g in grams:
            score[g] += v["viewsPerDay"]
            count[g] += 1
    # keep terms seen in 2+ titles so one viral video doesn't dominate
    ranked = sorted((g for g in score if count[g] >= 2), key=lambda g: (-score[g], -len(g.split())))
    picked = []
    for g in ranked:
        if any(g in p or p in g for p in picked):
            continue
        picked.append(g)
        if len(picked) == top:
            break
    return [{"term": g, "titles": count[g], "viewsPerDay": round(score[g])} for g in picked]


def main():
    if not KEY:
        sys.exit("Set YT_API_KEY (see instructions at the top of this file).")
    now = dt.datetime.now(dt.timezone.utc)
    after = (now - dt.timedelta(days=DAYS)).strftime("%Y-%m-%dT%H:%M:%SZ")
    result = {"generated": now.isoformat(), "days": DAYS, "region": "US", "niches": {}, "usTrending": []}

    for nid, queries in NICHES.items():
        ids = []
        for q in queries:
            res = get("search", part="id", q=q, type="video", order="viewCount", regionCode="US",
                      relevanceLanguage="en", publishedAfter=after, maxResults=MAX_PER_QUERY)
            ids += [it["id"]["videoId"] for it in res.get("items", []) if it["id"].get("videoId")]
        ids = list(dict.fromkeys(ids))
        det = video_details(ids)
        vids = [shape(det[i], now) for i in ids if i in det]
        if LONG_ONLY:
            vids = [v for v in vids if not v["isShort"]]
        vids.sort(key=lambda v: -v["viewsPerDay"])
        total_vpd = sum(v["viewsPerDay"] for v in vids)
        result["niches"][nid] = {
            "at": now.isoformat(),
            "queries": queries,
            "videoCount": len(vids),
            "totalViewsPerDay": total_vpd,
            "medianViewsPerDay": sorted(v["viewsPerDay"] for v in vids)[len(vids) // 2] if vids else 0,
            "shortsShare": round(sum(v["isShort"] for v in vids) / len(vids), 2) if vids else 0,
            "keywords": keywords(vids),
            "videos": vids[:15],
        }
        print(f"{nid:14s} {len(vids):3d} videos  {total_vpd:>12,} views/day")

    chart = get("videos", part="snippet,statistics,contentDetails", chart="mostPopular", regionCode="US", maxResults=50)
    result["usTrending"] = [shape(v, now) for v in chart.get("items", [])]
    result["usAt"] = now.isoformat()

    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1)
    print(f"\nSaved {OUT}  ->  load it in the Niche RPM Radar page")


if __name__ == "__main__":
    main()
