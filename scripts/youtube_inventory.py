"""Read public channel metadata and identify existing editorial video pages.
No API key or private account data is written to disk."""
import json
import os
import re
import sys
import urllib.request
import urllib.parse
import urllib.error
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
KEY = os.environ.get("YOUTUBE_API_KEY", "").strip()
HANDLE = "@AmanaAktien"
CANDIDATES = ("R7cO4z8X7uM", "wYeIbVQ_bIQ", "tIfoEA5v-zM",
              "ivXXzvNhsYo", "sl3MMMZzx5g", "cxIMg3CqPiM", "c4ccYzB5E54",
              "4ER2QhbDhIQ", "2vNn1v-eCBc", "dweaAVqlFSs", "wEGOTvuAlwM")
RULES = {
    "video-deckers.html": ("deckers",),
    "video-adobe-globus-workday.html": ("adobe", "globus medical", "workday"),
    "video-tyler-technologies.html": ("tyler technologies",),
    "video-globus-medical.html": ("globus medical",),
    "video-altersvorsorgedepot-2027.html": ("altersvorsorgedepot",),
    "video-copart.html": ("copart",),
    "video-igda-purification.html": ("igda",),
    "video-arista-networks.html": ("arista",),
    "video-servicenow.html": ("servicenow",),
    "video-apple.html": ("apple",),
    "video-deutsche-dividendenaktien.html": ("dividendenaktien",),
}

def api(method, **params):
    url = "https://www.googleapis.com/youtube/v3/" + method + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"x-goog-api-key": KEY, "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.load(resp)
    except urllib.error.HTTPError as exc:
        # Never print a request URL, response body or credentials.
        raise RuntimeError(f"YouTube API {method}: HTTP {exc.code}") from None
    except (urllib.error.URLError, TimeoutError, ValueError):
        raise RuntimeError(f"YouTube API {method}: connection or response failure") from None

def main():
    if not KEY:
        raise RuntimeError("Missing repository secret YOUTUBE_API_KEY")
    channels = api("channels", part="snippet,contentDetails", forHandle=HANDLE).get("items", [])
    if len(channels) != 1:
        raise RuntimeError("Channel handle did not resolve uniquely")
    channel = channels[0]
    cid = channel["id"]
    playlist = channel["contentDetails"]["relatedPlaylists"]["uploads"]
    ids, token, seen_tokens = set(), None, set()
    for _ in range(100):
        params = dict(part="contentDetails", playlistId=playlist, maxResults=50)
        if token:
            params["pageToken"] = token
        batch = api("playlistItems", **params)
        ids.update(x["contentDetails"]["videoId"] for x in batch.get("items", []))
        token = batch.get("nextPageToken")
        if not token:
            break
        if token in seen_tokens:
            raise RuntimeError("Repeated playlist page token")
        seen_tokens.add(token)
    else:
        raise RuntimeError("Pagination safety limit reached; no incomplete inventory saved")
    ids.update(CANDIDATES)
    ordered = sorted(ids)
    videos = []
    for pos in range(0, len(ordered), 50):
        items = api("videos", part="snippet,contentDetails,status", id=",".join(ordered[pos:pos+50])).get("items", [])
        for v in items:
            sn, st = v["snippet"], v["status"]
            if sn["channelId"] != cid or st.get("privacyStatus") != "public":
                continue
            if sn.get("liveBroadcastContent") in ("live", "upcoming"):
                continue
            thumbs = sn.get("thumbnails", {})
            thumb = next((thumbs[k] for k in ("maxres", "standard", "high", "medium", "default") if k in thumbs), {})
            videos.append(dict(id=v["id"], title=sn["title"], description=sn.get("description", ""),
                               publishedAt=sn["publishedAt"], duration=v["contentDetails"]["duration"],
                               thumbnailUrl=thumb.get("url"), thumbnailWidth=thumb.get("width"),
                               thumbnailHeight=thumb.get("height"), embeddable=st.get("embeddable") is True))
    videos.sort(key=lambda v: (v["publishedAt"], v["id"]), reverse=True)
    byid = {v["id"]: v for v in videos}
    editorial = json.loads((ROOT/"data/videos.json").read_text(encoding="utf-8"))
    matches = []
    for item in editorial:
        page = item["page"]
        # Match only user-supplied candidates, with title and original date
        # when available. Never pick an ambiguous title or reuse another page's ID.
        terms = RULES.get(page, ())
        pool = [byid[i] for i in CANDIDATES if i in byid]
        if item.get("id"):
            pool = [v for v in pool if v["id"] == item["id"]]
        if item.get("verified") is True and item.get("id"):
            terms = ()
        found = [v for v in pool if (terms or item.get("verified") is True) and
                 all(t in v["title"].casefold() for t in terms) and
                 (not item.get("originalDate") or v["publishedAt"][:10] == item["originalDate"])]
        matches.append({"page": page, "candidates": [v["id"] for v in found]})
    counts = {}
    for m in matches:
        if len(m["candidates"]) == 1:
            i = m["candidates"][0]
            counts[i] = counts.get(i, 0) + 1
    for m in matches:
        c = m["candidates"]
        m["matchedId"] = c[0] if len(c) == 1 and counts[c[0]] == 1 else None
    out = ROOT/"youtube-inventory"
    out.mkdir(exist_ok=True)
    payload = {"channelId": cid, "channelTitle": channel["snippet"]["title"],
               "fetchedAt": datetime.now(timezone.utc).isoformat(),
               "videos": videos, "matches": matches}
    (out/"inventory.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    print(f"Public videos retrieved: {len(videos)}")
    print(f"Unique editorial matches: {sum(bool(m['matchedId']) for m in matches)}/{len(matches)}")
    # Only IDs and repository-controlled page names in logs.
    lines = ["## YouTube inventory", "", f"Public videos: {len(videos)}", "",
             "| Editorial page | Matched video ID |", "| --- | --- |"]
    for m in matches:
        lines.append(f"| {m['page']} | {m['matchedId'] or 'Manual review required'} |")
        print(m["page"], m["matchedId"] or "MANUAL REVIEW")
    lines += ["", "### Supplied video IDs", "", "| ID | Public title | Date | Embeddable |", "| --- | --- | --- | --- |"]
    # Render API-derived titles as escaped text, not executable markup.
    import html
    for i in CANDIDATES:
        v = byid.get(i)
        if v:
            safe = html.escape(v["title"]).replace("|", "&#124;").replace("\n", " ").replace("\r", " ").replace("[", "&#91;").replace("]", "&#93;").replace(chr(96), "&#96;")
            lines.append(f"| {i} | {safe} | {v['publishedAt'][:10]} | {v['embeddable']} |")
        else:
            lines.append(f"| {i} | Not found on public channel | — | — |")
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write("\n".join(lines)+"\n")
    if not videos:
        raise RuntimeError("No public videos returned")

if __name__ == "__main__":
    try:
        main()
    except RuntimeError as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(1)
