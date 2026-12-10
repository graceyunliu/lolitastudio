#!/usr/bin/env python3
"""One-off YouTube comment study for Grace's 短剧 research.
Reads YouTube Data API v3 only. Stores no commenter names, handles or channel ids.
Output: $OUT_DIR/out.json, uploaded as a 1-day workflow artifact and never committed (public repo) (raw comments must be deleted within 30 days per YouTube API policy III.E.4)."""
import json, os, sys, urllib.parse, urllib.request, datetime

KEY = os.environ["YOUTUBE_API_KEY"]
API = "https://www.googleapis.com/youtube/v3/"
units = 0

def call(ep, cost, **params):
    global units
    params["key"] = KEY
    url = API + ep + "?" + urllib.parse.urlencode(params)
    try:
        with urllib.request.urlopen(url, timeout=30) as r:
            units += cost
            return json.load(r)
    except urllib.error.HTTPError as e:
        units += cost
        return {"error": e.code, "body": e.read().decode()[:300]}

def search(q, order="relevance", n=10):
    r = call("search", 100, part="snippet", q=q, type="video", maxResults=n, order=order)
    return [i["id"]["videoId"] for i in r.get("items", [])]

def videos(ids):
    out = []
    for i in range(0, len(ids), 50):
        r = call("videos", 1, part="snippet,statistics,contentDetails", id=",".join(ids[i:i+50]))
        for v in r.get("items", []):
            s = v.get("statistics", {})
            out.append({"id": v["id"], "title": v["snippet"]["title"], "channel": v["snippet"]["channelTitle"],
                        "published": v["snippet"]["publishedAt"], "duration": v["contentDetails"]["duration"],
                        "lang": v["snippet"].get("defaultAudioLanguage"),
                        "views": int(s.get("viewCount", 0)), "likes": int(s.get("likeCount", 0)) if "likeCount" in s else None,
                        "comments": int(s["commentCount"]) if "commentCount" in s else None})
    return out

def comments(vid, pages=3):
    got, tok = [], None
    for _ in range(pages):
        p = dict(part="snippet", videoId=vid, maxResults=100, order="relevance", textFormat="plainText")
        if tok: p["pageToken"] = tok
        r = call("commentThreads", 1, **p)
        if "error" in r:
            return got, r["error"]
        for t in r.get("items", []):
            c = t["snippet"]["topLevelComment"]["snippet"]
            got.append({"text": c.get("textDisplay", ""), "likes": c.get("likeCount", 0),
                        "date": c.get("publishedAt", "")[:10], "replies": t["snippet"].get("totalReplyCount", 0)})
        tok = r.get("nextPageToken")
        if not tok: break
    return got, None

CFG = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "study.json"), encoding="utf-8"))
NAMED = [(s["slot"], s["query"], s["terms"], s.get("known_ids", [])) for s in CFG["named"]]
DISCOVER = [(d["query"], d["picks"]) for d in CFG["discover"]]
OUT_DIR = os.environ.get("OUT_DIR", "yt-study-out")

out = {"fetched": datetime.date.today().isoformat(), "delete_by_note": "raw comments: delete within 30 calendar days (YouTube API Developer Policies III.E.4)", "slots": [], "discover": []}

for slot, q, terms, known in NAMED:
    ids = list(dict.fromkeys(known + search(q)))
    vs = videos(ids)
    match = [v for v in vs if any(t.lower() in v["title"].lower() for t in terms)]
    match.sort(key=lambda v: (v["comments"] or 0), reverse=True)
    for v in match[:2]:
        v["comment_rows"], v["comment_error"] = comments(v["id"]) if (v["comments"] or 0) > 0 else ([], None)
    out["slots"].append({"slot": slot, "query": q, "candidates": match[:8]})

seen = set()
for q, n in DISCOVER:
    ids = search(q, order="viewCount", n=15)
    vs = videos(ids)
    vs.sort(key=lambda v: v["views"], reverse=True)
    picked = []
    for v in vs:
        if v["id"] in seen: continue
        seen.add(v["id"])
        if len(picked) < n and (v["comments"] or 0) >= 10:
            v["comment_rows"], v["comment_error"] = comments(v["id"])
            picked.append(v)
    out["discover"].append({"query": q, "ranked": vs, "picked_ids": [v["id"] for v in picked]})

out["units_estimate"] = units
os.makedirs(OUT_DIR, exist_ok=True)
with open(os.path.join(OUT_DIR, "out.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("units used ~", units)
