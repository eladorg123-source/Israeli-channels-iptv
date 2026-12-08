#!/usr/bin/env python3
"""Build one M3U playlist with every Israeli (country = IL) channel
in the iptv-org database, including channels the official il.m3u skips.

Usage:  python3 build_il_playlist.py      ->  writes il_all.m3u
"""
import json
import urllib.request

API = "https://iptv-org.github.io/api/"
OUT = "il_all.m3u"


def get(name):
    req = urllib.request.Request(API + name, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.load(r)


def clean(text):
    return (text or "").replace('"', "'").replace("\n", " ").strip()


channels = {
    c["id"]: c
    for c in get("channels.json")
    if c.get("country") == "IL" and not c.get("is_nsfw") and not c.get("closed")
}

streams = [s for s in get("streams.json") if s.get("channel") in channels]

# Logos live in a separate file in the newer API; fine if it's missing.
logos = {}
try:
    for l in get("logos.json"):
        logos.setdefault(l.get("channel"), l.get("url"))
except Exception:
    pass

streams.sort(key=lambda s: clean(channels[s["channel"]]["name"]).lower())

lines = ["#EXTM3U"]
for s in streams:
    ch = channels[s["channel"]]
    name = clean(s.get("title") or ch["name"])
    tvg_id = ch["id"] + (("@" + s["feed"]) if s.get("feed") else "")
    logo = logos.get(ch["id"]) or ""
    lines.append(
        f'#EXTINF:-1 tvg-id="{clean(tvg_id)}" tvg-logo="{logo}" '
        f'group-title="Israel",{name}'
    )
    if s.get("user_agent"):
        lines.append(f'#EXTVLCOPT:http-user-agent={s["user_agent"]}')
    if s.get("referrer"):
        lines.append(f'#EXTVLCOPT:http-referrer={s["referrer"]}')
    lines.append(s["url"])

with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")

print(f"Channels: {len(channels)}  Streams written: {len(streams)}  -> {OUT}")
