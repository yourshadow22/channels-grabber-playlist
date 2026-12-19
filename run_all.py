import os
import re
from pathlib import Path
import requests
from scrapers import pastefy_m3u
#from scrapers import pastefy_m3u, dlstreams, streameast, thetvapp

API_BASE = "https://pastefy.app/api/v2"


def normalize_match(title: str) -> str:
    t = re.sub(r"\b(vs\.?|v\.?|-|–)\b", " ", title.lower())
    return re.sub(r"\s+", " ", t).strip()


def build_m3u(output_path: str = "playlist.m3u") -> int:
    sources = [
        ("Pastefy", pastefy_m3u.fetch),
      #  ("DLStreams", dlstreams.fetch),
      #  ("StreamEast", streameast.fetch),
      #  ("TheTVApp", thetvapp.fetch),
    ]
    all_items = []
    for name, fn in sources:
        try:
            rows = fn()
            print(f"[OK] {name}: {len(rows)} items")
            all_items.extend(rows)
        except Exception as exc:
            print(f"[WARN] {name} failed: {exc}")

    seen_urls, unique = set(), []
    for item in all_items:
        u = item["url"].strip()
        if u not in seen_urls:
            seen_urls.add(u)
            unique.append(item)

    unique.sort(key=lambda x: (x["group"].lower(), normalize_match(x["title"]), x["source"]))

    lines = ["#EXTM3U"]
    for item in unique:
        logo = f' tvg-logo="{item["logo"]}"' if item.get("logo") else ""
        group = f' group-title="{item["group"]}"'
        lines.append(f'#EXTINF:-1{logo}{group},{item["title"]}')
        lines.append(item["url"])

    Path(output_path).write_text("\n".join(lines) + "\n", encoding="utf-8")
    return len(unique)


def publish_to_pastefy(m3u_path: str = "playlist.m3u") -> str:
    content = Path(m3u_path).read_text(encoding="utf-8")
    token = os.getenv("PASTEFY_API_KEY", "").strip()
    paste_id = os.getenv("PASTEFY_PASTE_ID", "").strip()
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    payload = {
        "title": "Channels Grabber Consolidated Playlist",
        "content": content,
        "visibility": "UNLISTED",
    }

    if paste_id and token:
        r = requests.put(f"{API_BASE}/paste/{paste_id}", json=payload, headers=headers, timeout=20)
        r.raise_for_status()
        return f"https://pastefy.app/{paste_id}/raw"

    r = requests.post(f"{API_BASE}/paste", json=payload, headers=headers, timeout=20)
    r.raise_for_status()
    data = r.json()
    new_id = (data.get("paste") or data).get("id")
    if not new_id:
        raise RuntimeError(f"Unexpected Pastefy response: {data}")
    return f"https://pastefy.app/{new_id}/raw"


if __name__ == "__main__":
    total = build_m3u()
    raw_url = publish_to_pastefy()
    print(f"Published {total} streams -> {raw_url}")
